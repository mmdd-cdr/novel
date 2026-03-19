from dataclasses import dataclass

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from .config import Settings
from .prompts import WORLD_OPTIMIZER_PROMPT, BUILD_WORLD_PROMPT, WORLD_REVIEWER_PROMPT, PLANNER_PROMPT, REVIEWER_PROMPT, SUPERVISOR_PROMPT, WRITER_PROMPT
from .schemas import RouteDecision
from .tools import example_tool


@dataclass(slots=True)
class NovelCrew:
    """保存图中会用到的各个 agent 和路由模型。"""
    build_world: object
    world_reviewer: object
    world_optimizer: object
    planner: object
    writer: object
    reviewer: object
    supervisor: ChatOpenAI


def build_crew(settings: Settings) -> NovelCrew:
    """构建图运行时依赖的 agent 对象。"""

    model_kwargs = {
        "model": settings.model,
        "temperature": settings.temperature,
        "max_tokens": 8192,
    }
    if settings.base_url:
        model_kwargs["base_url"] = settings.base_url

    model = ChatOpenAI(**model_kwargs)

    # TODO: 把这里的占位 agent 替换成你自己的 specialist 设计。
    build_world = create_agent(
        model=model,
        tools=[],
        system_prompt=BUILD_WORLD_PROMPT,
    )
    world_reviewer = create_agent(
        model=model,
        tools=[],
        system_prompt=WORLD_REVIEWER_PROMPT,
    )
    world_optimizer = create_agent(
        model=model,
        tools=[],
        system_prompt=WORLD_OPTIMIZER_PROMPT,
    )
    planner = create_agent(
        model=model,
        tools=[example_tool],
        system_prompt=PLANNER_PROMPT,
    )
    writer = create_agent(
        model=model,
        tools=[example_tool],
        system_prompt=WRITER_PROMPT,
    )
    reviewer = create_agent(
        model=model,
        tools=[example_tool],
        system_prompt=REVIEWER_PROMPT,
    )
    supervisor = model.with_structured_output(RouteDecision)

    return NovelCrew(
        planner=planner,
        writer=writer,
        reviewer=reviewer,
        supervisor=supervisor,
        build_world=build_world,
        world_reviewer=world_reviewer,
        world_optimizer=world_optimizer
    )
