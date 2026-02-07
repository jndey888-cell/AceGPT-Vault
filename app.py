import sqlite3
import os
from flask import Flask, request, jsonify

app = Flask(__name__)

BASE_DIR = "vaults"

# Create folder for databases
os.makedirs(BASE_DIR, exist_ok=True)


def get_db(vault):

    # Clean name (security)
    vault = vault.replace(" ", "_").lower()

    path = os.path.join(BASE_DIR, f"{vault}.db")

    conn = sqlite3.connect(path)
    c = conn.cursor()

    # Create tables if not exist
    c.execute("""
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        content TEXT,
        tag TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS mocks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        topic TEXT,
        score INTEGER,
        total INTEGER,
        feedback TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()

    return conn


@app.route("/")
def home():
    return "AceGPT Multi-Vault Memory Running 🚀"


# Save Note
@app.route("/save-note", methods=["POST"])
def save_note():

    data = request.json

    vault = data.get("vault", "default")

    title = data.get("title")
    content = data.get("content")
    tag = data.get("tag")

    conn = get_db(vault)
    c = conn.cursor()

    c.execute(
        "INSERT INTO notes (title, content, tag) VALUES (?, ?, ?)",
        (title, content, tag)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "status": "saved",
        "vault": vault
    })


# Get Notes from Vault
@app.route("/get-notes")
def get_notes():

    vault = request.args.get("vault", "default")

    conn = get_db(vault)
    c = conn.cursor()

    c.execute("SELECT * FROM notes ORDER BY created_at DESC")

    rows = c.fetchall()

    conn.close()

    return jsonify({
        "vault": vault,
        "notes": rows
    })


# Save Mock
@app.route("/save-mock", methods=["POST"])
def save_mock():

    data = request.json

    vault = data.get("vault", "default")

    topic = data.get("topic")
    score = data.get("score")
    total = data.get("total")
    feedback = data.get("feedback")

    conn = get_db(vault)
    c = conn.cursor()

    c.execute("""
    INSERT INTO mocks (topic, score, total, feedback)
    VALUES (?, ?, ?, ?)
    """, (topic, score, total, feedback))

    conn.commit()
    conn.close()

    return jsonify({
        "status": "mock_saved",
        "vault": vault
    })


# Get Mock Report
@app.route("/mock-report")
def mock_report():

    vault = request.args.get("vault", "default")

    conn = get_db(vault)
    c = conn.cursor()

    c.execute("SELECT * FROM mocks ORDER BY created_at DESC")

    rows = c.fetchall()

    conn.close()

    return jsonify({
        "vault": vault,
        "mocks": rows
    })


if __name__ == "__main__":
    app.run()
