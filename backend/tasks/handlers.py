"""
Two kinds of task execution:
- run_readonly_task(): runs immediately when the LLM returns the task, no
  confirmation needed (weather, holiday calendar, task status checks)
- execute_task(): runs only after the user clicks Confirm in the UI
  (scheduling, leave requests, IT requests, etc.)
"""

import datetime
from tasks.integrations.weather import get_weather
from tasks.integrations.holiday import check_holidays


def run_readonly_task(task_type, arguments):
    if task_type == "get_weather":
        return get_weather(arguments.get("location"), arguments.get("date"))

    if task_type == "check_holiday_calendar":
        return check_holidays(arguments.get("month_or_range"), arguments.get("region", "US"))

    if task_type == "check_task_status":
        # Placeholder — swap in a real lookup against your tasks table if needed.
        return "Status tracking for past tasks isn't connected to a live system yet."

    return "No result available."


def execute_task(task_type, fields):
    """
    fields: list of {label, value} dicts, as stored in the task.
    Returns a short human-readable result string, shown to the user as a
    new chat message once they confirm the task.
    """
    print(f"[{datetime.datetime.now()}] Executing task: {task_type} -> {fields}")

    # Mocked for now — swap in real integrations (Calendar API, leave-management
    # system, ticketing system, etc.) per task_type without touching any other file.
    field_map = {f["label"]: f["value"] for f in fields}

    if task_type == "schedule_meeting":
        return f"Meeting '{field_map.get('Title')}' scheduled for {field_map.get('Date')} at {field_map.get('Time')}."
    if task_type == "request_leave":
        return f"{field_map.get('Leave type')} request submitted for {field_map.get('Start date')} to {field_map.get('End date')}."
    if task_type == "submit_it_request":
        return f"IT request submitted: {field_map.get('Request type')}. You'll be notified once it's processed."
    if task_type == "log_task":
        return f"Logged '{field_map.get('Task name')}' as {field_map.get('Status')}."
    if task_type == "set_reminder":
        return f"Reminder set: \"{field_map.get('Reminder')}\" on {field_map.get('Date')} at {field_map.get('Time')}."
    if task_type == "book_onboarding_session":
        return f"'{field_map.get('Session type')}' booked for {field_map.get('Preferred date')} at {field_map.get('Preferred time')}."
    if task_type == "escalate_issue":
        return f"Issue escalated ({field_map.get('Urgency')} urgency) — a team member will follow up shortly."

    return f"{task_type.replace('_', ' ').title()} completed successfully."