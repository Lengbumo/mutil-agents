"""
智能体编排器 - 协调所有智能体的工作
"""
import asyncio
import time
from typing import List, Optional, Dict, Any
from datetime import datetime

from core.coordinator_agent import CoordinatorAgent
from core.expert_agent import ExpertAgentFactory, ExpertAgent
from models.task import Task, TaskResult, ProjectPlan, AgentType, TaskStatus


class AgentOrchestrator:
    """智能体编排器 - 协调所有智能体的工作"""

    def __init__(self, parallel_execution: bool = True, max_parallel: int = 5):
        """
        初始化编排器

        Args:
            parallel_execution: 是否并行执行独立任务
            max_parallel: 最大并行任务数
        """
        self.coordinator = CoordinatorAgent()
        self.experts: Dict[AgentType, ExpertAgent] = ExpertAgentFactory.create_all()
        self.parallel_execution = parallel_execution
        self.max_parallel = max_parallel
        self.execution_history: List[Dict[str, Any]] = []

    async def execute_project(self, user_requirement: str, additional_context: Optional[str] = None) -> Dict[str, Any]:
        """
        执行完整的项目流程

        Args:
            user_requirement: 用户需求
            additional_context: 额外上下文

        Returns:
            Dict: 包含项目计划和最终结果的字典
        """
        start_time = time.time()
        execution_id = datetime.now().strftime("%Y%m%d_%H%M%S")

        print(f"\n{'='*60}")
        print(f"开始执行项目 - ID: {execution_id}")
        print(f"{'='*60}\n")

        try:
            # 第一步：协调者分析需求，生成项目计划
            print("📋 第一步：协调者正在分析需求...")
            project_plan = self.coordinator.analyze_requirements(user_requirement, additional_context)

            print(f"✅ 项目计划生成完成")
            print(f"   - 项目名称: {project_plan.project_name}")
            print(f"   - 任务数量: {len(project_plan.tasks)}")
            print(f"   - 预估时间: {project_plan.estimated_total_time or '未知'} 秒\n")

            # 显示任务列表
            self._print_task_list(project_plan.tasks)

            # 第二步：按顺序执行任务
            print(f"\n🚀 第二步：开始执行任务...\n")
            task_results = await self._execute_tasks(project_plan)

            # 第三步：汇总结果
            print(f"\n📝 第三步：汇总专家输出...")
            final_report = self.coordinator.synthesize_results(
                project_plan.project_name,
                task_results
            )

            execution_time = time.time() - start_time

            # 记录执行历史
            history_entry = {
                "execution_id": execution_id,
                "project_name": project_plan.project_name,
                "total_tasks": len(project_plan.tasks),
                "successful_tasks": sum(1 for r in task_results if r.success),
                "failed_tasks": sum(1 for r in task_results if not r.success),
                "execution_time": execution_time,
                "timestamp": datetime.now().isoformat()
            }
            self.execution_history.append(history_entry)

            return {
                "success": True,
                "project_plan": project_plan,
                "task_results": task_results,
                "final_report": final_report,
                "execution_time": execution_time,
                "execution_id": execution_id
            }

        except Exception as e:
            execution_time = time.time() - start_time
            print(f"\n❌ 执行出错: {str(e)}")

            return {
                "success": False,
                "error": str(e),
                "execution_time": execution_time,
                "execution_id": execution_id
            }

    async def _execute_tasks(self, project_plan: ProjectPlan) -> List[TaskResult]:
        """
        执行项目中的所有任务

        Args:
            project_plan: 项目计划

        Returns:
            List[TaskResult]: 所有任务的执行结果
        """
        results = []
        completed_tasks = set()
        task_map = {task.id: task for task in project_plan.tasks}

        # 按执行顺序处理任务
        for task_id in project_plan.execution_order:
            task = task_map.get(task_id)
            if not task:
                continue

            # 检查依赖是否完成
            if not all(dep_id in completed_tasks for dep_id in task.dependencies):
                print(f"⏳ 任务 '{task.title}' 的依赖尚未完成，等待中...")
                await asyncio.sleep(0.5)
                # 简单重试（实际应使用更复杂的依赖管理）
                if not all(dep_id in completed_tasks for dep_id in task.dependencies):
                    results.append(TaskResult(
                        task_id=task.id,
                        success=False,
                        error="依赖任务未完成"
                    ))
                    continue

            # 执行任务
            result = await self._execute_single_task(task, results)
            results.append(result)

            if result.success:
                completed_tasks.add(task_id)
            else:
                print(f"⚠️ 任务失败，但继续执行后续任务...")

        return results

    async def _execute_single_task(
        self,
        task: Task,
        previous_results: List[TaskResult]
    ) -> TaskResult:
        """
        执行单个任务

        Args:
            task: 要执行的任务
            previous_results: 之前任务的结果（用于上下文）

        Returns:
            TaskResult: 任务执行结果
        """
        expert = self.experts.get(task.agent_type)
        if not expert:
            return TaskResult(
                task_id=task.id,
                success=False,
                error=f"未找到专家智能体: {task.agent_type}"
            )

        # 构建上下文（从相关的前置任务结果中提取）
        context = self._build_context(task, previous_results)

        print(f"🔧 [{expert.config.name}] 执行任务: {task.title}")

        try:
            # 在线程池中执行以避免阻塞
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: expert.process_task(task, context)
            )

            if result.success:
                print(f"✅ [{expert.config.name}] 任务完成")
            else:
                print(f"❌ [{expert.config.name}] 任务失败: {result.error}")

            return result

        except Exception as e:
            print(f"❌ [{expert.config.name}] 执行异常: {str(e)}")
            return TaskResult(
                task_id=task.id,
                success=False,
                error=str(e)
            )

    def _build_context(self, task: Task, previous_results: List[TaskResult]) -> Optional[str]:
        """
        为任务构建上下文信息

        Args:
            task: 当前任务
            previous_results: 之前任务的结果

        Returns:
            str: 上下文字符串
        """
        if not task.dependencies and not previous_results:
            return None

        context_parts = []

        # 添加依赖任务的输出
        for result in previous_results:
            if result.success and result.task_id in task.dependencies:
                agent_name = result.data.get("agent_name", "专家") if result.data else "专家"
                context_parts.append(f"## {agent_name}的输出\n{result.output}\n")

        # 添加所有相关结果（如果没有特定依赖）
        if not task.dependencies and previous_results:
            context_parts.append("## 前置任务输出摘要\n")
            for result in previous_results[-3:]:  # 只取最近3个
                if result.success:
                    context_parts.append(f"- {result.data.get('agent_name', '专家')}: 已完成\n")

        return "\n".join(context_parts) if context_parts else None

    def _print_task_list(self, tasks: List[Task]):
        """打印任务列表"""
        agent_names = {
            AgentType.PRODUCT: "产品专家",
            AgentType.UI: "UI/UX专家",
            AgentType.FRONTEND: "前端专家",
            AgentType.BACKEND: "后端专家",
            AgentType.TESTING: "测试专家",
            AgentType.DATA: "数据专家",
        }

        print("任务列表:")
        for i, task in enumerate(tasks, 1):
            agent_name = agent_names.get(task.agent_type, task.agent_type)
            deps = f" (依赖: {', '.join(task.dependencies)})" if task.dependencies else ""
            print(f"  {i}. [{agent_name}] {task.title}{deps}")

    def get_execution_history(self) -> List[Dict[str, Any]]:
        """获取执行历史"""
        return self.execution_history

    def reset(self):
        """重置编排器状态"""
        self.coordinator.reset_conversation()
        for expert in self.experts.values():
            expert.reset_conversation()
        self.execution_history = []


# 便捷函数
async def run_multi_agent_analysis(
    user_requirement: str,
    additional_context: Optional[str] = None,
    parallel_execution: bool = True
) -> Dict[str, Any]:
    """
    运行多智能体分析的便捷函数

    Args:
        user_requirement: 用户需求描述
        additional_context: 额外的上下文信息
        parallel_execution: 是否并行执行独立任务

    Returns:
        Dict: 执行结果
    """
    orchestrator = AgentOrchestrator(parallel_execution=parallel_execution)
    return await orchestrator.execute_project(user_requirement, additional_context)
