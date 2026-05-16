"""File operations utilities"""

import os
import json
import shutil
from pathlib import Path
from typing import Optional


def extract_code_blocks(text: str) -> dict[str, str]:
    """Extract code blocks from markdown text"""
    import re

    code_files = {}

    patterns = [
        r"```(\w+)?\s*\n(?:filename:\s*(.+?)\n)?([\s\S]*?)```",
        r"` ``(\w+)?\s*\n(?:filename:\s*(.+?)\n)?([\s\S]*?)```",
    ]

    for pattern in patterns:
        matches = re.findall(pattern, text)
        for match in matches:
            lang = match[0] or "py"
            filename = match[1].strip() if match[1] else None
            code = match[2].strip()

            if not filename:
                continue

            if filename not in code_files:
                code_files[filename] = code

    return code_files


def save_project(output_dir: str, state: dict, project_name: str = "project") -> str:
    """Save project files to output directory"""
    project_path = Path(output_dir) / project_name
    project_path.mkdir(parents=True, exist_ok=True)

    code_files = state.get("code_files", {})
    for filename, content in code_files.items():
        filepath = project_path / filename
        filepath.parent.mkdir(parents=True, exist_ok=True)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

    if state.get("prd"):
        with open(project_path / "PRD.md", "w", encoding="utf-8") as f:
            f.write(state["prd"])

    if state.get("final_output", {}).get("review_report"):
        with open(project_path / "REVIEW.md", "w", encoding="utf-8") as f:
            f.write(state["final_output"]["review_report"])

    metadata = {
        "requirement": state.get("user_requirement", ""),
        "tech_stack": state.get("tech_stack", ""),
        "test_results": state.get("test_results", {}),
        "status": state.get("final_output", {}).get("status", "unknown"),
    }
    with open(project_path / "metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    return str(project_path)


def load_project(project_path: str) -> dict:
    """Load project from directory"""
    state = {}

    metadata_file = Path(project_path) / "metadata.json"
    if metadata_file.exists():
        with open(metadata_file, "r", encoding="utf-8") as f:
            metadata = json.load(f)
            state["user_requirement"] = metadata.get("requirement", "")
            state["tech_stack"] = metadata.get("tech_stack", "")
            state["test_results"] = metadata.get("test_results", {})

    prd_file = Path(project_path) / "PRD.md"
    if prd_file.exists():
        with open(prd_file, "r", encoding="utf-8") as f:
            state["prd"] = f.read()

    code_files = {}
    project_dir = Path(project_path)
    for filepath in project_dir.rglob("*.py"):
        if filepath.name not in ["metadata.json"]:
            rel_path = filepath.relative_to(project_dir)
            with open(filepath, "r", encoding="utf-8") as f:
                code_files[str(rel_path)] = f.read()
    state["code_files"] = code_files

    return state


def ensure_directory(path: str) -> Path:
    """Ensure directory exists"""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p
