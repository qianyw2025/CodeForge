"""Code validators"""

import re
from typing import List, Tuple


DANGEROUS_PATTERNS = [
    r"rm\s+-rf\s+/",
    r"del\s+/[A-Z]:",
    r"format\s+c:",
    r"__import__\s*\(\s*['\"]os['\"]",
    r"eval\s*\(",
    r"exec\s*\(",
    r"os\.system\s*\(",
    r"subprocess\.\w+\s*\(\s*\[.*['\"]rm['\"]",
    r"shell\s*=\s*True.*rm",
    r"chmod\s+777",
    r"wget.*\|.*sh",
    r"curl.*\|.*sh",
    r":w!\s*vim",
    r"cat\s+/etc/passwd",
    r"SELECT\s+\*\s+FROM\s+users",
    r"DROP\s+TABLE",
    r"INSERT\s+INTO\s+.*VALUES\s*\(\s*admin",
]


def validate_code_safety(code: str) -> Tuple[bool, List[str]]:
    """Validate code for potentially dangerous operations"""
    warnings = []

    for pattern in DANGEROUS_PATTERNS:
        matches = re.findall(pattern, code, re.IGNORECASE)
        if matches:
            warnings.append(f"Dangerous pattern detected: {pattern}")

    if len(code) > 100000:
        warnings.append("Code file is very large (>100KB)")

    return len(warnings) == 0, warnings


def validate_python_syntax(code: str) -> Tuple[bool, str]:
    """Validate Python syntax"""
    try:
        import ast
        ast.parse(code)
        return True, ""
    except SyntaxError as e:
        return False, f"Syntax error at line {e.lineno}: {e.msg}"


def validate_javascript_syntax(code: str) -> Tuple[bool, str]:
    """Basic JavaScript syntax validation"""
    required_brackets = {"(": ")", "[": "]", "{": "}"}
    stack = []

    for i, char in enumerate(code):
        if char in required_brackets:
            stack.append((char, i))
        elif char in required_brackets.values():
            if not stack:
                return False, f"Unmatched closing bracket at position {i}"
            opening, _ = stack.pop()
            if required_brackets.get(opening) != char:
                return False, f"Mismatched brackets at position {i}"

    if stack:
        opening, pos = stack[0]
        return False, f"Unclosed bracket at position {pos}"

    return True, ""


def detect_language(filename: str, content: str = "") -> str:
    """Detect programming language from filename or content"""
    ext_map = {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".java": "java",
        ".go": "go",
        ".rs": "rust",
        ".cpp": "cpp",
        ".c": "c",
        ".rb": "ruby",
        ".php": "php",
    }

    ext = Path(filename).suffix.lower()
    if ext in ext_map:
        return ext_map[ext]

    if "#!/bin/python" in content[:50] or "#!/usr/bin/python" in content[:50]:
        return "python"
    if "#!/bin/node" in content[:50] or "#!/usr/bin/node" in content[:50]:
        return "javascript"
    if "package main" in content[:100]:
        return "go"
    if "public class" in content[:200]:
        return "java"

    return "unknown"


from pathlib import Path
