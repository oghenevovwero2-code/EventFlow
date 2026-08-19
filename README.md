# EventFlow

A simple event management MVP for registration and fast host check-in.

## Features
- Create events
- Browse events
- Attendee registration
- Unique ticket IDs
- Host check-in
- Duplicate ticket protection
- SQLite database
- Responsive UI

## Run locally

```bash
python -m pip install -r requirements.txt
python server.py
```

Open http://127.0.0.1:5000

The SQLite database is created automatically as `eventflow.db`.

## Deploying
This is a Flask application. For a production deployment, use a production WSGI server and a persistent database. The included SQLite database is intended for local development/MVP use.


## QR check-in

The check-in page includes a browser camera scanner powered by `html5-qrcode`.
For local development, camera access works on `localhost`/`127.0.0.1`.
For production, deploy over HTTPS and grant the browser camera permission.

The QR code should contain the attendee's unique ticket ID, such as `EVT-ABC123`.
