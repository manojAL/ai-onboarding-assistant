import ollama
import config
from tasks.tool_definitions import TOOLS


def ask_llm(prompt):
    """
    Sends the prompt + tool definitions to Ollama.
    Returns a dict: either {"type": "text", "content": "..."}
    or {"type": "tool_call", "name": "...", "arguments": {...}}
    """
    response = ollama.chat(
        model=config.LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
        tools=TOOLS,
    )

    message = response["message"]

    tool_calls = message.get("tool_calls")
    if tool_calls:
        call = tool_calls[0]  # handle one tool call at a time, kept simple
        return {
            "type": "tool_call",
            "name": call["function"]["name"],
            "arguments": call["function"]["arguments"],
        }

    return {"type": "text", "content": message["content"]}