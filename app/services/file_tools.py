from pathlib import Path

# file_tools.py -> services -> app -> base_llm
BASE_DIR = Path(__file__).resolve().parents[2] / "generated_sites"
BASE_DIR.mkdir(exist_ok=True)


def safe_path(path: str) -> Path:
    """Return the full path, or raise if it is outside generated_sites."""
    full_path = (BASE_DIR / path).resolve()
    if full_path == BASE_DIR or not full_path.is_relative_to(BASE_DIR):
        raise ValueError(f"Path not allowed: {path}")
    return full_path


def check_exists(path: str, kind: str) -> None:
    """Raise if the file or directory is not there. kind: 'file' or 'directory'."""
    full_path = safe_path(path)
    found = full_path.is_file() if kind == "file" else full_path.is_dir()
    if not found:
        raise FileNotFoundError(f"{kind} does not exist: {path}")


def create_directory(path: str) -> str:
    safe_path(path).mkdir(parents=True, exist_ok=True)
    check_exists(path, "directory")
    return f"Directory ready: {path}"


def create_file(path: str, content: str) -> str:
    full_path = safe_path(path)
    if full_path.exists():
        raise FileExistsError(f"{path} already exists, use write_file to change it")
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(content, encoding="utf-8")
    check_exists(path, "file")
    return f"Created {path} ({len(content)} characters)"


def read_file(path: str) -> str:
    check_exists(path, "file")
    return safe_path(path).read_text(encoding="utf-8")


def write_file(path: str, content: str) -> str:
    check_exists(path, "file")
    safe_path(path).write_text(content, encoding="utf-8")
    check_exists(path, "file")
    return f"Updated {path} ({len(content)} characters)"


FILE_FUNCTIONS = {
    "create_directory": create_directory,
    "create_file": create_file,
    "read_file": read_file,
    "write_file": write_file,
}


def make_tool(name: str, description: str, properties: dict) -> dict:
    """Build one tool description in the format Groq expects."""
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": list(properties),
            },
        },
    }


PATH = {"type": "string", "description": "Relative path, for example shop/index.html"}
CONTENT = {"type": "string", "description": "The complete content of the file."}

FILE_TOOLS = [
    make_tool(
        "create_directory",
        "Create a directory for a website.",
        {"path": {"type": "string", "description": "Relative path, for example shop"}},
    ),
    make_tool(
        "create_file",
        "Create a new file with content. Fails if the file already exists.",
        {"path": PATH, "content": CONTENT},
    ),
    make_tool("read_file", "Read the content of a file.", {"path": PATH}),
    make_tool(
        "write_file",
        "Replace the whole content of an existing file.",
        {"path": PATH, "content": CONTENT},
    ),
]