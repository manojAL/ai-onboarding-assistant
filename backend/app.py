from dotenv import load_dotenv
load_dotenv()

from flask import Flask, request, jsonify
from flask_cors import CORS

import config
from database.db import init_db
from database import models
from rag.vector_store import retrieve_context
from llm.groq_client import ask_llm
from llm.prompt_builder import build_messages
from tasks.executor import build_task_from_tool_call
from tasks.handlers import execute_task, run_readonly_task
from validators import (
    ValidationError,
    validate_chat_payload,
    validate_message_action_payload,
    validate_session_payload,
    validate_uuid,
)
from rate_limiter import rate_limit

app = Flask(__name__)
CORS(app)  # allows the React dev server to call this API

init_db()


@app.errorhandler(ValidationError)
def handle_validation_error(err):
    payload = {"error": err.message, "code": "VALIDATION_ERROR"}
    if err.field:
        payload["field"] = err.field
    return jsonify(payload), err.status_code


@app.errorhandler(500)
def handle_server_error(_err):
    return jsonify({"error": "Internal server error. Please try again.", "code": "INTERNAL_ERROR"}), 500


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/api/sessions", methods=["GET"])
@rate_limit("default")
def get_sessions():
    return jsonify(models.get_all_sessions())


@app.route("/api/sessions", methods=["POST"])
@rate_limit("sessions_write")
def new_session():
    payload = request.get_json(silent=True)
    title = validate_session_payload(payload)
    session = models.create_session(title=title)
    return jsonify(session), 201


@app.route("/api/sessions/<session_id>", methods=["DELETE"])
@rate_limit("sessions_write")
def remove_session(session_id):
    valid_id = validate_uuid(session_id, "session_id")
    deleted = models.delete_session(valid_id)
    if not deleted:
        return jsonify({"error": "Session not found.", "code": "NOT_FOUND"}), 404
    return jsonify({"status": "deleted", "id": valid_id})


def _should_attach_sources(reply_text, context_chunks):
    if not context_chunks or not reply_text:
        return False
    lowered = reply_text.lower()
    skip_phrases = (
        "could you let me know",
        "please provide",
        "what details",
        "i don't know",
        "i do not know",
        "not listed in the provided",
        "not mentioned in the provided",
    )
    return not any(phrase in lowered for phrase in skip_phrases)


@app.route("/api/chat", methods=["POST"])
@rate_limit("chat")
def chat():
    session_id, user_text = validate_chat_payload(request.get_json(silent=True))

    if not models.session_exists(session_id):
        return jsonify({"error": "Chat session not found.", "code": "NOT_FOUND"}), 404

    # Fetch conversation history before saving the new message
    history = models.get_recent_chat_history(session_id)

    # 1. Save the user's message and auto-title the session on its first message
    models.save_message(session_id, role="user", text=user_text)
    session_title = models.update_session_title_if_default(session_id, user_text)

    # 2. Retrieve relevant document chunks
    context_chunks = retrieve_context(user_text)

    # 3. Ask the LLM with context + conversation history
    messages = build_messages(user_text, context_chunks, history=history)
    result = ask_llm(messages)

    # 4. Save + return the assistant's reply in the shape the frontend expects
    if result["type"] == "tool_call":
        task = build_task_from_tool_call(result["name"], result["arguments"])

        # Read-only tasks (weather, holidays, task status) run immediately —
        # no confirm button, so fetch the real result right now and show it
        # as an extra field on the card.
        if task.get("readOnly"):
            outcome = run_readonly_task(result["name"], result["arguments"])
            task["fields"].append({"label": "Result", "value": outcome})

        reply_text = f"Here's the {task['title'].lower()} I've prepared:"
        message = models.save_message(session_id, role="assistant", text=reply_text, task=task)
    else:
        sources = (
            list(dict.fromkeys(c["source"] for c in context_chunks))
            if _should_attach_sources(result["content"], context_chunks)
            else None
        )
        message = models.save_message(
            session_id, role="assistant", text=result["content"], sources=sources
        )

    if session_title:
        message["session_title"] = session_title

    return jsonify(message)


@app.route("/api/tasks/confirm", methods=["POST"])
@rate_limit("tasks")
def confirm_task():
    message_id = validate_message_action_payload(request.get_json(silent=True))
    task = models.get_task_by_message_id(message_id)

    if not task:
        return jsonify({"error": "Task not found.", "code": "NOT_FOUND"}), 404
    if task.get("readOnly"):
        return jsonify({"error": "Read-only tasks cannot be confirmed.", "code": "INVALID_TASK_STATE"}), 400
    if task.get("status") != "pending":
        return jsonify({"error": f"Task is already {task['status']}.", "code": "INVALID_TASK_STATE"}), 409

    models.update_task_status(task["id"], "confirmed")
    result_text = execute_task(task["type"], task["fields"])

    # Add the outcome as a new chat message so it actually shows up in the UI
    session_id = models.get_session_id_for_message(message_id)
    confirmation_message = models.save_message(session_id, role="assistant", text=result_text)

    return jsonify({"status": "confirmed", "message": confirmation_message})


@app.route("/api/tasks/cancel", methods=["POST"])
@rate_limit("tasks")
def cancel_task():
    message_id = validate_message_action_payload(request.get_json(silent=True))
    task = models.get_task_by_message_id(message_id)

    if not task:
        return jsonify({"error": "Task not found.", "code": "NOT_FOUND"}), 404
    if task.get("readOnly"):
        return jsonify({"error": "Read-only tasks cannot be cancelled.", "code": "INVALID_TASK_STATE"}), 400
    if task.get("status") != "pending":
        return jsonify({"error": f"Task is already {task['status']}.", "code": "INVALID_TASK_STATE"}), 409

    models.update_task_status(task["id"], "cancelled")
    return jsonify({"status": "cancelled"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
