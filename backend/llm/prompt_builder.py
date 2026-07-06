def build_prompt(user_message, context_chunks):
    context_text = "\n\n".join(
        f"[Source: {c['source']}]\n{c['text']}" for c in context_chunks
    )

    return f"""You are an onboarding assistant for new employees.

You have two ways to help:
1. Answer using the document context below, if it's relevant to the question.
2. Call one of the available tools if the user is asking you to perform an action
   (like scheduling, logging, requesting leave, etc.)

If the context doesn't contain the answer and no tool fits, say you don't know
rather than guessing.

Context:
{context_text}

Question: {user_message}
"""