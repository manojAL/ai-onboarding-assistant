"""
Actual task execution logic, run only after the user clicks Confirm
in the frontend (read-only tasks run immediately, no confirm needed).

These are mocked (just log + return success) — swap in real integrations
later (Google Calendar API, a leave-management DB, etc.) without touching
any other file.
"""

import datetime


def execute_task(task_type, fields):
    """
    fields: list of {label, value} dicts, as stored in the task.
    Returns a short human-readable result string.
    """
    print(f"[{datetime.datetime.now()}] Executing task: {task_type} -> {fields}")

    # In a real system, branch per task_type and call the real integration.
    # For now, every task just "succeeds" so the flow can be demoed end-to-end.
    return f"Done — {task_type.replace('_', ' ')} completed successfully."