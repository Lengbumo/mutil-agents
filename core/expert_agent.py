"""
专家智能体实现
"""
import os
import time
from typing import Optional
from datetime import datetime

from core.base_agent import BaseAgent, AgentConfig
from models.task import Task, TaskResult, AgentResponse, AgentType


class ExpertAgent(BaseAgent):
    """专家智能体基类"""

    def __init__(self, config: AgentConfig, agent_type: AgentType):
        super().__init__(config)
        self.agent_type = agent_type

    def process_task(self, task: Task, context: Optional[str] = None) -> TaskResult:
        """处理任务"""
        start_time = time.time()
        task.status = "in_progress"

        try:
            # 构建提示词
            prompt = self._build_task_prompt(task)

            # 调用LLM
            response = self._call_llm(prompt, context)

            execution_time = time.time() - start_time

            return TaskResult(
                task_id=task.id,
                success=True,
                output=response,
                data={
                    "agent_type": self.agent_type,
                    "agent_name": self.config.name,
                    "timestamp": datetime.now().isoformat()
                },
                execution_time=execution_time
            )

        except Exception as e:
            execution_time = time.time() - start_time
            return TaskResult(
                task_id=task.id,
                success=False,
                error=str(e),
                execution_time=execution_time
            )

    def _build_task_prompt(self, task: Task) -> str:
        """构建任务提示词"""
        prompt = f"""# 任务
{task.title}

## 任务描述
{task.description}

## 输入数据
"""
        if task.input_data:
            for key, value in task.input_data.items():
                prompt += f"- **{key}**: {value}\n"
        else:
            prompt += "（无）\n"

        return prompt


# 各领域专家智能体
class ProductExpert(ExpertAgent):
    """产品专家"""

    def __init__(self):
        config = AgentConfig(
            name="产品专家",
            role="资深产品经理",
            goal="分析产品需求，定义功能规格，制定产品路线图",
            instructions="""
你是一个资深产品经理。你的职责是：
1. 分析和理解用户的业务需求
2. 定义产品功能列表和优先级
3. 编写用户故事和验收标准
4. 设计产品流程和交互逻辑
5. 制定产品迭代计划

输出格式要求：
- 使用 Markdown 格式
- 包含清晰的结构和标题
- 使用表格展示功能列表
- 使用列表展示用户故事
""",
            model=os.getenv("OPENAI_MODEL", "glm-4.7")
        )
        super().__init__(config, AgentType.PRODUCT)


class UIExpert(ExpertAgent):
    """UI/UX专家"""

    def __init__(self):
        config = AgentConfig(
            name="UI/UX专家",
            role="UI/UX设计师",
            goal="设计用户界面，优化用户体验",
            instructions="""
你是一个专业的UI/UX设计师。你的职责是：
1. 设计用户界面布局和视觉风格
2. 定义交互模式和用户体验流程
3. 编写设计规范和组件库说明
4. 提供可访问性和响应式设计建议
5. 输出线框图和原型设计描述

输出格式要求：
- 使用 Markdown 格式
- 使用 ASCII 艺术或描述展示界面布局
- 使用代码块展示设计规范
""",
            model=os.getenv("OPENAI_MODEL", "glm-4.7")
        )
        super().__init__(config, AgentType.UI)


class FrontendExpert(ExpertAgent):
    """前端专家"""

    def __init__(self):
        config = AgentConfig(
            name="前端专家",
            role="资深前端工程师",
            goal="设计和实现前端架构，开发用户界面",
            instructions="""
你是一个资深前端工程师。你的职责是：
1. 选择合适的前端技术栈
2. 设计前端项目架构
3. 实现组件化开发
4. 处理状态管理和路由
5. 优化前端性能和用户体验

输出格式要求：
- 使用 Markdown 格式
- 技术选型需要说明理由
- 架构设计使用代码块或图表展示
- 提供代码示例
""",
            model=os.getenv("OPENAI_MODEL", "glm-4.7")
        )
        super().__init__(config, AgentType.FRONTEND)


class BackendExpert(ExpertAgent):
    """后端专家"""

    def __init__(self):
        config = AgentConfig(
            name="后端专家",
            role="资深后端工程师",
            goal="设计后端架构，实现API和业务逻辑",
            instructions="""
你是一个资深后端工程师。你的职责是：
1. 设计后端系统架构
2. 定义API接口规范
3. 设计数据库模型
4. 实现业务逻辑和数据处理
5. 考虑性能、安全和可扩展性

输出格式要求：
- 使用 Markdown 格式
- API 使用 OpenAPI/Swagger 格式
- 数据库模型使用 ER 图描述
- 提供伪代码或示例代码
""",
            model=os.getenv("OPENAI_MODEL", "glm-4.7")
        )
        super().__init__(config, AgentType.BACKEND)


class TestingExpert(ExpertAgent):
    """测试专家"""

    def __init__(self):
        config = AgentConfig(
            name="测试专家",
            role="资深QA工程师",
            goal="制定测试策略，编写测试用例",
            instructions="""
你是一个资深QA工程师。你的职责是：
1. 分析需求，识别测试场景
2. 制定测试计划和策略
3. 编写测试用例（功能测试、集成测试、性能测试）
4. 定义验收标准
5. 提供自动化测试建议

输出格式要求：
- 使用 Markdown 格式
- 测试用例使用表格展示
- 测试场景使用列表
- 提供测试代码示例
""",
            model=os.getenv("OPENAI_MODEL", "glm-4.7")
        )
        super().__init__(config, AgentType.TESTING)


class DataExpert(ExpertAgent):
    """数据专家"""

    def __init__(self):
        config = AgentConfig(
            name="数据专家",
            role="资深数据工程师",
            goal="设计数据模型，制定数据策略",
            instructions="""
你是一个资深数据工程师。你的职责是：
1. 设计数据模型和数据库结构
2. 制定数据存储和备份策略
3. 设计数据同步和迁移方案
4. 提供数据分析和可视化建议
5. 考虑数据安全和隐私保护

输出格式要求：
- 使用 Markdown 格式
- 数据模型使用表格或 ER 图
- 策略使用列表或流程图
- 提供SQL示例（如适用）
""",
            model=os.getenv("OPENAI_MODEL", "glm-4.7")
        )
        super().__init__(config, AgentType.DATA)


# 专家工厂
class ExpertAgentFactory:
    """专家智能体工厂"""

    _agents = {
        AgentType.PRODUCT: ProductExpert,
        AgentType.UI: UIExpert,
        AgentType.FRONTEND: FrontendExpert,
        AgentType.BACKEND: BackendExpert,
        AgentType.TESTING: TestingExpert,
        AgentType.DATA: DataExpert,
    }

    @classmethod
    def create(cls, agent_type: AgentType) -> ExpertAgent:
        """创建专家智能体"""
        agent_class = cls._agents.get(agent_type)
        if agent_class is None:
            raise ValueError(f"未知的智能体类型: {agent_type}")
        return agent_class()

    @classmethod
    def create_all(cls) -> dict[AgentType, ExpertAgent]:
        """创建所有专家智能体"""
        return {agent_type: cls.create(agent_type) for agent_type in cls._agents}
