# LangChain + LangGraph 多 Agent 空脚手架

这是一个面向学习的“空骨架”项目。

目标是先把多 agent 应用最核心的工程结构留好，但不替你写完整业务逻辑。你可以在这个基础上自己补：

- agent 的 prompt
- tool
- graph 路由逻辑
- 状态字段
- CLI 或 API 接入方式

当前版本刻意保持“半成品”：

- 目录结构完整
- 配置方式完整
- 模块边界已经拆开
- 核心函数保留了注释和 TODO
- 默认不会直接帮你完成整套小说工作流

这样更适合学习 LangChain 和 LangGraph 的职责划分。

## 目录结构

```text
.
├─ docs/
│  └─ architecture.md
├─ src/
│  └─ novel_agents/
│     ├─ agents.py      # agent 构建占位
│     ├─ cli.py         # 命令行入口
│     ├─ config.py      # 环境变量配置
│     ├─ graph.py       # 只负责装配 graph
│     ├─ nodes.py       # 节点实现
│     ├─ prompts.py     # prompt 占位
│     ├─ routing.py     # 条件边/路由逻辑
│     ├─ schemas.py     # 结构化输出 schema
│     ├─ state.py       # graph state
│     └─ tools.py       # tool 占位
├─ tests/
│  └─ test_scaffold.py
├─ .env.example
├─ pyproject.toml
└─ README.md
```

## 快速开始

### 1. 安装依赖

推荐使用 `uv`：

```bash
uv venv
uv pip install -e .[dev]
```

或使用 `pip`：

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .[dev]
```

### 2. 配置环境变量

```bash
copy .env.example .env
```

至少填写：

```bash
OPENAI_API_KEY=...
NOVEL_MODEL=openai:gpt-4.1-mini
```

如果你要换成别的 provider，可以把 `NOVEL_MODEL` 改成 LangChain 统一模型字符串，例如：

- `anthropic:claude-sonnet-4-5`
- `openai:gpt-4.1-mini`
- `google_genai:gemini-2.5-pro`

前提是你同时安装对应 provider 包并配置其 API Key。

### 3. 运行脚手架

```bash
novel-agents --brief "写一个蒸汽朋克悬疑短篇，主角是失忆的机械修表师。"
```

或：

```bash
python -m novel_agents.cli --brief "写一个带克苏鲁色彩的海上冒险故事。"
```

当前默认输出的是脚手架状态，而不是完整成品内容。

## 建议练习顺序

1. 先补 `prompts.py`
2. 再补 `tools.py`
3. 再实现 `agents.py`
4. 最后完善 `nodes.py` 和 `routing.py`

## 你可以优先实现的内容

- `supervisor` 路由规则
- `planner / writer / reviewer` 三个 agent
- 一到两个简单 tool
- 一个最小可运行的 graph 闭环

## 后续我可以帮你的方式

等你自己写完后，我可以继续做三类事情：

1. 帮你做代码 review
2. 给你提结构和工程化优化建议
3. 帮你把脚手架升级成可运行版本

## 运行测试

```bash
pytest
```

## 文档

设计说明见：

- [docs/architecture.md](./docs/architecture.md)
