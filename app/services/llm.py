from app.config import MODEL, SYSTEM_PROMPT
from groq import Groq

client = Groq()

history = []

def get_reply(text: str) -> str:
    history.append({"role": "user", "content": text})

    response = client.chat.completions.create(
        model=MODEL,
        messages=[SYSTEM_PROMPT] + history,
    )

    reply = response.choices[0].message.content
    history.append({"role": "assistant", "content": reply})
    return reply