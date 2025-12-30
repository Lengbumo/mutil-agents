"""
多智能体协同系统 - 主入口
"""
import asyncio
import os
import sys
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.table import Table
from rich.tree import Tree
from rich.syntax import Syntax

from core.agent_orchestrator import AgentOrchestrator
from core.code_generator import CodeGenerator

# 加载环境变量
load_dotenv()

console = Console()


def check_environment():
    """检查环境配置"""
    missing = []

    if not os.getenv("OPENAI_API_KEY"):
        missing.append("OPENAI_API_KEY")

    if missing:
        console.print("[red]错误: 缺少以下环境变量:[/red]")
        for var in missing:
            console.print(f"  - {var}")
        console.print("\n[yellow]请在 .env 文件中配置这些变量[/yellow]")
        console.print("可以参考 .env.example 文件")
        return False

    return True


def save_report(result: dict, output_dir: str = "outputs"):
    """保存报告到文件"""
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    execution_id = result.get("execution_id", timestamp)

    # 保存完整报告
    report_file = output_path / f"report_{execution_id}.md"
    with open(report_file, "w", encoding="utf-8") as f:
        f.write(f"# 项目报告 - {result.get('project_plan', {}).project_name if result.get('project_plan') else 'Unknown'}\n\n")
        f.write(f"**执行ID**: {execution_id}\n")
        f.write(f"**执行时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**总耗时**: {result.get('execution_time', 0):.2f} 秒\n\n")
        f.write("---\n\n")
        f.write(result.get('final_report', '执行失败'))

    console.print(f"\n[green]报告已保存到: {report_file}[/green]")

    return report_file


def generate_code(result: dict, project_dir: str):
    """生成项目代码"""
    if not result.get("success"):
        console.print("[yellow]执行失败，跳过代码生成[/yellow]")
        return

    console.print(f"\n[cyan]开始生成代码到目录: {project_dir}[/cyan]")

    try:
        generator = CodeGenerator(project_dir)
        generated_files = generator.generate_project(result)

        if generated_files:
            console.print(f"[green]成功生成 {len(generated_files)} 个文件[/green]\n")

            # 显示文件树
            tree = Tree(f"[bold cyan]{Path(project_dir).name}[/bold cyan]")
            _build_file_tree(tree, Path(project_dir))
            console.print(tree)

            return generated_files
        else:
            console.print("[yellow]未生成任何文件[/yellow]")

    except Exception as e:
        console.print(f"[red]代码生成出错: {str(e)}[/red]")


def _build_file_tree(tree: Tree, directory: Path):
    """递归构建文件树"""
    try:
        paths = sorted(directory.iterdir(), key=lambda p: (not p.is_dir(), p.name))
        for path in paths:
            if path.is_dir():
                branch = tree.add(f"[bold blue]{path.name}/[/bold blue]")
                _build_file_tree(branch, path)
            else:
                tree.add(f"[green]{path.name}[/green]")
    except PermissionError:
        pass


def print_result_summary(result: dict):
    """打印执行结果摘要"""
    if not result.get("success"):
        console.print(Panel(f"[red]执行失败: {result.get('error', 'Unknown error')}[/red]", title="执行结果"))
        return

    project_plan = result.get("project_plan")
    task_results = result.get("task_results", [])

    # 创建统计表格
    table = Table(title="执行统计", show_header=True, header_style="bold magenta")
    table.add_column("指标", style="cyan")
    table.add_column("值", style="green")

    table.add_row("项目名称", project_plan.project_name)
    table.add_row("总任务数", str(len(project_plan.tasks)))
    table.add_row("成功任务", str(sum(1 for r in task_results if r.success)))
    table.add_row("失败任务", str(sum(1 for r in task_results if not r.success)))
    table.add_row("执行时间", f"{result.get('execution_time', 0):.2f} 秒")

    console.print("\n")
    console.print(table)


async def interactive_mode(report_dir: str = "outputs", project_dir: str = None):
    """交互式模式"""
    console.print(Panel.fit(
        "[bold cyan]多智能体协同系统[/bold cyan]\n\n"
        "输入你的需求，系统将自动:\n"
        "  1. 分析需求并分解任务\n"
        "  2. 调用各个专家智能体\n"
        "  3. 汇总生成完整方案\n"
        "  4. 生成项目代码 (如配置)\n\n"
        "[dim]命令:[/dim]\n"
        "  [yellow]quit/exit/q[/yellow] - 退出\n"
        "  [yellow]set project <路径>[/yellow] - 设置代码生成目录\n"
        "  [yellow]set report <路径>[/yellow] - 设置报告输出目录\n"
        "  [yellow]help[/yellow] - 显示帮助",
        title="欢迎使用",
        border_style="cyan"
    ))

    orchestrator = AgentOrchestrator()

    while True:
        console.print("\n[bold yellow]请输入你的需求:[/bold yellow]")
        user_input = input("> ").strip()

        # 处理命令
        if user_input.lower() in ['quit', 'exit', 'q']:
            console.print("[green]再见![/green]")
            break

        if user_input.lower() == 'help':
            _show_help()
            continue

        if user_input.lower().startswith('set project '):
            nonlocal project_dir
            project_dir = user_input[12:].strip()
            console.print(f"[green]代码生成目录已设置为: {project_dir}[/green]")
            continue

        if user_input.lower().startswith('set report '):
            report_dir = user_input[11:].strip()
            console.print(f"[green]报告输出目录已设置为: {report_dir}[/green]")
            continue

        if not user_input:
            continue

        console.print("\n[dim]正在处理...[/dim]\n")

        result = await orchestrator.execute_project(user_input)

        print_result_summary(result)
        save_report(result, report_dir)

        # 生成代码
        if project_dir:
            generate_code(result, project_dir)

        # 显示最终报告预览
        if result.get("success"):
            _show_report_preview(result)


def _show_help():
    """显示帮助信息"""
    help_text = """
[bold cyan]命令帮助[/bold cyan]

[yellow]输入需求[/yellow]
  直接输入你的需求描述，系统将自动分析并生成方案

[yellow]set project <路径>[/yellow]
  设置代码生成的目标目录
  示例: set project ./my-project

[yellow]set report <路径>[/yellow]
  设置报告输出的目标目录
  示例: set report ./reports

[yellow]quit/exit/q[/yellow]
  退出程序
"""
    console.print(Panel(help_text, border_style="blue"))


def _show_report_preview(result: dict):
    """显示报告预览"""
    console.print("\n")
    console.print(Panel(
        Markdown(result.get('final_report', '')[:1500] + "\n..."),
        title="最终报告预览",
        border_style="blue"
    ))


async def single_run_mode(requirement: str, context: str = None, report_dir: str = "outputs", project_dir: str = None):
    """单次运行模式"""
    console.print(Panel.fit(
        f"[bold cyan]需求:[/bold cyan] {requirement}",
        title="多智能体协同系统",
        border_style="cyan"
    ))

    orchestrator = AgentOrchestrator()
    result = await orchestrator.execute_project(requirement, context)

    print_result_summary(result)
    save_report(result, report_dir)

    if project_dir:
        generate_code(result, project_dir)

    _show_report_preview(result)

    return result


def main():
    """主函数"""
    if not check_environment():
        sys.exit(1)

    import argparse

    parser = argparse.ArgumentParser(
        description="多智能体协同系统 - 分析需求并生成项目代码",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 交互式模式
  python main.py

  # 单次运行
  python main.py "开发一个任务管理系统"

  # 带上下文运行
  python main.py "开发电商网站" -c "面向年轻用户"

  # 指定输出目录
  python main.py "开发博客系统" -o ./reports -p ./my-project
        """
    )
    parser.add_argument(
        "requirement",
        nargs="?",
        help="用户需求（不提供则进入交互模式）"
    )
    parser.add_argument(
        "--context", "-c",
        help="额外的上下文信息"
    )
    parser.add_argument(
        "--output", "-o",
        default="outputs",
        help="报告输出目录（默认: outputs）"
    )
    parser.add_argument(
        "--project", "-p",
        help="代码生成目录（不设置则不生成代码）"
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="强制进入交互模式"
    )

    args = parser.parse_args()

    if args.interactive or not args.requirement:
        # 交互式模式
        asyncio.run(interactive_mode(args.output, args.project))
    else:
        # 单次运行模式
        asyncio.run(single_run_mode(args.requirement, args.context, args.output, args.project))


if __name__ == "__main__":
    main()
