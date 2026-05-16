"""Base agent class for all agents"""

from abc import ABC, abstractmethod
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic

from core.state import SharedState
from config import Config, DEFAULT_CONFIG


class BaseAgent(ABC):
    """Abstract base class for all agents"""

    def __init__(
        self,
        name: str,
        role: str,
        description: str,
        config: Optional[Config] = None,
    ):
        self.name = name
        self.role = role
        self.description = description
        self.config = config or DEFAULT_CONFIG
        self.llm = self._create_llm()

    def _create_llm(self):
        """Create LLM instance based on configuration"""
        if self.config.openai_api_key:
            return ChatOpenAI(
                model=self.config.model_name,
                api_key=self.config.openai_api_key,
                temperature=0.7,
            )
        elif self.config.anthropic_api_key:
            return ChatAnthropic(
                model="claude-3-sonnet-20240229",
                api_key=self.config.anthropic_api_key,
                temperature=0.7,
            )
        else:
            raise ValueError("No API key configured. Set OPENAI_API_KEY or ANTHROPIC_API_KEY")

    def think(self, prompt: str) -> str:
        """Call LLM to generate response"""
        response = self.llm.invoke(prompt)
        return response.content if hasattr(response, "content") else str(response)

    @abstractmethod
    def act(self, state: SharedState) -> SharedState:
        """Execute the agent's main action and return updated state"""
        pass

    def add_message(self, state: SharedState, content: str, agent: str = None) -> None:
        """Add a message to the conversation history"""
        if "messages" not in state:
            state["messages"] = []
        state["messages"].append({
            "agent": agent or self.name,
            "role": agent or self.name,
            "content": content,
        })
