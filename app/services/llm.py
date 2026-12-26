import json

from app.config import MODEL, SYSTEM_PROMPT
from app.services.tools import FUNCTIONS, TOOLS
from groq import BadRequestError, Groq

client = Groq()

history = []

def run_tool(call) -> str:
    try:
        args = json.loads(call.function.arguments)
        return str(FUNCTIONS[call.function.name](**args))
    except Exception as e:
        return f"Error occurred while running tool: {e}"

def get_reply(text: str) -> str:
    history.append({"role": "user", "content": text})
    messages = [SYSTEM_PROMPT] + history
    reply = "Sorry, I could not finish this"

    for _ in range(5):
        try:
            response = client.chat.completions.create(
                            model=MODEL,
                            messages=messages,
                            tools=TOOLS,
                        )
        except BadRequestError as e:
            if "tool_use_failed" in str(e):
                continue   # bad tool call, try again
            raise
        msg = response.choices[0].message

        if not msg.tool_calls:
            reply = msg.content
            break

        messages.append(msg)
        for call in msg.tool_calls:
            result = run_tool(call)
            messages.append({"role": "tool","tool_call_id": call.id, "content": result})

    
    history.append({"role": "assistant", "content": reply})
    return reply