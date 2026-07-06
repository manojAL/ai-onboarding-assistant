"""
One JSON schema per task, in the format Ollama's tool-calling expects.
The LLM reads the 'description' to decide if a task matches the user's
message, then returns the 'parameters' filled in.

Field 'label' strings below match exactly what TaskCard.tsx displays,
so handlers.py can build the fields list directly from these names.
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "schedule_meeting",
            "description": "Schedule a meeting on the calendar",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Meeting title"},
                    "date": {"type": "string", "description": "Date, e.g. 2026-07-09"},
                    "time": {"type": "string", "description": "Time, e.g. 2:00 PM"},
                    "attendees": {"type": "string", "description": "Who is attending (optional)"},
                    "duration_minutes": {"type": "string", "description": "Length in minutes (optional)"},
                },
                "required": ["title", "date", "time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "log_task",
            "description": "Log a completed or in-progress onboarding task",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_name": {"type": "string"},
                    "status": {"type": "string", "description": "e.g. completed, in-progress"},
                    "date": {"type": "string", "description": "optional, defaults to today"},
                },
                "required": ["task_name", "status"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "request_leave",
            "description": "Request leave / time off",
            "parameters": {
                "type": "object",
                "properties": {
                    "leave_type": {"type": "string", "description": "sick, casual, or vacation"},
                    "start_date": {"type": "string"},
                    "end_date": {"type": "string"},
                    "reason": {"type": "string", "description": "optional"},
                },
                "required": ["leave_type", "start_date", "end_date"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "set_reminder",
            "description": "Set a reminder for the user",
            "parameters": {
                "type": "object",
                "properties": {
                    "reminder_text": {"type": "string"},
                    "date": {"type": "string"},
                    "time": {"type": "string"},
                },
                "required": ["reminder_text", "date", "time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "submit_it_request",
            "description": "Submit an IT support or access request",
            "parameters": {
                "type": "object",
                "properties": {
                    "request_type": {"type": "string", "description": "e.g. software access, hardware issue"},
                    "description": {"type": "string"},
                },
                "required": ["request_type", "description"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather for a location. Read-only, does not need confirmation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string"},
                    "date": {"type": "string", "description": "optional, defaults to today"},
                },
                "required": ["location"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_holiday_calendar",
            "description": "Check public holidays for a month or date range. Read-only.",
            "parameters": {
                "type": "object",
                "properties": {
                    "month_or_range": {"type": "string"},
                    "region": {"type": "string", "description": "optional"},
                },
                "required": ["month_or_range"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "book_onboarding_session",
            "description": "Book an onboarding or orientation session",
            "parameters": {
                "type": "object",
                "properties": {
                    "session_type": {"type": "string", "description": "e.g. HR orientation, IT walkthrough"},
                    "preferred_date": {"type": "string"},
                    "preferred_time": {"type": "string"},
                },
                "required": ["session_type", "preferred_date", "preferred_time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_task_status",
            "description": "Check the status of a previously created task. Read-only.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id_or_name": {"type": "string"},
                },
                "required": ["task_id_or_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "escalate_issue",
            "description": "Escalate an issue to a human for urgent attention",
            "parameters": {
                "type": "object",
                "properties": {
                    "issue_type": {"type": "string"},
                    "description": {"type": "string"},
                    "urgency": {"type": "string", "description": "low, medium, or high"},
                },
                "required": ["issue_type", "description", "urgency"],
            },
        },
    },
]

# Task types considered read-only — skip the confirm/cancel step for these
READ_ONLY_TASKS = {"get_weather", "check_holiday_calendar", "check_task_status"}

# Human-friendly titles shown in the TaskCard header
TASK_TITLES = {
    "schedule_meeting": "Schedule meeting",
    "log_task": "Log task",
    "request_leave": "Request leave",
    "set_reminder": "Set reminder",
    "submit_it_request": "Submit IT request",
    "get_weather": "Weather",
    "check_holiday_calendar": "Holiday calendar",
    "book_onboarding_session": "Book onboarding session",
    "check_task_status": "Task status",
    "escalate_issue": "Escalate issue",
}

# Maps each tool's argument names -> the display label TaskCard should show
FIELD_LABELS = {
    "schedule_meeting": {"title": "Title", "date": "Date", "time": "Time", "attendees": "Attendees", "duration_minutes": "Duration"},
    "log_task": {"task_name": "Task name", "status": "Status", "date": "Date"},
    "request_leave": {"leave_type": "Leave type", "start_date": "Start date", "end_date": "End date", "reason": "Reason"},
    "set_reminder": {"reminder_text": "Reminder", "date": "Date", "time": "Time"},
    "submit_it_request": {"request_type": "Request type", "description": "Description"},
    "get_weather": {"location": "Location", "date": "Date"},
    "check_holiday_calendar": {"month_or_range": "Month/range", "region": "Region"},
    "book_onboarding_session": {"session_type": "Session type", "preferred_date": "Preferred date", "preferred_time": "Preferred time"},
    "check_task_status": {"task_id_or_name": "Task"},
    "escalate_issue": {"issue_type": "Issue type", "description": "Description", "urgency": "Urgency"},
}