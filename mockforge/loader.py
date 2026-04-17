"""
MockForge Definition Loader.

Supports:
  - Simple YAML/JSON format (MockForge native)
  - OpenAPI 3.x spec (auto-detected or explicit)
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from .definition import MockDefinition


def _load_yaml(path: str) -> Dict[str, Any]:
    """Load YAML file using stdlib only (no PyYAML required)."""
    # Try PyYAML first (optional dependency)
    try:
        import yaml  # type: ignore
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except ImportError:
        pass

    # Fallback: minimal YAML parser for simple cases
    return _parse_minimal_yaml(path)


def _parse_minimal_yaml(path: str) -> Dict[str, Any]:
    """
    Minimal YAML parser for simple key-value and list structures.
    Handles the subset of YAML used in MockForge definitions.
    """
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # If it looks like JSON embedded in YAML, try JSON parse
    stripped = content.strip()
    if stripped.startswith("{") or stripped.startswith("["):
        return json.loads(stripped)

    lines = content.splitlines()
    return _parse_yaml_lines(lines)


def _parse_yaml_lines(lines: List[str]) -> Dict[str, Any]:
    """Parse simple YAML lines into a dict."""
    result: Dict[str, Any] = {}
    stack: List[Any] = [result]
    indent_stack: List[int] = [-1]
    key_stack: List[str] = []

    i = 0
    while i < len(lines):
        line = lines[i]
        # Skip comments and empty lines
        stripped = line.lstrip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue

        indent = len(line) - len(stripped)

        # Pop stack to current indent level
        while len(indent_stack) > 1 and indent <= indent_stack[-1]:
            indent_stack.pop()
            stack.pop()
            if key_stack:
                key_stack.pop()

        current = stack[-1]

        if stripped.startswith("- "):
            # List item
            value_str = stripped[2:].strip()
            if isinstance(current, list):
                if ":" in value_str and not value_str.startswith('"'):
                    # Inline dict in list
                    k, v = value_str.split(":", 1)
                    item = {k.strip(): _parse_scalar(v.strip())}
                    current.append(item)
                else:
                    current.append(_parse_scalar(value_str))
        elif ":" in stripped:
            colon_idx = stripped.index(":")
            key = stripped[:colon_idx].strip()
            value_str = stripped[colon_idx + 1:].strip()

            if isinstance(current, dict):
                if not value_str or value_str.startswith("#"):
                    # Check next line for nested content
                    if i + 1 < len(lines):
                        next_stripped = lines[i + 1].lstrip()
                        if next_stripped.startswith("- "):
                            new_list: List[Any] = []
                            current[key] = new_list
                            stack.append(new_list)
                            indent_stack.append(indent)
                            key_stack.append(key)
                        else:
                            new_dict: Dict[str, Any] = {}
                            current[key] = new_dict
                            stack.append(new_dict)
                            indent_stack.append(indent)
                            key_stack.append(key)
                    else:
                        current[key] = None
                else:
                    current[key] = _parse_scalar(value_str)
            elif isinstance(current, list):
                # Dict item in list
                if not current or not isinstance(current[-1], dict):
                    current.append({})
                current[-1][key] = _parse_scalar(value_str) if value_str else None

        i += 1

    return result


def _parse_scalar(value: str) -> Any:
    """Parse a YAML scalar value."""
    if not value or value == "null" or value == "~":
        return None
    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False
    # Remove inline comments
    if " #" in value:
        value = value[:value.index(" #")].strip()
    # Quoted string
    if (value.startswith('"') and value.endswith('"')) or \
       (value.startswith("'") and value.endswith("'")):
        return value[1:-1]
    # Number
    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        pass
    return value


def _detect_format(data: Dict[str, Any]) -> str:
    """Auto-detect definition format."""
    if "openapi" in data or "swagger" in data:
        return "openapi"
    if "routes" in data or "endpoints" in data:
        return "simple"
    return "simple"


def load_definition(path: str, fmt: str = "auto") -> "MockDefinition":
    """
    Load a MockForge definition from a file.

    Args:
        path: Path to the definition file (YAML or JSON)
        fmt: Format hint: 'auto', 'simple', or 'openapi'

    Returns:
        MockDefinition instance
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Definition file not found: {path}")

    ext = Path(path).suffix.lower()

    if ext in (".yaml", ".yml"):
        data = _load_yaml(path)
    elif ext == ".json":
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        # Try YAML first, then JSON
        try:
            data = _load_yaml(path)
        except Exception:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)

    if fmt == "auto":
        fmt = _detect_format(data)

    if fmt == "openapi":
        return MockDefinition.from_openapi(data)
    else:
        return MockDefinition.from_simple(data)
