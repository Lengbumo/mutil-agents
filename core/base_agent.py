"""
基础智能体类
"""
import os
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from datetime import datetime

from openai import OpenAI
from pydantic import BaseModel

from models.task import Task, TaskResult, AgentResponse


class AgentConfig(BaseModel):
    """智能体配置"""
    name: str
    role: str
    goal: str
    instructions: str
    model: str = "gpt-4"
    temperature: float = 0.7
    max_tokens: int = 2000
    output_format: str = "markdown"


class BaseAgent(ABC):
    """智能体基类"""

    def __init__(self, config: AgentConfig):
        self.config = config

        # 获取 API 配置，支持 GLM-4.7
        api_key = os.getenv("OPENAI_API_KEY")
        base_url = os.getenv("OPENAI_BASE_URL", "https://open.bigmodel.cn/api/paas/v4")

        if not api_key:
            raise ValueError("未设置 OPENAI_API_KEY 环境变量")

        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )
        self.conversation_history: List[Dict[str, str]] = []

    def _build_system_prompt(self) -> str:
        """构建系统提示词"""
        return f"""# 角色定义
你是一位{self.config.role}。

# 目标
{self.config.goal}

# 指导原则
{self.config.instructions}

# 输出要求
1. 以{self.config.output_format}格式输出
2. 保持专业、准确、详细
3. 如果信息不足，主动提出问题
4. 输出结构化、易读的内容
"""

    def _call_llm(self, user_message: str, context: Optional[str] = None) -> str:
        """调用大语言模型"""
        system_prompt = self._build_system_prompt()

        messages = [{"role": "system", "content": system_prompt}]

        # 添加对话历史
        messages.extend(self.conversation_history)

        # 添加上下文（如果有）
        if context:
            messages.append({"role": "system", "content": f"## 上下文信息\n{context}"})

        # 添加用户消息
        messages.append({"role": "user", "content": user_message})

        try:
            response = self.client.chat.completions.create(
                model=self.config.model,
                messages=messages,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens
            )
            result = response.choices[0].message.content

            # 保存到对话历史
            self.conversation_history.append({"role": "user", "content": user_message})
            self.conversation_history.append({"role": "assistant", "content": result})

            return result

        except Exception as e:
            return f"调用LLM时发生错误: {str(e)}"

    @abstractmethod
    def process_task(self, task: Task, context: Optional[str] = None) -> TaskResult:
        """处理任务（子类必须实现）"""
        pass

    def reset_conversation(self):
        """重置对话历史"""
        self.conversation_history = []

    def get_info(self) -> Dict[str, Any]:
        """获取智能体信息"""
        return {
            "name": self.config.name,
            "role": self.config.role,
            "goal": self.config.goal,
            "model": self.config.model
        }
