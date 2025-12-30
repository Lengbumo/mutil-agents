"""
任务模型定义
"""
from typing import Optional, List, Any, Dict
from pydantic import BaseModel, Field
from enum import Enum


class TaskStatus(str, Enum):
    """任务状态枚举"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class TaskPriority(str, Enum):
    """任务优先级枚举"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AgentType(str, Enum):
    """智能体类型枚举"""
    COORDINATOR = "coordinator"
    PRODUCT = "product"
    UI = "ui"
    FRONTEND = "frontend"
    BACKEND = "backend"
    TESTING = "testing"
    DATA = "data"


class Task(BaseModel):
    """任务模型"""
    id: str = Field(description="任务唯一标识符")
    title: str = Field(description="任务标题")
    description: str = Field(description="任务详细描述")
    agent_type: AgentType = Field(description="负责此任务的智能体类型")
    status: TaskStatus = Field(default=TaskStatus.PENDING, description="任务状态")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="任务优先级")
    dependencies: List[str] = Field(default_factory=list, description="任务依赖的其他任务ID列表")
    input_data: Dict[str, Any] = Field(default_factory=dict, description="任务输入数据")
    output_data: Optional[Dict[str, Any]] = Field(default=None, description="任务输出数据")
    error_message: Optional[str] = Field(default=None, description="错误信息")
    retry_count: int = Field(default=0, description="重试次数")
    estimated_time: Optional[int] = Field(default=None, description="预估完成时间（秒）")
    created_at: Optional[str] = Field(default=None, description="创建时间")

    class Config:
        use_enum_values = True


class TaskResult(BaseModel):
    """任务执行结果"""
    task_id: str
    success: bool
    output: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    execution_time: float = 0.0


class ProjectPlan(BaseModel):
    """项目计划"""
    project_name: str
    description: str
    tasks: List[Task]
    execution_order: List[str] = Field(description="任务执行顺序（按依赖关系排序）")
    estimated_total_time: Optional[int] = None


class AgentResponse(BaseModel):
    """智能体响应"""
    agent_type: AgentType
    agent_name: str
    task_id: str
    content: str
    structured_data: Optional[Dict[str, Any]] = None
    success: bool
    timestamp: str
