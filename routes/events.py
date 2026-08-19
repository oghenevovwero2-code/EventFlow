from flask import Blueprint, jsonify, request
from database import get_db

events_bp = Blueprint("events", __name__)

@events_bp.get("")
def list_events():
    db = get_db()
    rows = db.execute("""
        SELECT e.*, COUNT(a.id) AS registrations,
               SUM(CASE WHEN a.checked_in=1 THEN 1 ELSE 0 END) AS checked_in
        FROM events e
        LEFT JOIN attendees a ON a.event_id=e.id
        GROUP BY e.id
        ORDER BY e.date ASC
    """).fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])

@events_bp.post("")
def create_event():
    data = request.get_json(silent=True) or {}
    required = ["name", "date", "venue"]
    if any(not str(data.get(k, "")).strip() for k in required):
        return jsonify({"success": False, "message": "Name, date and venue are required."}), 400

    try:
        capacity = max(1, int(data.get("capacity", 100)))
    except (ValueError, TypeError):
        return jsonify({"success": False, "message": "Capacity must be a number."}), 400

    db = get_db()
    cur = db.execute("""
        INSERT INTO events(name, description, date, venue, capacity)
        VALUES (?, ?, ?, ?, ?)
    """, (
        data["name"].strip(),
        str(data.get("description", "")).strip(),
        data["date"].strip(),
        data["venue"].strip(),
        capacity
    ))
    db.commit()
    event = db.execute("SELECT * FROM events WHERE id=?", (cur.lastrowid,)).fetchone()
    db.close()
    return jsonify({"success": True, "event": dict(event)}), 201

@events_bp.get("/<int:event_id>")
def get_event(event_id):
    db = get_db()
    event = db.execute("""
        SELECT e.*, COUNT(a.id) AS registrations,
        SUM(CASE WHEN a.checked_in=1 THEN 1 ELSE 0 END) AS checked_in
        FROM events e LEFT JOIN attendees a ON a.event_id=e.id
        WHERE e.id=? GROUP BY e.id
    """, (event_id,)).fetchone()
    db.close()
    if not event:
        return jsonify({"success": False, "message": "Event not found."}), 404
    return jsonify(dict(event))
