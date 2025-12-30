"""
协调者智能体 - 负责任务分解和编排
"""
import os
import json
import uuid
from typing import List, Optional

from core.base_agent import BaseAgent, AgentConfig
from models.task import Task, TaskResult, ProjectPlan, AgentType


class CoordinatorAgent(BaseAgent):
    """协调者智能体 - 负责任务分解和编排"""

    def __init__(self):
        config = AgentConfig(
            name="协调者",
            role="项目协调者",
            goal="分析用户需求，将复杂任务分解为可执行的子任务，并协调各个专家智能体完成工作",
            instructions="""
你是一个经验丰富的项目协调者。你的职责是：

1. **理解需求**：深入分析用户的完整需求，识别核心目标和约束条件

2. **识别领域**：判断需求涉及哪些专业领域：
   - 产品需求分析 → 产品专家
   - 用户界面设计 → UI/UX专家
   - 前端开发 → 前端专家
   - 后端开发 → 后端专家
   - 测试策略 → 测试专家
   - 数据设计 → 数据专家

3. **任务分解**：将复杂需求分解为具体、可执行的任务

4. **确定顺序**：分析任务之间的依赖关系，确定执行顺序

5. **分配合适的专家**：为每个任务指派最合适的专家智能体

**输出格式要求**：
你必须以 JSON 格式输出任务分解结果，格式如下：
```json
{
  "project_name": "项目名称",
  "description": "项目描述",
  "tasks": [
    {
      "id": "task-001",
      "title": "任务标题",
      "description": "任务详细描述",
      "agent_type": "product|ui|frontend|backend|testing|data",
      "priority": "low|medium|high|critical",
      "dependencies": [],
      "input_data": {}
    }
  ],
  "execution_order": ["task-001", "task-002", ...],
  "estimated_total_time": 3600
}
```

**注意事项**：
- 任务ID必须唯一
- 确保任务之间的依赖关系合理
- 优先级标注清晰
- 任务描述具体明确
""",
            model=os.getenv("OPENAI_MODEL", "glm-4.7"),
            temperature=0.3,  # 降低温度以获得更结构化的输出
            max_tokens=3000
        )
        super().__init__(config)

    def process_task(self, task: Task, context: Optional[str] = None) -> TaskResult:
        """处理任务（协调者主要使用 analyze_requirements 方法）"""
        # 协调者主要负责需求分析，这个方法作为备用
        start_time = task.input_data.get("start_time", 0)

        try:
            project_plan = self.analyze_requirements(
                task.description,
                task.input_data.get("additional_context")
            )

            return TaskResult(
                task_id=task.id,
                success=True,
                output="需求分析完成",
                data={"project_plan": project_plan.dict()},
                execution_time=0
            )

        except Exception as e:
            return TaskResult(
                task_id=task.id,
                success=False,
                error=str(e),
                execution_time=0
            )

    def analyze_requirements(self, user_requirement: str, additional_context: Optional[str] = None) -> ProjectPlan:
        """
        分析用户需求，生成项目计划

        Args:
            user_requirement: 用户需求描述
            additional_context: 额外的上下文信息

        Returns:
            ProjectPlan: 项目计划，包含任务列表和执行顺序
        """
        prompt = f"""# 用户需求
{user_requirement}

请分析上述需求，并将项目分解为具体的任务，分配给相应的专家智能体。
"""

        if additional_context:
            prompt += f"\n\n# 附加上下文\n{additional_context}\n"

        response = self._call_llm(prompt)

        # 解析 JSON 响应
        try:
            # 尝试提取 JSON（处理可能的 markdown 代码块）
            json_str = self._extract_json(response)
            plan_data = json.loads(json_str)

            # 转换为 Task 对象列表
            tasks = []
            for task_data in plan_data.get("tasks", []):
                tasks.append(Task(
                    id=task_data["id"],
                    title=task_data["title"],
                    description=task_data["description"],
                    agent_type=AgentType(task_data["agent_type"]),
                    priority=task_data.get("priority", "medium"),
                    dependencies=task_data.get("dependencies", []),
                    input_data=task_data.get("input_data", {})
                ))

            return ProjectPlan(
                project_name=plan_data["project_name"],
                description=plan_data["description"],
                tasks=tasks,
                execution_order=plan_data.get("execution_order", [t.id for t in tasks]),
                estimated_total_time=plan_data.get("estimated_total_time")
            )

        except Exception as e:
            # 如果解析失败，返回一个简单的默认计划
            return self._create_fallback_plan(user_requirement, str(e))

    def _extract_json(self, text: str) -> str:
        """从文本中提取 JSON"""
        text = text.strip()

        # 移除 markdown 代码块标记
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]

        if text.endswith("```"):
            text = text[:-3]

        # 查找第一个 { 和最后一个 }
        start = text.find("{")
        end = text.rfind("}")

        if start != -1 and end != -1:
            return text[start:end + 1]

        return text

    def _create_fallback_plan(self, requirement: str, error: str) -> ProjectPlan:
        """创建后备计划（当 JSON 解析失败时）"""
        task_id = str(uuid.uuid4())[:8]

        return ProjectPlan(
            project_name="默认项目",
            description=requirement,
            tasks=[
                Task(
                    id=f"task-{task_id}-001",
                    title="分析需求",
                    description=f"分析以下需求：{requirement}\n\n注意：由于解析错误（{error}），这是一个默认任务。",
                    agent_type=AgentType.PRODUCT,
                    dependencies=[]
                )
            ],
            execution_order=[f"task-{task_id}-001"],
            estimated_total_time=3600
        )

    def synthesize_results(self, project_name: str, task_results: List[TaskResult]) -> str:
        """
        汇总所有专家的输出，生成最终方案

        Args:
            project_name: 项目名称
            task_results: 所有任务的执行结果

        Returns:
            str: 汇总后的方案文档
        """
        # 构建汇总提示词
        results_summary = "# 各专家输出\n\n"

        for result in task_results:
            if result.success:
                agent_name = result.data.get("agent_name", "未知专家") if result.data else "未知专家"
                results_summary += f"## {agent_name}\n\n{result.output}\n\n"
            else:
                results_summary += f"## 错误 (任务: {result.task_id})\n\n{result.error}\n\n"

        prompt = f"""# 项目汇总 - {project_name}

以下是各专家智能体的输出结果：

{results_summary}

请将上述各专家的输出整合成一份完整、连贯的项目方案文档。
要求：
1. 结构清晰，层次分明
2. 内容完整，覆盖所有方面
3. 逻辑连贯，各部分衔接自然
4. 使用 Markdown 格式
"""

        response = self._call_llm(prompt)
        return response
