"""Input validation helpers for API request payloads."""

import re
import uuid
import config


class ValidationError(Exception):
    """Raised when incoming request data fails validation."""

    def __init__(self, message, field=None, status_code=400):
        super().__init__(message)
        self.message = message
        self.field = field
        self.status_code = status_code


_CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def require_json_dict(payload):
    """Ensure the parsed JSON request body is a dictionary."""
    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a valid JSON object.")
    return payload


def validate_uuid(value, field_name):
    """Validate that a field is a non-empty UUID string."""
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"'{field_name}' is required.", field=field_name)
    cleaned = value.strip()
    try:
        parsed = uuid.UUID(cleaned)
    except ValueError:
        raise ValidationError(f"'{field_name}' must be a valid UUID.", field=field_name)
    return str(parsed)


def validate_chat_payload(payload):
    """Validate POST /api/chat payload and return (session_id, text)."""
    data = require_json_dict(payload)
    session_id = validate_uuid(data.get("session_id"), "session_id")

    raw_text = data.get("text")
    if not isinstance(raw_text, str):
        raise ValidationError("'text' must be a string.", field="text")

    if _CONTROL_CHAR_RE.search(raw_text):
        raise ValidationError("'text' contains unsupported control characters.", field="text")

    text = raw_text.strip()
    if not text:
        raise ValidationError("Message cannot be empty.", field="text")

    if len(text) > config.MAX_MESSAGE_LENGTH:
        raise ValidationError(
            f"Message is too long (maximum {config.MAX_MESSAGE_LENGTH} characters).",
            field="text",
        )

    return session_id, text


def validate_message_action_payload(payload):
    """Validate POST /api/tasks/confirm and /api/tasks/cancel payloads."""
    data = require_json_dict(payload)
    return validate_uuid(data.get("message_id"), "message_id")


def validate_session_payload(payload):
    """Validate optional POST /api/sessions payload and return sanitized title."""
    if payload is None:
        return "New chat"
    data = require_json_dict(payload)
    raw_title = data.get("title")
    if raw_title is None:
        return "New chat"
    if not isinstance(raw_title, str):
        raise ValidationError("'title' must be a string.", field="title")
    if _CONTROL_CHAR_RE.search(raw_title):
        raise ValidationError("'title' contains unsupported control characters.", field="title")
    title = " ".join(raw_title.strip().split())
    if not title:
        return "New chat"
    if len(title) > config.MAX_SESSION_TITLE_LENGTH:
        raise ValidationError(
            f"Title must be at most {config.MAX_SESSION_TITLE_LENGTH} characters.",
            field="title",
        )
    return title
