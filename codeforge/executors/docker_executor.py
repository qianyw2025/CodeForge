"""Docker-based code executor"""

import os
import shutil
import tempfile
import subprocess
from typing import Optional
import docker
from docker.models.containers import Container


class DockerExecutor:
    """Executes code in isolated Docker containers"""

    LANGUAGE_IMAGES = {
        "python": "python:3.10-slim",
        "py": "python:3.10-slim",
        "javascript": "node:18-slim",
        "js": "node:18-slim",
        "typescript": "node:18-slim",
        "ts": "node:18-slim",
        "java": "openjdk:17-slim",
        "go": "golang:1.20-slim",
        "rust": "rust:1.70-slim",
    }

    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        self.client = None
        self._init_client()

    def _init_client(self):
        """Initialize Docker client"""
        try:
            self.client = docker.from_env()
            self.client.ping()
        except docker.errors.DockerException:
            self.client = None

    def is_available(self) -> bool:
        """Check if Docker is available"""
        return self.client is not None

    def execute_code(self, code: str, language: str = "python", filename: str = "main") -> dict:
        """Execute code in a Docker container"""
        if not self.is_available():
            return self._local_execute(code, language, filename)

        temp_dir = tempfile.mkdtemp(prefix="codeforge_")

        try:
            ext = self._get_extension(language)
            filepath = os.path.join(temp_dir, f"{filename}.{ext}")
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(code)

            image = self.LANGUAGE_IMAGES.get(language.lower(), "python:3.10-slim")

            volumes = {temp_dir: {"bind": "/code", "mode": "ro"}}

            command = self._get_run_command(language, filename)

            container = self.client.containers.run(
                image,
                command=command,
                volumes=volumes,
                working_dir="/code",
                detach=True,
                mem_limit="256m",
                cpu_period=50000,
                cpu_quota=25000,
            )

            try:
                result = container.wait(timeout=self.timeout)
                stdout = container.logs(stdout=True, stderr=False).decode("utf-8")
                stderr = container.logs(stdout=False, stderr=True).decode("utf-8")

                return {
                    "success": result["StatusCode"] == 0,
                    "exit_code": result["StatusCode"],
                    "stdout": stdout,
                    "stderr": stderr,
                    "output": stdout + ("\n" + stderr if stderr else ""),
                }
            finally:
                container.remove(force=True)

        except Exception as e:
            return {
                "success": False,
                "exit_code": -1,
                "stdout": "",
                "stderr": str(e),
                "output": str(e),
            }
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def _get_extension(self, language: str) -> str:
        """Get file extension for language"""
        extensions = {
            "python": "py",
            "py": "py",
            "javascript": "js",
            "js": "js",
            "typescript": "ts",
            "ts": "ts",
            "java": "java",
            "go": "go",
            "rust": "rs",
        }
        return extensions.get(language.lower(), "txt")

    def _get_run_command(self, language: str, filename: str) -> str:
        """Get the command to run for the language"""
        commands = {
            "python": f"python {filename}.py",
            "py": f"python {filename}.py",
            "javascript": f"node {filename}.js",
            "js": f"node {filename}.js",
            "typescript": f"npx ts-node {filename}.ts",
            "ts": f"npx ts-node {filename}.ts",
            "java": f"javac {filename}.java && java {filename}",
            "go": f"go run {filename}.go",
            "rust": f"rustc {filename}.rs && ./{filename}",
        }
        return commands.get(language.lower(), f"cat {filename}")

    def _local_execute(self, code: str, language: str, filename: str) -> dict:
        """Fallback to local execution if Docker is not available"""
        try:
            temp_dir = tempfile.mkdtemp(prefix="codeforge_")
            ext = self._get_extension(language)
            filepath = os.path.join(temp_dir, f"{filename}.{ext}")

            with open(filepath, "w", encoding="utf-8") as f:
                f.write(code)

            if language.lower() in ["python", "py"]:
                result = subprocess.run(
                    ["python", filepath],
                    capture_output=True,
                    text=True,
                    timeout=self.timeout,
                    cwd=temp_dir,
                )
            elif language.lower() in ["javascript", "js"]:
                result = subprocess.run(
                    ["node", filepath],
                    capture_output=True,
                    text=True,
                    timeout=self.timeout,
                    cwd=temp_dir,
                )
            else:
                return {
                    "success": False,
                    "exit_code": -1,
                    "stdout": "",
                    "stderr": f"Unsupported language: {language}",
                    "output": f"Unsupported language: {language}",
                }

            return {
                "success": result.returncode == 0,
                "exit_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "output": result.stdout + ("\n" + result.stderr if result.stderr else ""),
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "exit_code": -1,
                "stdout": "",
                "stderr": "Execution timeout",
                "output": "Execution timeout",
            }
        except Exception as e:
            return {
                "success": False,
                "exit_code": -1,
                "stdout": "",
                "stderr": str(e),
                "output": str(e),
            }
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def execute_test(self, test_code: str, code_files: dict[str, str], language: str = "python") -> dict:
        """Execute test code with access to the code files"""
        combined_code = test_code

        for filename, code in code_files.items():
            combined_code = f"# File: {filename}\n{code}\n\n{combined_code}"

        return self.execute_code(combined_code, language, "test")
