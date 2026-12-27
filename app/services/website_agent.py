import json
from uuid import uuid4

from app.config import MODEL, WEBSITE_PROMPT
from app.services.file_tools import FILE_FUNCTIONS, FILE_TOOLS, check_exists
from groq import BadRequestError, Groq

client = Groq()

REQUIRED_FILES = ["index.html", "style.css", "script.js"]


def run_tool(call) -> str:
    try:
        args = json.loads(call.function.arguments)
        return str(FILE_FUNCTIONS[call.function.name](**args))
    except Exception as e:
        return f"Error occurred while running tool: {e}"


def find_missing(folder: str) -> list[str]:
    missing = []
    for name in REQUIRED_FILES:
        try:
            check_exists(f"{folder}/{name}", "file")
        except FileNotFoundError:
            missing.append(name)
    return missing


def build_website(description: str, folder: str | None = None) -> dict:
    if folder:
        check_exists(folder, "directory")   # error if there is no such site
        task = f"Folder: {folder}\nThis site already exists. Change it: {description}"
    else:
        folder = f"site_{uuid4().hex[:8]}"
        task = f"Folder: {folder}\nCreate a new website: {description}"

    messages = [WEBSITE_PROMPT, {"role": "user", "content": task}]

    for _ in range(15):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=FILE_TOOLS,
            )
        except BadRequestError as e:
            if "tool_use_failed" in str(e):
                continue   # bad tool call, try again
            raise
        msg = response.choices[0].message

        if msg.tool_calls:
            messages.append(msg)
            for call in msg.tool_calls:
                result = run_tool(call)
                print(call.function.name, "->", result[:100])
                messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
            continue

        # no tool call: the LLM says it is done, so check
        missing = find_missing(folder)
        if not missing:
            return {"folder": folder, "summary": msg.content or "Website created."}

        messages.append({"role": "assistant", "content": msg.content or ""})
        messages.append({"role": "user", "content": f"Missing in {folder}: {missing}. Create them."})

    raise RuntimeError(f"Website not finished. Missing files: {find_missing(folder)}")