"""Workflow orchestrator using LangGraph"""

from typing import Literal
from langgraph.graph import StateGraph, END

from core.state import SharedState, create_initial_state
from agents.pm import PMAgent
from agents.architect import ArchitectAgent
from agents.coder import CoderAgent
from agents.tester import TesterAgent
from agents.reviewer import ReviewerAgent
from config import Config


class WorkflowOrchestrator:
    """Orchestrates the multi-agent workflow using LangGraph"""

    def __init__(self, config: Config = None):
        self.config = config or Config.from_env()
        self.pm = PMAgent(self.config)
        self.architect = ArchitectAgent(self.config)
        self.coder = CoderAgent(self.config)
        self.tester = TesterAgent(self.config)
        self.reviewer = ReviewerAgent(self.config)

        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state machine"""
        workflow = StateGraph(SharedState)

        workflow.add_node("pm", self._pm_node)
        workflow.add_node("architect", self._architect_node)
        workflow.add_node("coder", self._coder_node)
        workflow.add_node("tester", self._tester_node)
        workflow.add_node("reviewer", self._reviewer_node)

        workflow.set_entry_point("pm")

        workflow.add_edge("pm", "architect")
        workflow.add_edge("architect", "coder")
        workflow.add_edge("coder", "tester")

        workflow.add_conditional_edges(
            "tester",
            self._should_retry_or_finish,
            {
                "retry": "coder",
                "finish": "reviewer",
            }
        )

        workflow.add_edge("reviewer", END)

        return workflow.compile()

    def _pm_node(self, state: SharedState) -> SharedState:
        """PM node in the graph"""
        return self.pm.act(state)

    def _architect_node(self, state: SharedState) -> SharedState:
        """Architect node in the graph"""
        return self.architect.act(state)

    def _coder_node(self, state: SharedState) -> SharedState:
        """Coder node in the graph"""
        return self.coder.act(state)

    def _tester_node(self, state: SharedState) -> SharedState:
        """Tester node in the graph"""
        return self.tester.act(state)

    def _reviewer_node(self, state: SharedState) -> SharedState:
        """Reviewer node in the graph"""
        return self.reviewer.act(state)

    def _should_retry_or_finish(self, state: SharedState) -> Literal["retry", "finish"]:
        """Determine whether to retry coding or finish"""
        test_passed = state.get("test_results", {}).get("passed", False)
        iteration_count = state.get("iteration_count", 0)
        max_iterations = self.config.max_iterations

        if test_passed:
            return "finish"

        if iteration_count >= max_iterations:
            if self.config.verbose:
                print(f"[Workflow] Max iterations ({max_iterations}) reached, proceeding to review")
            return "finish"

        return "retry"

    def run(self, requirement: str) -> SharedState:
        """Run the workflow for a given requirement"""
        initial_state = create_initial_state(requirement)

        if self.config.verbose:
            print(f"[Workflow] Starting workflow for: {requirement[:50]}...")

        final_state = self.graph.invoke(initial_state)

        return final_state
