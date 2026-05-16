"""Coder Agent"""

import re
from typing import Optional
from core.state import SharedState, update_state
from core.base_agent import BaseAgent
from prompts.templates import CODER_PROMPT, CODE_BLOCK_EXTRACTION_PROMPT
from config import Config


class CoderAgent(BaseAgent):
    """Coder Agent - generates code based on architecture design"""

    def __init__(self, config: Optional[Config] = None):
        super().__init__(
            name="Coder",
            role="Software Developer",
            description="根据架构设计编写高质量代码",
            config=config,
        )

    def act(self, state: SharedState) -> SharedState:
        """Generate code files from architecture"""
        architecture = self._build_architecture_text(state)
        tech_stack = state.get("tech_stack", "Python 3.x")
        project_structure = state.get("project_structure", {})
        requirement = state.get("user_requirement", "")
        test_feedback = state.get("test_feedback", "")

        state["current_agent"] = self.name
        state["iteration_count"] = state.get("iteration_count", 0) + 1

        prompt = CODER_PROMPT.format(
            architecture=architecture,
            tech_stack=tech_stack,
            project_structure=str(project_structure),
            requirement=requirement,
        )

        if test_feedback:
            prompt += f"\n\n## 测试反馈（请根据反馈修改代码）\n{test_feedback}"

        if self.config.verbose:
            print(f"[{self.name}] Generating code (iteration {state['iteration_count']})...")

        try:
            code_content = self.think(prompt)
            code_files = self._extract_code_files(code_content)

            state = update_state(
                state,
                code_files=code_files,
                test_feedback="",
                workflow_status="coder_completed",
            )
            self.add_message(state, f"Generated {len(code_files)} code files", self.name)

            if self.config.verbose:
                print(f"[{self.name}] Generated {len(code_files)} code files: {list(code_files.keys())}")

        except Exception as e:
            state["errors"] = state.get("errors", []) + [f"Coder Error: {str(e)}"]
            state["workflow_status"] = "coder_failed"

        return state

    def _build_architecture_text(self, state: SharedState) -> str:
        """Build architecture text from state"""
        prd = state.get("prd", "")
        tech_stack = state.get("tech_stack", "")
        project_structure = state.get("project_structure", {})
        core_interfaces = state.get("core_interfaces", [])

        architecture = f"""
## PRD文档
{prd}

## 技术栈
{tech_stack}

## 项目结构
{self._format_structure(project_structure)}

## 核心接口
{chr(10).join(core_interfaces) if core_interfaces else "未定义"}
"""
        return architecture

    def _format_structure(self, structure: dict, prefix: str = "") -> str:
        """Format project structure as tree string"""
        lines = []
        for key, value in structure.items():
            lines.append(f"{prefix}{key}")
            if isinstance(value, dict) and value:
                lines.append(self._format_structure(value, prefix + "  "))
        return "\n".join(lines)

    def _extract_code_files(self, content: str) -> dict[str, str]:
        """Extract code files from LLM response"""
        code_files = {}

        pattern = r"```(\w+)?\s*\n(?:filename:\s*(.+)\n)?([\s\S]*?)```"
        matches = re.findall(pattern, content)

        for match in matches:
            lang = match[0] or "py"
            filename = match[1].strip() if match[1] else None
            code = match[2].strip()

            if not filename:
                continue

            code_files[filename] = code

        if not code_files and "```" in content:
            code_blocks = content.split("```")
            for i in range(1, len(code_blocks), 2 if code_blocks[0].strip() == "" else 1):
                if i < len(code_blocks):
                    code = code_blocks[i].strip()
                    if "\n" in code:
                        lines = code.split("\n")
                        for line in lines[1:]:
                            if line.strip().startswith("filename:"):
                                filename = line.replace("filename:", "").strip()
                                code_files[filename] = "\n".join(lines[2:] if len(lines) > 2 else lines[1:])
                                break

        if not code_files:
            python_blocks = re.findall(r"```python\s*\n([\s\S]*?)```", content)
            for i, block in enumerate(python_blocks):
                filename = f"main_{i+1}.py" if i > 0 else "main.py"
                code_files[filename] = block.strip()

        return code_files
