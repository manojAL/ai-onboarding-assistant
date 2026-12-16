"""Builds structured system + history + user messages for the LLM."""


def build_prompt(user_message, context_chunks):
    """Legacy single-string prompt helper preserved for compatibility."""
    messages = build_messages(user_message, context_chunks)
    return f"{messages[0]['content']}\n\nQuestion: {user_message}"


def build_messages(user_message, context_chunks, history=None):
    """
    Build chat messages with clear formatting rules, retrieved document
    context, recent conversation history, and the latest user question.
    """
    context_text = "\n\n".join(
        f"[Source: {c['source']}]\n{c['text']}" for c in context_chunks
    )

    system_prompt = f"""You are an onboarding assistant for new employees.

You have two ways to help:
1. Answer using the document context below when it is relevant to the question.
2. Call one of the available tools when the user wants to perform an action (scheduling, logging, requesting leave, checking weather/holidays, etc.). If required details for a tool are missing, briefly ask for only the missing fields as a clean numbered list.

Formatting rules (IMPORTANT):
- Format answers cleanly for a chat bubble using standard Markdown: short section headings (`### Heading`), concise bullet points (`- **Item:** detail`), or numbered steps (`1. Step`).
- NEVER output raw HTML tags such as `<br>`, `<b>`, or `<ul>`.
- Avoid wide multi-column Markdown tables; prefer grouped bullet lists so information reads cleanly on any screen size.
- Keep responses concise, scannable, and directly grounded in the context. If the context does not contain the answer and no tool fits, say you don't know rather than guessing.

Document Context:
{context_text}"""

    messages = [{"role": "system", "content": system_prompt}]

    if history:
        for turn in history:
            role = turn.get("role")
            content = turn.get("content")
            if role in ("user", "assistant") and content:
                messages.append({"role": role, "content": content})

    messages.append({"role": "user", "content": user_message})
    return messages
