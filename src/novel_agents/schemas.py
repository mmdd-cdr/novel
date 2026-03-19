from typing import Literal

from pydantic import BaseModel, Field


class RouteDecision(BaseModel):
    """supervisor 路由模型返回的结构化结果。"""

    next_step: Literal["planner", "writer", "reviewer", "finalize"] = Field(
        description="下一步要执行的 specialist 节点。"
    )
    rationale: str = Field(
        description="用于调试和观测的简短原因说明。"
    )
