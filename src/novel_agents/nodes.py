from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from .agents import NovelCrew
from .state import NovelState
import json
import os

def get_user_input(state: NovelState) -> dict:
    """
    根据 state 获取用户输入。
    """
    world_name = input("请输入你想要构建世界的名称:")
    user_input = input("请输入你想要构建一个什么样的世界: ")
    return { "novel_name": world_name, "user_input_world": user_input }

def get_world_building_info(state: NovelState, crew: NovelCrew) -> dict:
    """
    根据用户描述生成小说世界观设定。
    """
    print('正在构建世界...')
    result = crew.build_world.invoke({"messages": [HumanMessage(content=state["user_input_world"])]})
    print(f'世界雏形创建完成')
    world_text = _last_ai_text(result["messages"])
    return { "world_info_text": world_text}

def write_file(state: NovelState, filename: str = "世界观.txt") -> dict:
    """将世界设定写入文件"""
    root_path = os.path.join('output', state["novel_name"] or "未命名")
    os.makedirs(root_path, exist_ok=True)
    output_file = os.path.join(root_path, filename)
    try:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(state["world_info_text"])
            print(f"世界已保存到 {output_file}")
    except Exception as e:
        print(f"保存世界失败: {e}")
    return {}

def reviewer_world(state: NovelState, crew: NovelCrew) -> dict:
    """
    对世界设定进行评审。
    """
    print('正在校验世界...')
    result = crew.world_reviewer.invoke({"messages": [HumanMessage(content=state["world_info_text"])]})
    print(f'校验世界完成')
    raw_content = result["messages"][-1].content
    data = json.loads(raw_content)
    decision = data["verdict"]["decision"]
    return { "checked_decision": decision, "checked_json": data }

def optimize_world(state: NovelState, crew: NovelCrew) -> dict:
    """
    根据评审结果优化世界设定。
    """
    print('正在优化世界...')
    result = crew.world_optimizer.invoke({"messages": [HumanMessage(content=f"""
    【原始世界观】
    {state["world_info_text"]}
    【审校结果JSON】
    {state["checked_json"]}
    """)]})
    print(f'优化世界完成')
    world_text = _last_ai_text(result["messages"])
    return { "world_info_text": world_text}

def _last_ai_text(messages: list[BaseMessage]) -> str:
    """从 agent 返回的消息列表中提取最后一条 AI 文本。"""

    for message in reversed(messages):
        if isinstance(message, AIMessage):
            return str(message.content)
    raise ValueError("Agent 返回结果中没有 AIMessage。")


def _planner_input(state: NovelState) -> str:
    """根据 state 组装 planner 的输入。

    TODO: 换成你自己的输入格式化逻辑。
    """

    return f"TODO planner input\n\nBrief:\n{state['brief']}\n"


def _writer_input(state: NovelState) -> str:
    """根据 state 组装 writer 的输入。

    TODO: 设计 writer 如何消费 outline、draft 和 review feedback。
    """

    return (
        "TODO writer input\n\n"
        f"Brief:\n{state['brief']}\n\n"
        f"Outline:\n{state.get('outline', '')}\n\n"
        f"Draft:\n{state.get('draft', '')}\n\n"
        f"Review notes:\n{state.get('review_notes', '')}\n"
    )


def _reviewer_input(state: NovelState) -> str:
    """根据 state 组装 reviewer 的输入。

    TODO: 设计你需要的评审维度和输出格式。
    """

    return (
        "TODO reviewer input\n\n"
        f"Brief:\n{state['brief']}\n\n"
        f"Outline:\n{state.get('outline', '')}\n\n"
        f"Draft:\n{state.get('draft', '')}\n"
    )


def planner_node(state: NovelState, crew: NovelCrew) -> dict:
    """执行 planner 节点。

    TODO: 决定 planner 应该更新哪些状态字段。
    """

    result = crew.planner.invoke({"messages": [HumanMessage(content=_planner_input(state))]})
    outline = _last_ai_text(result["messages"])
    return {
        "outline": outline,
        "messages": [AIMessage(name="planner", content=outline)],
    }


def writer_node(state: NovelState, crew: NovelCrew) -> dict:
    """执行 writer 节点。

    TODO: 决定是否每次写作都递增 iteration。
    """

    result = crew.writer.invoke({"messages": [HumanMessage(content=_writer_input(state))]})
    draft = _last_ai_text(result["messages"])
    return {
        "draft": draft,
        "iteration": state.get("iteration", 0) + 1,
        "messages": [AIMessage(name="writer", content=draft)],
    }


def reviewer_node(state: NovelState, crew: NovelCrew) -> dict:
    """执行 reviewer 节点。

    TODO: 决定你要 approval 标记、分数，还是自由文本评审意见。
    """

    result = crew.reviewer.invoke({"messages": [HumanMessage(content=_reviewer_input(state))]})
    review_notes = _last_ai_text(result["messages"])
    return {
        "review_notes": review_notes,
        "messages": [AIMessage(name="reviewer", content=review_notes)],
    }


def finalize_node(state: NovelState) -> dict:
    """执行收尾节点。

    在真实系统里，这里通常适合做持久化、发布触发或结构化产物组装。
    """

    # TODO: 替换成你自己的最终产物组装逻辑。
    final_story = state.get("draft", "").strip()
    return {
        "final_story": final_story,
        "messages": [AIMessage(name="finalize", content="Workflow finalized.")],
    }
