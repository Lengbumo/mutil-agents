# 多智能体协同系统 (Multi-Agent Collaboration System)

一个基于大语言模型的多智能体协同系统，可以自动分析用户需求，调用各个领域的专家智能体（产品、UI、前端、后端、测试、数据等），并汇总生成完整的项目方案。

## 系统架构

```
用户需求
    ↓
协调者智能体 (Coordinator)
    ↓
任务分解与编排
    ↓
┌─────────────────────────────────────────┐
│  并行/串行执行各专家任务                  │
├─────────┬─────────┬─────────┬───────────┤
│产品专家 │ UI专家  │前端专家 │后端专家   │
├─────────┼─────────┼─────────┼───────────┤
│测试专家 │数据专家 │ ...     │           │
└─────────┴─────────┴─────────┴───────────┘
    ↓
结果汇总
    ↓
完整项目方案
```

## 专家智能体

| 智能体 | 职责 |
|--------|------|
| 协调者 | 分析需求、分解任务、编排执行、汇总结果 |
| 产品专家 | 需求分析、功能定义、用户故事、产品规划 |
| UI/UX专家 | 界面设计、交互设计、设计规范 |
| 前端专家 | 技术选型、架构设计、组件开发 |
| 后端专家 | API设计、数据库设计、业务逻辑 |
| 测试专家 | 测试策略、测试用例、验收标准 |
| 数据专家 | 数据模型、存储策略、数据迁移 |

## 安装

```bash
# 克隆项目
git clone <repo-url>
cd mutil-agents

# 安装依赖
pip install -r requirements.txt
```

## 配置

1. 复制环境变量模板：
```bash
cp .env.example .env
```

2. 编辑 `.env` 文件，填入你的 API 配置：

**使用智谱AI GLM-4.7** (默认推荐):
```env
OPENAI_API_KEY=your_glm_api_key_here
OPENAI_BASE_URL=https://open.bigmodel.cn/api/paas/v4
OPENAI_MODEL=glm-4.7
```

**备选模型**:
- `glm-4-flash` - 更快更经济，适合简单任务
- `glm-4-plus` - 更强能力，适合复杂推理
- `glm-4-air` - 轻量级模型

获取 API Key: https://open.bigmodel.cn/

## 使用

### 交互式模式

```bash
python main.py
```

然后输入你的需求即可。

### 单次运行模式

```bash
python main.py "你的需求描述"
```

### 带上下文运行

```bash
python main.py "开发一个电商网站" --context "主要面向年轻人，需要支持移动端"
```

## 代码示例

### 直接使用编排器

```python
import asyncio
from core.agent_orchestrator import AgentOrchestrator

async def main():
    orchestrator = AgentOrchestrator()

    result = await orchestrator.execute_project(
        user_requirement="开发一个在线任务管理应用",
        additional_context="需要支持团队协作和实时同步"
    )

    if result["success"]:
        print(result["final_report"])

asyncio.run(main())
```

### 使用便捷函数

```python
import asyncio
from core.agent_orchestrator import run_multi_agent_analysis

async def main():
    result = await run_multi_agent_analysis(
        user_requirement="设计一个博客系统"
    )
    print(result["final_report"])

asyncio.run(main())
```

### 自定义智能体

```python
from core.base_agent import BaseAgent, AgentConfig
from models.task import Task, TaskResult, AgentType

class CustomExpert(BaseAgent):
    def __init__(self):
        config = AgentConfig(
            name="自定义专家",
            role="领域专家",
            goal="完成特定任务",
            instructions="你的指导原则...",
        )
        super().__init__(config)

    def process_task(self, task: Task, context: str = None) -> TaskResult:
        # 实现你的任务处理逻辑
        response = self._call_llm(f"处理任务: {task.description}")
        return TaskResult(
            task_id=task.id,
            success=True,
            output=response
        )
```

## 项目结构

```
mutil-agents/
├── config/
│   └── agents.yaml          # 智能体配置文件
├── core/
│   ├── __init__.py
│   ├── base_agent.py        # 基础智能体类
│   ├── expert_agent.py      # 专家智能体实现
│   ├── coordinator_agent.py # 协调者智能体
│   └── agent_orchestrator.py # 智能体编排器
├── models/
│   ├── __init__.py
│   └── task.py              # 数据模型定义
├── outputs/                 # 输出报告目录
├── main.py                  # 主入口文件
├── requirements.txt         # 项目依赖
├── .env.example            # 环境变量模板
└── README.md               # 项目文档
```

## 扩展建议

1. **添加更多专家智能体**：在 `expert_agent.py` 中创建新的专家类
2. **自定义任务分解逻辑**：修改 `coordinator_agent.py` 中的提示词
3. **集成其他 LLM**：修改 `base_agent.py` 中的 `_call_llm` 方法
4. **持久化存储**：添加数据库支持，保存执行历史和结果
5. **Web 界面**：使用 FastAPI 或 Flask 创建 Web 服务
6. **任务调度**：集成 Celery 或类似工具实现异步任务队列

## License

MIT
