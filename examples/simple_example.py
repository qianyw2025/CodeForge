"""Example: Run CodeForge programmatically"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from codeforge.core.workflow import WorkflowOrchestrator
from codeforge.config import Config


def run_example():
    """Run a simple example with CodeForge"""

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("请设置 OPENAI_API_KEY 环境变量")
        print("在终端运行: export OPENAI_API_KEY='your-api-key'")
        return

    config = Config(
        openai_api_key=api_key,
        model_name="gpt-4",
        max_iterations=3,
        verbose=True,
    )

    requirement = "帮我写一个简单的计算器程序，支持加减乘除运算"

    print(f"开始执行: {requirement}")
    print("=" * 60)

    orchestrator = WorkflowOrchestrator(config)
    result = orchestrator.run(requirement)

    print("\n" + "=" * 60)
    print("执行完成!")
    print(f"生成文件数: {len(result.get('code_files', {}))}")
    print(f"迭代次数: {result.get('iteration_count', 0)}")
    print(f"最终状态: {result.get('workflow_status', 'unknown')}")

    if result.get("final_output"):
        final = result["final_output"]
        print(f"质量评级: {final.get('quality_rating', 'N/A')}")
        print(f"发布状态: {final.get('status', 'unknown')}")

    if result.get("code_files"):
        print("\n生成的文件:")
        for filename in result["code_files"].keys():
            print(f"  - {filename}")


if __name__ == "__main__":
    run_example()
