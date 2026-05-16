"""Architect Agent"""

from typing import Optional
from core.state import SharedState, update_state
from core.base_agent import BaseAgent
from prompts.templates import ARCHITECT_PROMPT
from config import Config


class ArchitectAgent(BaseAgent):
    """Architect Agent - designs technical architecture based on PRD"""

    def __init__(self, config: Optional[Config] = None):
        super().__init__(
            name="Architect",
            role="Software Architect",
            description="根据PRD设计技术栈和架构",
            config=config,
        )

    def act(self, state: SharedState) -> SharedState:
        """Generate technical architecture from PRD"""
        prd = state.get("prd", "")
        requirement = state.get("user_requirement", "")

        if not prd:
            state["errors"] = state.get("errors", []) + ["Architect: No PRD available"]
            return state

        state["current_agent"] = self.name

        prompt = ARCHITECT_PROMPT.format(prd=prd, requirement=requirement)

        if self.config.verbose:
            print(f"[{self.name}] Designing architecture...")

        try:
            architecture_content = self.think(prompt)

            project_structure = self._parse_project_structure(architecture_content)
            tech_stack = self._extract_tech_stack(architecture_content)
            core_interfaces = self._extract_interfaces(architecture_content)

            state = update_state(
                state,
                tech_stack=tech_stack,
                project_structure=project_structure,
                core_interfaces=core_interfaces,
                workflow_status="architect_completed",
            )
            self.add_message(state, f"Architecture designed:\n{architecture_content[:200]}...", self.name)

            if self.config.verbose:
                print(f"[{self.name}] Architecture designed successfully")
                print(f"[{self.name}] Tech stack: {tech_stack[:50]}...")

        except Exception as e:
            state["errors"] = state.get("errors", []) + [f"Architect Error: {str(e)}"]
            state["workflow_status"] = "architect_failed"

        return state

    def _parse_project_structure(self, content: str) -> dict:
        """Parse project structure from architecture content"""
        structure = {}
        lines = content.split("\n")

        current_dir = []
        for line in lines:
            if "```" in line:
                continue
            if line.strip().startswith("/") or (line.strip() and not line.strip().startswith("#")):
                parts = line.strip().lstrip("|-+` ").split()
                if parts:
                    name = parts[-1].rstrip("/")
                    if name and "." in name or name.endswith("/"):
                        if current_dir:
                            parent = structure
                            for d in current_dir:
                                parent = parent.setdefault(d, {})
                            parent[name] = {}
                    elif line.strip().startswith("|-") or line.strip().startswith("`-"):
                        if current_dir:
                            parent = structure
                            for d in current_dir:
                                parent = parent.setdefault(d, {})
                            parent[name] = {}

        return structure

    def _extract_tech_stack(self, content: str) -> str:
        """Extract technology stack from content"""
        lines = content.split("\n")
        tech_lines = []
        in_tech_section = False

        for line in lines:
            if "技术栈" in line or "技术选择" in line or "Tech Stack" in line:
                in_tech_section = True
                continue
            if in_tech_section:
                if line.startswith("#") or (line.strip() and not any(c.isalpha() for c in line)):
                    if len(tech_lines) > 0:
                        break
                tech_lines.append(line.strip())

        return "\n".join(tech_lines[:20]) if tech_lines else "Python 3.x"

    def _extract_interfaces(self, content: str) -> list[str]:
        """Extract core interfaces from content"""
        interfaces = []
        lines = content.split("\n")

        for line in lines:
            if "def " in line or "class " in line or "interface " in line:
                interfaces.append(line.strip())

        return interfaces[:10]
