"""Product Manager Agent"""

from typing import Optional
from core.state import SharedState, update_state
from core.base_agent import BaseAgent
from prompts.templates import PM_PROMPT
from config import Config


class PMAgent(BaseAgent):
    """Product Manager Agent - converts vague requirements into detailed PRD"""

    def __init__(self, config: Optional[Config] = None):
        super().__init__(
            name="ProductManager",
            role="Product Manager",
            description="将模糊需求转化为详细的产品需求文档",
            config=config,
        )

    def act(self, state: SharedState) -> SharedState:
        """Generate PRD from user requirement"""
        requirement = state.get("user_requirement", "")

        if not requirement:
            state["errors"] = state.get("errors", []) + ["PM: No requirement provided"]
            return state

        state["current_agent"] = self.name

        prompt = PM_PROMPT.format(requirement=requirement)

        if self.config.verbose:
            print(f"[{self.name}] Generating PRD for: {requirement[:50]}...")

        try:
            prd_content = self.think(prompt)
            state = update_state(
                state,
                prd=prd_content,
                workflow_status="pm_completed",
            )
            self.add_message(state, f"Generated PRD:\n{prd_content[:200]}...", self.name)

            if self.config.verbose:
                print(f"[{self.name}] PRD generated successfully")

        except Exception as e:
            state["errors"] = state.get("errors", []) + [f"PM Error: {str(e)}"]
            state["workflow_status"] = "pm_failed"

        return state
