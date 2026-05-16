"""Reviewer Agent"""

from typing import Optional
from core.state import SharedState, update_state
from core.base_agent import BaseAgent
from prompts.templates import REVIEWER_PROMPT
from config import Config


class ReviewerAgent(BaseAgent):
    """Reviewer Agent - final code review and quality gate"""

    def __init__(self, config: Optional[Config] = None):
        super().__init__(
            name="Reviewer",
            role="Code Reviewer",
            description="代码审查和最终质量把关",
            config=config,
        )

    def act(self, state: SharedState) -> SharedState:
        """Perform final code review"""
        requirement = state.get("user_requirement", "")
        prd = state.get("prd", "")
        architecture = self._build_architecture_summary(state)
        tech_stack = state.get("tech_stack", "")
        code_files = state.get("code_files", {})
        test_results = state.get("test_results", {})

        state["current_agent"] = self.name

        prompt = REVIEWER_PROMPT.format(
            requirement=requirement,
            prd=prd,
            architecture=architecture,
            tech_stack=tech_stack,
            code_files=self._format_code_files(code_files),
            test_results=self._format_test_results(test_results),
        )

        if self.config.verbose:
            print(f"[{self.name}] Performing final code review...")

        try:
            review_report = self.think(prompt)

            quality_rating = self._extract_rating(review_report)
            can_release = quality_rating in ["A", "B"] and test_results.get("passed", False)

            final_output = {
                "requirement": requirement,
                "prd": prd,
                "tech_stack": tech_stack,
                "project_structure": state.get("project_structure", {}),
                "code_files": code_files,
                "test_results": test_results,
                "review_report": review_report,
                "quality_rating": quality_rating,
                "status": "success" if can_release else "needs_revision",
            }

            state = update_state(
                state,
                final_output=final_output,
                workflow_status="review_completed" if can_release else "review_needs_work",
            )
            self.add_message(state, f"Review completed: Rating={quality_rating}", self.name)

            if self.config.verbose:
                print(f"[{self.name}] Review completed with rating: {quality_rating}")
                print(f"[{self.name}] Release ready: {can_release}")

        except Exception as e:
            state["errors"] = state.get("errors", []) + [f"Reviewer Error: {str(e)}"]
            state["workflow_status"] = "review_failed"

        return state

    def _build_architecture_summary(self, state: SharedState) -> str:
        """Build architecture summary"""
        return f"""
技术栈: {state.get('tech_stack', 'N/A')}
核心接口: {len(state.get('core_interfaces', []))} 个
项目结构: {str(state.get('project_structure', {}))[:200]}
"""

    def _format_code_files(self, code_files: dict) -> str:
        """Format code files for prompt"""
        if not code_files:
            return "无代码文件"
        formatted = []
        for filename, content in code_files.items():
            formatted.append(f"--- {filename} ({len(content)} chars) ---")
            formatted.append(content[:1000] + "..." if len(content) > 1000 else content)
            formatted.append("")
        return "\n".join(formatted)

    def _format_test_results(self, test_results: dict) -> str:
        """Format test results for prompt"""
        if not test_results:
            return "无测试结果"
        return f"""
通过状态: {'通过' if test_results.get('passed') else '未通过'}
总测试数: {test_results.get('total_tests', 0)}
通过数: {test_results.get('passed_tests', 0)}
失败数: {test_results.get('failed_tests', 0)}
错误信息: {', '.join(test_results.get('errors', [])[:3])}
"""

    def _extract_rating(self, content: str) -> str:
        """Extract quality rating from review"""
        content_upper = content.upper()

        ratings = ["A", "B", "C", "D"]
        for rating in ratings:
            if f"评级: {rating}" in content_upper or f"评分: {rating}" in content_upper or f"Rating: {rating}" in content_upper:
                return rating
            if f"{rating}级" in content_upper or f"{rating}等" in content_upper:
                return rating

        if "优秀" in content or "卓越" in content or "outstanding" in content_lower:
            return "A"
        elif "良好" in content or "good" in content_lower:
            return "B"
        elif "一般" in content or "average" in content_lower:
            return "C"
        else:
            return "B"

        return "B"
