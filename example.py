"""
多智能体协同系统 - 使用示例
"""
import asyncio
from core.agent_orchestrator import AgentOrchestrator


async def example_basic():
    """基础示例 - 简单需求分析"""
    orchestrator = AgentOrchestrator()

    result = await orchestrator.execute_project(
        user_requirement="开发一个待办事项管理应用"
    )

    if result["success"]:
        print("=" * 60)
        print("项目名称:", result["project_plan"].project_name)
        print("=" * 60)
        print("\n最终报告:")
        print(result["final_report"])


async def example_with_context():
    """带上下文的示例"""
    orchestrator = AgentOrchestrator()

    result = await orchestrator.execute_project(
        user_requirement="开发一个团队协作的任务管理系统",
        additional_context="""
        需要支持以下功能：
        - 团队成员管理
        - 任务分配和追踪
        - 实时通知
        - 进度可视化
        - 文件共享

        技术偏好：
        - 前端使用 React
        - 后端使用 Python
        """
    )

    if result["success"]:
        print(result["final_report"])


async def example_ecommerce():
    """电商网站示例"""
    orchestrator = AgentOrchestrator()

    result = await orchestrator.execute_project(
        user_requirement="""
        开发一个B2C电商平台，主要功能包括：
        1. 商品展示和搜索
        2. 购物车和结算
        3. 用户账户管理
        4. 订单管理和追踪
        5. 支付集成
        """,
        additional_context="目标用户是25-35岁的城市白领，需要简洁现代的设计风格"
    )

    if result["success"]:
        # 查看任务分解情况
        print("\n" + "=" * 60)
        print("任务分解结果:")
        print("=" * 60)

        for i, task in enumerate(result["project_plan"].tasks, 1):
            agent_type = task.agent_type.value
            deps = f" (依赖: {task.dependencies})" if task.dependencies else ""
            print(f"{i}. [{agent_type}] {task.title}{deps}")

        print("\n" + "=" * 60)
        print("各专家输出:")
        print("=" * 60)

        for task_result in result["task_results"]:
            if task_result.success:
                agent_name = task_result.data.get("agent_name", "专家")
                print(f"\n【{agent_name}】")
                print(task_result.output[:500] + "..." if len(task_result.output) > 500 else task_result.output)
                print("-" * 60)

        print("\n" + "=" * 60)
        print("汇总报告:")
        print("=" * 60)
        print(result["final_report"])


if __name__ == "__main__":
    print("选择要运行的示例:")
    print("1. 基础示例 - 待办事项应用")
    print("2. 带上下文 - 团队协作系统")
    print("3. 完整示例 - 电商平台")

    choice = input("\n请输入选项 (1/2/3): ").strip()

    if choice == "1":
        asyncio.run(example_basic())
    elif choice == "2":
        asyncio.run(example_with_context())
    elif choice == "3":
        asyncio.run(example_ecommerce())
    else:
        print("无效选项，运行基础示例")
        asyncio.run(example_basic())
