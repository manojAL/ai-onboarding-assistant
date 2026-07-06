"""
Turns a raw tool call from Ollama (name + arguments dict) into a Task
object shaped exactly like the frontend's Task type:
    { type, title, status?, readOnly?, fields: [{label, value}, ...] }
"""

from tasks.tool_definitions import READ_ONLY_TASKS, TASK_TITLES, FIELD_LABELS


def build_task_from_tool_call(tool_name, arguments):
    labels = FIELD_LABELS.get(tool_name, {})

    fields = []
    for key, value in arguments.items():
        if value in (None, ""):
            continue  # skip empty optional fields
        label = labels.get(key, key)
        fields.append({"label": label, "value": str(value)})

    task = {
        "type": tool_name,
        "title": TASK_TITLES.get(tool_name, tool_name),
        "fields": fields,
    }

    if tool_name in READ_ONLY_TASKS:
        task["readOnly"] = True
    else:
        task["status"] = "pending"

    return task