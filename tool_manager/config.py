"""Loads the tool definitions from tools.json."""
import json
from pathlib import Path

CONFIG_FILE = Path(__file__).resolve().parent.parent / "tools.json"


def load_tools(path=CONFIG_FILE):
    """Return a dict {tool_name: tool_info} read from the JSON config."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)["tools"]
