"""
Task Manager REST API  (Flask + MongoDB)
Endpoints (CRUD):
  POST   /api/tasks        -> Create
  GET    /api/tasks        -> Read all
  GET    /api/tasks/<id>   -> Read one
  PUT    /api/tasks/<id>   -> Update
  DELETE /api/tasks/<id>   -> Delete
"""
import os
from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId
import certifi
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS
from pymongo import MongoClient

load_dotenv()  # reads backend/.env

# The frontend folder sits next to the backend folder.
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")

# Flask will also serve the frontend files, so ONE server runs the whole app.
app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
CORS(app)

# ---- Database connection ----
client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"),
                     serverSelectionTimeoutMS=5000,
                     tlsCAFile=certifi.where())
db = client[os.getenv("DB_NAME", "taskdb")]
tasks = db["tasks"]  # a "collection" is like a table


# ---- Helpers ----
def to_json(doc):
    """MongoDB's _id is an ObjectId; convert it to a plain string for JSON."""
    return {
        "id": str(doc["_id"]),
        "title": doc["title"],
        "description": doc.get("description", ""),
        "done": doc.get("done", False),
        "created_at": doc["created_at"].isoformat(),
    }


def parse_id(task_id):
    try:
        return ObjectId(task_id)
    except (InvalidId, TypeError):
        return None


def error(message, status):
    return jsonify({"error": message}), status


# ---- Routes ----
@app.get("/")
def home():
    return app.send_static_file("index.html")


@app.get("/api/health")
def health():
    try:
        client.admin.command("ping")
        return jsonify({"status": "ok", "database": "connected"})
    except Exception as exc:
        return jsonify({"status": "error", "database": str(exc)}), 500


# CREATE
@app.post("/api/tasks")
def create_task():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    if not title:
        return error("Title is required.", 400)

    doc = {
        "title": title,
        "description": str(data.get("description", "")).strip(),
        "done": False,
        "created_at": datetime.now(timezone.utc),
    }
    doc["_id"] = tasks.insert_one(doc).inserted_id
    return jsonify(to_json(doc)), 201


# READ (all)
@app.get("/api/tasks")
def list_tasks():
    docs = tasks.find().sort("created_at", -1)
    return jsonify([to_json(d) for d in docs])


# READ (one)
@app.get("/api/tasks/<task_id>")
def get_task(task_id):
    oid = parse_id(task_id)
    if oid is None:
        return error("Invalid task id.", 400)
    doc = tasks.find_one({"_id": oid})
    if doc is None:
        return error("Task not found.", 404)
    return jsonify(to_json(doc))


# UPDATE
@app.put("/api/tasks/<task_id>")
def update_task(task_id):
    oid = parse_id(task_id)
    if oid is None:
        return error("Invalid task id.", 400)

    data = request.get_json(silent=True) or {}
    changes = {}
    if "title" in data:
        title = str(data["title"]).strip()
        if not title:
            return error("Title cannot be empty.", 400)
        changes["title"] = title
    if "description" in data:
        changes["description"] = str(data["description"]).strip()
    if "done" in data:
        changes["done"] = bool(data["done"])
    if not changes:
        return error("Nothing to update.", 400)

    result = tasks.update_one({"_id": oid}, {"$set": changes})
    if result.matched_count == 0:
        return error("Task not found.", 404)
    return jsonify(to_json(tasks.find_one({"_id": oid})))


# DELETE
@app.delete("/api/tasks/<task_id>")
def delete_task(task_id):
    oid = parse_id(task_id)
    if oid is None:
        return error("Invalid task id.", 400)
    result = tasks.delete_one({"_id": oid})
    if result.deleted_count == 0:
        return error("Task not found.", 404)
    return jsonify({"message": "Task deleted."})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5001)), debug=True)
