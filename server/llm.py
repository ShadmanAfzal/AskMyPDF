import ollama
from .config import CHAT_MODEL

def stream_answer(question: str, context: str):
    system_prompt = """
        You are a helpful assistant.
        Answer the question ONLY using the provided context.
        If the answer is not in the context, say you don't know.
        Be concise, clear, and human-readable.
    """

    stream = ollama.chat(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"""
                    Context:
                    {context}

                    Question:
                    {question}
                """
            }
        ],
        stream=True
    )

    for chunk in stream:
        if "message" in chunk:
            yield chunk["message"]["content"]
