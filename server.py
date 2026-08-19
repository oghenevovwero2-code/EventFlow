from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from database import init_db, get_db
from routes.checkin import checkin_bp
from routes.events import events_bp
from routes.registration import registration_bp

app = Flask(__name__, static_folder="public")
CORS(app)
init_db()

app.register_blueprint(checkin_bp, url_prefix="/api/checkin")
app.register_blueprint(events_bp, url_prefix="/api/events")
app.register_blueprint(registration_bp, url_prefix="/api/registration")

@app.route("/")
def home():
    return send_from_directory("public", "index.html")

@app.route("/api/status")
def status():
    return jsonify({"success": True, "message": "EventFlow API is running 🚀"})

@app.route("/api/dashboard")
def dashboard():
    db = get_db()
    events = db.execute("SELECT COUNT(*) AS n FROM events").fetchone()["n"]
    attendees = db.execute("SELECT COUNT(*) AS n FROM attendees").fetchone()["n"]
    checked = db.execute("SELECT COUNT(*) AS n FROM attendees WHERE checked_in=1").fetchone()["n"]
    db.close()
    return jsonify({
        "events": events,
        "registrations": attendees,
        "checked_in": checked
    })

if __name__ == "__main__":
    print("🚀 EventFlow running at http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
