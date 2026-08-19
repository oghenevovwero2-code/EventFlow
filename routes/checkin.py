from flask import Blueprint, jsonify, request
from database import get_db

checkin_bp = Blueprint("checkin", __name__)

@checkin_bp.post("")
def checkin():
    data = request.get_json(silent=True) or {}
    ticket_id = str(data.get("ticket_id", "")).strip().upper()

    if not ticket_id:
        return jsonify({"success": False, "message": "Ticket ID is required."}), 400

    db = get_db()
    attendee = db.execute("""
        SELECT a.*, e.name AS event_name
        FROM attendees a JOIN events e ON e.id=a.event_id
        WHERE a.ticket_id=?
    """, (ticket_id,)).fetchone()

    if not attendee:
        db.close()
        return jsonify({"success": False, "message": "Invalid ticket ❌"}), 404

    if attendee["checked_in"]:
        db.close()
        return jsonify({
            "success": False,
            "already_checked_in": True,
            "message": "This ticket has already been checked in ⚠️",
            "attendee": dict(attendee)
        }), 409

    db.execute("""
        UPDATE attendees
        SET checked_in=1, checked_in_at=CURRENT_TIMESTAMP
        WHERE ticket_id=?
    """, (ticket_id,))
    db.commit()
    db.close()

    return jsonify({
        "success": True,
        "message": "Check-in successful ✅",
        "attendee": dict(attendee)
    })
