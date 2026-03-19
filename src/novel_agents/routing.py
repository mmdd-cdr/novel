from typing import Literal

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.types import Command

from .agents import NovelCrew
from .prompts import SUPERVISOR_PROMPT
from .schemas import RouteDecision
from .state import NovelState

RouteName = Literal["planner", "writer", "reviewer", "finalize"]

def should_optimize_world(state: NovelState) -> str:
    """根据世界观审校结果决定下一步。"""
    decision = state.get("checked_decision", "")
    if decision == "pass":
        return "write_file"

    return "optimize_world"