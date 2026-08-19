from flask import Blueprint, jsonify, request
from database import get_db
import secrets

registration_bp = Blueprint("registration", __name__)

@registration_bp.post("/<int:event_id>")
def register(event_id):
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()

    if not name or not email:
        return jsonify({"success": False, "message": "Name and email are required."}), 400

    db = get_db()
    event = db.execute("SELECT * FROM events WHERE id=?", (event_id,)).fetchone()
    if not event:
        db.close()
        return jsonify({"success": False, "message": "Event not found."}), 404

    count = db.execute("SELECT COUNT(*) AS n FROM attendees WHERE event_id=?", (event_id,)).fetchone()["n"]
    if count >= event["capacity"]:
        db.close()
        return jsonify({"success": False, "message": "This event is full."}), 409

    existing = db.execute(
        "SELECT * FROM attendees WHERE event_id=? AND lower(email)=lower(?)",
        (event_id, email)
    ).fetchone()
    if existing:
        db.close()
        return jsonify({
            "success": False,
            "message": "This email is already registered for this event.",
            "ticket_id": existing["ticket_id"]
        }), 409

    ticket_id = "EVT-" + secrets.token_hex(5).upper()
    db.execute("""
        INSERT INTO attendees(event_id, name, email, ticket_id)
        VALUES (?, ?, ?, ?)
    """, (event_id, name, email, ticket_id))
    db.commit()
    db.close()

    return jsonify({
        "success": True,
        "message": "Registration successful 🎟️",
        "ticket_id": ticket_id,
        "name": name,
        "event": event["name"]
    }), 201

@registration_bp.get("/ticket/<ticket_id>")
def get_ticket(ticket_id):
    db = get_db()
    row = db.execute("""
        SELECT a.*, e.name AS event_name, e.date AS event_date, e.venue AS event_venue
        FROM attendees a JOIN events e ON e.id=a.event_id
        WHERE a.ticket_id=?
    """, (ticket_id,)).fetchone()
    db.close()
    if not row:
        return jsonify({"success": False, "message": "Ticket not found."}), 404
    return jsonify(dict(row))
