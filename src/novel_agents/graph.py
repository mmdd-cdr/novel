from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from .agents import NovelCrew, build_crew
from .config import Settings, get_settings
from .nodes import get_world_building_info, get_user_input, write_file, reviewer_world, optimize_world
from .routing import should_optimize_world
from .state import NovelState


def build_app(settings: Settings | None = None, crew: NovelCrew | None = None):
    """编译 LangGraph 应用。

    这个文件只负责图装配：
    - 注册节点
    - 连接边
    - 编译工作流
    """

    resolved_settings = settings or get_settings()
    crew = crew or build_crew(resolved_settings)

    workflow = StateGraph(NovelState)
    # 获取用户输入
    workflow.add_node("get_user_input", get_user_input)
    workflow.add_node("get_world_building_info", lambda state: get_world_building_info(state, crew))
    workflow.add_node("write_file", lambda state: write_file(state, "世界观.txt"))
    workflow.add_node("reviewer_world", lambda state: reviewer_world(state, crew))
    workflow.add_node("optimize_world", lambda state: optimize_world(state, crew))

    workflow.add_edge(START, "get_user_input")
    workflow.add_edge("get_user_input", "get_world_building_info")
    workflow.add_edge("get_world_building_info", "reviewer_world")
    workflow.add_edge("optimize_world", "reviewer_world")
    workflow.add_conditional_edges("reviewer_world", should_optimize_world)
    workflow.add_edge("write_file", END)

    if resolved_settings.enable_memory:
        return workflow.compile(checkpointer=MemorySaver())
    return workflow.compile()
