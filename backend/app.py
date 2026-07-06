from dotenv import load_dotenv
load_dotenv()

from flask import Flask, request, jsonify
from flask_cors import CORS

import config
from database.db import init_db
from database import models
from rag.vector_store import retrieve_context
from llm.groq_client import ask_llm
from llm.prompt_builder import build_prompt
from tasks.executor import build_task_from_tool_call
from tasks.handlers import execute_task, run_readonly_task

app = Flask(__name__)
CORS(app)  # allows the React dev server to call this API

init_db()


@app.route("/api/sessions", methods=["GET"])
def get_sessions():
    return jsonify(models.get_all_sessions())


@app.route("/api/sessions", methods=["POST"])
def new_session():
    session = models.create_session()
    return jsonify(session)


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json
    session_id = data["session_id"]
    user_text = data["text"]

    # 1. Save the user's message
    models.save_message(session_id, role="user", text=user_text)

    # 2. Retrieve relevant document chunks
    context_chunks = retrieve_context(user_text)

    # 3. Ask the LLM (it decides: plain answer, or a tool call)
    prompt = build_prompt(user_text, context_chunks)
    result = ask_llm(prompt)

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
        message = models.save_message(session_id, role="assistant", text=result["content"])

    return jsonify(message)


@app.route("/api/tasks/confirm", methods=["POST"])
def confirm_task():
    # frontend sends the message_id (see onTaskConfirm in ChatWindow.tsx)
    message_id = request.json["message_id"]
    task = models.get_task_by_message_id(message_id)

    if not task:
        return jsonify({"error": "Task not found"}), 404

    models.update_task_status(task["id"], "confirmed")
    result_text = execute_task(task["type"], task["fields"])

    # Add the outcome as a new chat message so it actually shows up in the UI
    session_id = models.get_session_id_for_message(message_id)
    confirmation_message = models.save_message(session_id, role="assistant", text=result_text)

    return jsonify({"status": "confirmed", "message": confirmation_message})


@app.route("/api/tasks/cancel", methods=["POST"])
def cancel_task():
    message_id = request.json["message_id"]
    task = models.get_task_by_message_id(message_id)

    if not task:
        return jsonify({"error": "Task not found"}), 404

    models.update_task_status(task["id"], "cancelled")
    return jsonify({"status": "cancelled"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)