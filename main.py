"""CodeForge CLI - Main entry point"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import click
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.tree import Tree
from rich import print as rprint

from codeforge.core.workflow import WorkflowOrchestrator
from codeforge.core.state import SharedState
from codeforge.config import Config
from codeforge.utils.file_ops import save_project


console = Console()


@click.command()
@click.argument("requirement")
@click.option("--verbose", "-v", is_flag=True, help="详细输出模式")
@click.option("--output", "-o", default="./output", help="输出目录")
@click.option("--max-iterations", "-m", default=5, help="最大迭代次数")
@click.option("--model", default="gpt-4", help="使用的模型")
def main(requirement: str, verbose: bool, output: str, max_iterations: int, model: str):
    """CodeForge - 自动化软件开发团队

    输入您的需求，CodeForge将自动为您生成完整的产品设计、代码和测试。
    """
    console.print(Panel.fit(
        "[bold blue]CodeForge[/bold blue] - 自动化软件开发团队",
        subtitle="多Agent协作，将想法转化为代码"
    ))

    config = Config(
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        model_name=model,
        max_iterations=max_iterations,
        verbose=verbose,
        output_dir=output,
    )

    if not config.openai_api_key and not config.anthropic_api_key:
        console.print("[yellow]警告: 未设置API密钥，请设置 OPENAI_API_KEY 或 ANTHROPIC_API_KEY[/yellow]")
        console.print("[yellow]在Mac上运行: export OPENAI_API_KEY='your-key'[/yellow]")
        return

    console.print(f"\n[cyan]需求:[/cyan] {requirement}")
    console.print(f"[cyan]最大迭代次数:[/cyan] {max_iterations}")
    console.print(f"[cyan]输出目录:[/cyan] {output}\n")

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("[bold green]正在启动工作流...", total=None)

            orchestrator = WorkflowOrchestrator(config)

            progress.update(task, description="[bold green]PM正在分析需求...")
            console.print("\n[bold magenta]阶段 1/5:[/bold magenta] 产品经理 (PM)")

            result = orchestrator.run(requirement)

            progress.update(task, description="[bold green]工作流执行完成!")

        display_results(result, verbose)

        project_path = save_project(output, result, sanitize_project_name(requirement))
        console.print(f"\n[bold green]✓[/bold green] 项目已保存到: {project_path}")

    except KeyboardInterrupt:
        console.print("\n[yellow]用户中断执行[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[bold red]错误:[/bold red] {str(e)}")
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def sanitize_project_name(requirement: str) -> str:
    """Create safe directory name from requirement"""
    name = requirement[:30]
    name = "".join(c if c.isalnum() or c in " -_" else "_" for c in name)
    name = name.strip().replace(" ", "_").lower()
    return name or "project"


def display_results(result: SharedState, verbose: bool = False):
    """Display workflow results"""
    console = Console()

    console.print("\n" + "=" * 60)
    console.print("[bold]执行结果概览[/bold]")
    console.print("=" * 60)

    status = result.get("workflow_status", "unknown")
    status_color = "green" if "completed" in status else "yellow"
    console.print(f"[{status_color}]状态:[/] {status}")

    iteration_count = result.get("iteration_count", 0)
    console.print(f"迭代次数: {iteration_count}")

    errors = result.get("errors", [])
    if errors:
        console.print(f"\n[bold red]错误 ({len(errors)}):[/]")
        for error in errors[:5]:
            console.print(f"  - {error}")

    final_output = result.get("final_output", {})
    if final_output:
        console.print(f"\n[bold]最终输出:[/]")
        quality = final_output.get("quality_rating", "N/A")
        final_status = final_output.get("status", "unknown")
        console.print(f"  质量评级: {quality}")
        console.print(f"  状态: {final_status}")

    code_files = result.get("code_files", {})
    if code_files:
        console.print(f"\n[bold]生成的代码文件 ({len(code_files)}):[/]")
        tree = Tree("文件结构")
        for filename in code_files.keys():
            tree.add(f"[cyan]{filename}[/]")
        console.print(tree)

    test_results = result.get("test_results", {})
    if test_results:
        passed = test_results.get("passed", False)
        passed_str = "[green]✓ 通过[/]" if passed else "[red]✗ 未通过[/]"
        console.print(f"\n[bold]测试结果:[/] {passed_str}")

    if verbose and result.get("prd"):
        console.print("\n" + "-" * 60)
        console.print("[bold]PRD文档 (前1000字符):[/]")
        console.print("-" * 60)
        console.print(result["prd"][:1000] + "..." if len(result["prd"]) > 1000 else result["prd"])

    if verbose and final_output.get("review_report"):
        console.print("\n" + "-" * 60)
        console.print("[bold]审查报告 (前1000字符):[/]")
        console.print("-" * 60)
        report = final_output["review_report"]
        console.print(report[:1000] + "..." if len(report) > 1000 else report)


if __name__ == "__main__":
    main()
