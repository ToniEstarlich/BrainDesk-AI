from flask import Flask, render_template, request, jsonify, send_from_directory
from pathlib import Path
import sqlite3, uuid, requests
from werkzeug.utils import secure_filename

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
UPLOADS = DATA / "uploads"
DATA.mkdir(exist_ok=True)
UPLOADS.mkdir(exist_ok=True)
DB = DATA / "braindesk.db"
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024

def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS notes (
            id TEXT PRIMARY KEY, title TEXT NOT NULL, body TEXT DEFAULT '',
            color TEXT DEFAULT 'blue', created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        c.execute("""CREATE TABLE IF NOT EXISTS events (
            id TEXT PRIMARY KEY, title TEXT NOT NULL, event_date TEXT NOT NULL,
            details TEXT DEFAULT '', color TEXT DEFAULT 'green')""")
        c.execute("""CREATE TABLE IF NOT EXISTS attachments (
            id TEXT PRIMARY KEY, note_id TEXT, filename TEXT, original_name TEXT,
            FOREIGN KEY(note_id) REFERENCES notes(id))""")

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/notes")
def get_notes():
    with db() as c:
        rows = c.execute("SELECT * FROM notes ORDER BY updated_at DESC").fetchall()
        result = []
        for r in rows:
            n = dict(r)
            n["attachments"] = [dict(a) for a in c.execute(
                "SELECT id, filename, original_name FROM attachments WHERE note_id=?", (n["id"],)
            ).fetchall()]
            result.append(n)
    return jsonify(result)

@app.post("/api/notes")
def save_note():
    data = request.get_json(force=True)
    note_id = data.get("id") or str(uuid.uuid4())
    with db() as c:
        c.execute("""INSERT INTO notes(id,title,body,color) VALUES(?,?,?,?)
          ON CONFLICT(id) DO UPDATE SET title=excluded.title, body=excluded.body,
          color=excluded.color, updated_at=CURRENT_TIMESTAMP""",
          (note_id, data.get("title","Untitled"), data.get("body",""), data.get("color","blue")))
    return jsonify({"id": note_id})

@app.delete("/api/notes/<note_id>")
def delete_note(note_id):
    with db() as c:
        attachments = c.execute("SELECT filename FROM attachments WHERE note_id=?", (note_id,)).fetchall()
        for a in attachments:
            (UPLOADS / a["filename"]).unlink(missing_ok=True)
        c.execute("DELETE FROM attachments WHERE note_id=?", (note_id,))
        c.execute("DELETE FROM notes WHERE id=?", (note_id,))
    return jsonify({"ok": True})

@app.post("/api/upload/<note_id>")
def upload(note_id):
    if "file" not in request.files:
        return jsonify({"error":"No file selected"}), 400
    f = request.files["file"]
    if not f.filename:
        return jsonify({"error":"Empty filename"}), 400
    stored = f"{uuid.uuid4().hex}_{secure_filename(f.filename)}"
    f.save(UPLOADS / stored)
    with db() as c:
        c.execute("INSERT INTO attachments(id,note_id,filename,original_name) VALUES(?,?,?,?)",
                  (str(uuid.uuid4()), note_id, stored, f.filename))
    return jsonify({"filename": stored, "original_name": f.filename, "url": f"/uploads/{stored}"})

@app.get("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOADS, filename)

@app.get("/api/events")
def get_events():
    with db() as c:
        rows = c.execute("SELECT * FROM events ORDER BY event_date").fetchall()
    return jsonify([dict(r) for r in rows])

@app.post("/api/events")
def save_event():
    data = request.get_json(force=True)
    event_id = data.get("id") or str(uuid.uuid4())
    with db() as c:
        c.execute("""INSERT INTO events(id,title,event_date,details,color) VALUES(?,?,?,?,?)
          ON CONFLICT(id) DO UPDATE SET title=excluded.title,event_date=excluded.event_date,
          details=excluded.details,color=excluded.color""",
          (event_id, data.get("title","Event"), data["event_date"],
           data.get("details",""), data.get("color","green")))
    return jsonify({"id": event_id})

@app.delete("/api/events/<event_id>")
def delete_event(event_id):
    with db() as c:
        c.execute("DELETE FROM events WHERE id=?", (event_id,))
    return jsonify({"ok": True})

@app.post("/api/ai")
def ai():
    data = request.get_json(force=True)
    model = data.get("model", "llama3.2")
    prompt = data.get("prompt", "")
    try:
        response = requests.post("http://localhost:11434/api/chat", json={
            "model": model, "stream": False,
            "messages": [{"role":"user","content":prompt}]
        }, timeout=180)
        response.raise_for_status()
        return jsonify({"reply": response.json().get("message",{}).get("content","")})
    except requests.RequestException as e:
        return jsonify({"error": f"Could not reach Ollama. Check that Ollama is running and the model is installed. Details: {e}"}), 503

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=False)
