"""Tester Agent"""

import json
from typing import Optional
from core.state import SharedState, update_state
from core.base_agent import BaseAgent
from prompts.templates import TESTER_PROMPT
from config import Config
from executors.docker_executor import DockerExecutor


class TesterAgent(BaseAgent):
    """Tester Agent - writes and executes tests"""

    def __init__(self, config: Optional[Config] = None):
        super().__init__(
            name="Tester",
            role="QA Engineer",
            description="编写并执行测试用例",
            config=config,
        )
        self.executor = DockerExecutor() if config and config.code_execution_enabled else None

    def act(self, state: SharedState) -> SharedState:
        """Run tests on generated code"""
        requirement = state.get("user_requirement", "")
        prd = state.get("prd", "")
        tech_stack = state.get("tech_stack", "")
        code_files = state.get("code_files", {})

        if not code_files:
            state["errors"] = state.get("errors", []) + ["Tester: No code files to test"]
            return state

        state["current_agent"] = self.name

        prompt = TESTER_PROMPT.format(
            requirement=requirement,
            prd=prd,
            tech_stack=tech_stack,
            code_files=self._format_code_files(code_files),
        )

        if self.config.verbose:
            print(f"[{self.name}] Running tests...")

        try:
            test_response = self.think(prompt)
            test_results = self._parse_test_results(test_response)

            state = update_state(
                state,
                test_results=test_results,
                workflow_status="tester_completed",
            )

            if self.config.verbose:
                passed = test_results.get("passed", False)
                print(f"[{self.name}] Tests {'passed' if passed else 'failed'}")

            if not test_results.get("passed", False):
                error_summary = test_results.get("errors", [])
                state["test_feedback"] = self._generate_feedback(test_results)
                state["workflow_status"] = "test_failed"

        except Exception as e:
            state["errors"] = state.get("errors", []) + [f"Tester Error: {str(e)}"]
            state["workflow_status"] = "tester_failed"

        return state

    def _format_code_files(self, code_files: dict) -> str:
        """Format code files for prompt"""
        formatted = []
        for filename, content in code_files.items():
            formatted.append(f"--- {filename} ---\n{content}\n")
        return "\n".join(formatted)

    def _parse_test_results(self, content: str) -> dict:
        """Parse test results from response"""
        results = {
            "passed": False,
            "total_tests": 0,
            "passed_tests": 0,
            "failed_tests": 0,
            "output": "",
            "errors": [],
            "raw_response": content,
        }

        try:
            if "```json" in content:
                json_start = content.find("```json") + 7
                json_end = content.find("```", json_start)
                if json_end > json_start:
                    json_str = content[json_start:json_end].strip()
                    parsed = json.loads(json_str)
                    results.update(parsed)
                    return results
        except (json.JSONDecodeError, ValueError):
            pass

        passed_indicators = ["passed", "success", "通过", "全部通过"]
        failed_indicators = ["failed", "failure", "错误", "失败"]

        content_lower = content.lower()

        if any(ind in content_lower for ind in passed_indicators) and not any(ind in content_lower for ind in failed_indicators):
            results["passed"] = True
            results["passed_tests"] = 1
            results["total_tests"] = 1

        error_patterns = [
            r"(?:Error|Exception|错误):\s*([^\n]+)",
            r"(?:failed|FAILED):\s*([^\n]+)",
            r"AssertionError:\s*([^\n]+)",
        ]
        for pattern in error_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            results["errors"].extend(matches)

        return results

    def _generate_feedback(self, test_results: dict) -> str:
        """Generate feedback message for coder"""
        feedback = "测试未通过，请根据以下错误信息修改代码：\n\n"

        errors = test_results.get("errors", [])
        if errors:
            feedback += "错误信息：\n"
            for i, error in enumerate(errors[:5], 1):
                feedback += f"{i}. {error}\n"

        output = test_results.get("output", "")
        if output:
            feedback += f"\n测试输出：\n{output[:500]}"

        return feedback
