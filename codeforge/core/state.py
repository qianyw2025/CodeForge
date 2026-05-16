"""Shared state definition for the workflow"""

from typing import TypedDict, Optional
from datetime import datetime


class SharedState(TypedDict, total=False):
    """Shared state passed between agents in the workflow"""

    user_requirement: str
    prd: str
    tech_stack: str
    project_structure: dict
    core_interfaces: list[str]
    code_files: dict[str, str]
    test_results: dict
    iteration_count: int
    messages: list[dict]
    final_output: dict
    errors: list[str]
    test_feedback: str
    current_agent: str
    workflow_status: str
    created_at: str
    updated_at: str


def create_initial_state(requirement: str) -> SharedState:
    """Create initial state for a new workflow"""
    now = datetime.now().isoformat()
    return SharedState(
        user_requirement=requirement,
        prd="",
        tech_stack="",
        project_structure={},
        core_interfaces=[],
        code_files={},
        test_results={},
        iteration_count=0,
        messages=[],
        final_output={},
        errors=[],
        test_feedback="",
        current_agent="",
        workflow_status="started",
        created_at=now,
        updated_at=now,
    )


def update_state(state: SharedState, **kwargs) -> SharedState:
    """Update state with new values"""
    state.update(kwargs)
    state["updated_at"] = datetime.now().isoformat()
    return state
