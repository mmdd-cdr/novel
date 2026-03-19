from turtle import title
from typing import Annotated
from typing_extensions import TypedDict, Literal

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class NovelState(TypedDict, total=False):
    """图中共享的状态对象。

    建议只保留可复用的原始数据，让每个节点按需组织自己的 prompt。
    """
    novel_name: str
    messages: Annotated[list[AnyMessage], add_messages]
    user_input_world: str
    world_info_text: str
    checked_decision: Literal["pass", "minor_revise", "major_revise", "rebuild"]
    checked_json: dict


    outline: str
    draft: str
    review_notes: str
    final_story: str
    next_step: str
    routing_rationale: str
    iteration: int
    max_iterations: int
