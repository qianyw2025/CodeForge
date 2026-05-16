"""Configuration for CodeForge"""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class Config:
    """Main configuration for CodeForge"""

    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    model_name: str = "gpt-4"
    max_iterations: int = 5
    docker_timeout: int = 30
    code_execution_enabled: bool = True
    verbose: bool = False
    output_dir: str = "./output"

    @classmethod
    def from_env(cls) -> "Config":
        """Load configuration from environment variables"""
        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
            model_name=os.getenv("MODEL_NAME", "gpt-4"),
            max_iterations=int(os.getenv("MAX_ITERATIONS", "5")),
            docker_timeout=int(os.getenv("DOCKER_TIMEOUT", "30")),
            code_execution_enabled=os.getenv("CODE_EXECUTION_ENABLED", "true").lower() == "true",
            verbose=os.getenv("VERBOSE", "false").lower() == "true",
            output_dir=os.getenv("OUTPUT_DIR", "./output"),
        )


DEFAULT_CONFIG = Config.from_env()
