# argparse 用来解析命令行参数。
import argparse
# pprint 用来更易读地打印结果字典。
from pprint import pprint
# uuid4 用来生成默认的 thread_id。
from uuid import uuid4

# load_dotenv 会把 .env 文件中的变量加载进当前进程环境。
from dotenv import load_dotenv

# 读取项目配置。
from .config import get_settings
# 构建 LangGraph 应用。
from .graph import build_app


def parse_args() -> argparse.Namespace:
    # 创建命令行参数解析器。
    parser = argparse.ArgumentParser(
        description="运行 LangChain + LangGraph 多 Agent 脚手架。"
    )
    # --brief 是必须参数，用来接收用户输入的故事需求。
    # parser.add_argument("--brief", required=True, help="传入给 agent 团队的故事需求。")
    # --thread-id 是可选参数，用于指定 LangGraph 的线程标识。
    parser.add_argument(
        "--thread-id",
        default=f"novel-{uuid4().hex[:8]}",
        help="LangGraph checkpointer 使用的线程标识。",
    )
    # 真正执行参数解析。
    args = parser.parse_args()
    # 返回解析后的参数对象。
    return args


def main() -> None:
    # 把 .env 中的变量注入当前进程环境。
    load_dotenv()

    # 获取用户传入的参数。
    args = parse_args()

    # 从环境变量中构建 Settings 对象。
    settings = get_settings()

    # 根据配置创建图对象。
    app = build_app(settings=settings)

    # 开始构造第一次调用图时传入的初始状态。
    initial_state = {
        # 用户输入的故事需求。
        # "brief": args.brief,
        # 当前迭代次数初始化为 0。
        "iteration": 0,
        # 从配置中读取允许的最大迭代次数。
        "max_iterations": settings.max_iterations,
        # 消息历史初始化为空列表。
        "messages": [],
    }

    # 组装 LangGraph 运行配置。
    # thread_id 会被 checkpointer 用来区分不同会话。
    config = {"configurable": {"thread_id": args.thread_id}}

    # app.invoke 会从 START 开始执行整张图，直到 END。
    result = app.invoke(initial_state, config=config)

    pprint(
        {
            # 当前运行使用的 thread_id。
            "thread_id": args.thread_id,
            # planner 节点可能产生的大纲。
            "outline": result.get("outline", ""),
            # writer 节点可能产生的草稿。
            "draft": result.get("draft", ""),
            # reviewer 节点可能产生的评审意见。
            "review_notes": result.get("review_notes", ""),
            # finalize 节点给出的最终故事。
            "final_story": result.get("final_story", ""),
            # supervisor 路由原因。
            "routing_rationale": result.get("routing_rationale", ""),
        }
    )


if __name__ == "__main__":
    # 只有直接运行当前模块时，才会执行 main。
    main()
