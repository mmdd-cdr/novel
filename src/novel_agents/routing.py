from typing import Literal

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.types import Command

from .agents import NovelCrew
from .prompts import SUPERVISOR_PROMPT
from .schemas import RouteDecision
from .state import NovelState

RouteName = Literal["planner", "writer", "reviewer", "finalize"]


def _parse_route_decision(text: str) -> RouteDecision:
    """解析 supervisor 返回的纯文本路由结果。

    这样做是为了避开 `json_schema` 结构化输出，因为有些
    OpenAI-compatible 模型并不支持这种能力。
    """

    next_step = ""
    rationale = ""

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.lower().startswith("next_step:"):
            next_step = line.split(":", 1)[1].strip()
        elif line.lower().startswith("rationale:"):
            rationale = line.split(":", 1)[1].strip()

    if next_step not in {"planner", "writer", "reviewer", "finalize"}:
        raise ValueError(f"supervisor 返回了非法 next_step: {next_step!r}")

    return RouteDecision(
        next_step=next_step,
        rationale=rationale or "未提供路由原因。",
    )


def supervisor_node(state: NovelState, crew: NovelCrew) -> Command[RouteName]:
    """根据当前 state 决定下一步走向。

    把路由逻辑和 graph 装配拆开后，更容易单独测试和后续演进。
    这个文件适合放条件边相关的判断逻辑。
    """

    # TODO:
    # 1. 可以在这里保留简单的确定性路由
    # 2. 也可以调用 LLM 做动态路由
    # 3. 或者组合两种方式
    response = crew.supervisor.invoke(
        [
            HumanMessage(
                content=(
                    f"{SUPERVISOR_PROMPT}\n\n"
                    f"Brief:\n{state['brief']}\n\n"
                    f"Outline:\n{state.get('outline', '')}\n\n"
                    f"Draft:\n{state.get('draft', '')}\n\n"
                    f"Review notes:\n{state.get('review_notes', '')}\n\n"
                    f"Current iteration: {state.get('iteration', 0)}\n"
                    f"Max iterations: {state.get('max_iterations', 2)}\n"
                )
            )
        ]
    )
    route = _parse_route_decision(str(response.content))

    return Command(
        goto=route.next_step,
        update={
            "next_step": route.next_step,
            "routing_rationale": route.rationale,
            "messages": [
                AIMessage(
                    name="supervisor",
                    content=f"Route -> {route.next_step}: {route.rationale}",
                )
            ],
        },
    )
