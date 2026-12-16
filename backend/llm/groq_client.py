import os
import json
from groq import Groq, BadRequestError
import config
from tasks.tool_definitions import TOOLS

_client = None


def get_client():
    global _client
    if _client is None:
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GROQ_API_KEY environment variable not set. "
                "Get a free key at https://console.groq.com/keys"
            )
        _client = Groq(api_key=api_key)
    return _client


def ask_llm(prompt_or_messages):
    """
    Sends the prompt (or chat messages list) + tool definitions to Groq.
    Returns a dict: either {"type": "text", "content": "..."}
    or {"type": "tool_call", "name": "...", "arguments": {...}}
    """
    if isinstance(prompt_or_messages, str):
        messages = [{"role": "user", "content": prompt_or_messages}]
    else:
        messages = prompt_or_messages

    try:
        response = get_client().chat.completions.create(
            model=config.GROQ_MODEL,
            messages=messages,
            tools=TOOLS,
        )
    except BadRequestError:
        # The model occasionally produces a malformed tool call (tool_use_failed).
        # Retry once without tools so the user still gets a plain-text answer
        # instead of a crashed request.
        response = get_client().chat.completions.create(
            model=config.GROQ_MODEL,
            messages=messages,
        )
        return {"type": "text", "content": response.choices[0].message.content}

    message = response.choices[0].message

    if message.tool_calls:
        call = message.tool_calls[0]  # handle one tool call at a time, kept simple
        return {
            "type": "tool_call",
            "name": call.function.name,
            "arguments": json.loads(call.function.arguments),
        }

    return {"type": "text", "content": message.content}