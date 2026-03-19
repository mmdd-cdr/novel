# 架构说明

## 1. 设计目标

这是一个学习型空脚手架，不是成品。

重点是先理解多 agent 应用通常要拆成哪些层：

- 配置层
- agent 定义层
- graph 编排层
- node 实现层
- routing 层
- 状态层
- tool 层
- 入口层

## 2. 技术选型

### LangChain v1

用于：

- 标准化模型接入
- 构建 specialist agents
- 统一 tool 接口
- 后续对接结构化输出、中间件、可观测性

### LangGraph v1

用于：

- 显式编排多 agent 工作流
- 用共享 state 传递原始数据
- 用路由节点实现动态跳转
- 为后续持久化、人工介入、断点恢复留扩展位

## 3. 建议图结构

```mermaid
flowchart TD
    A["START"] --> B["supervisor"]
    B -->|"planner"| C["planner"]
    B -->|"writer"| D["writer"]
    B -->|"reviewer"| E["reviewer"]
    B -->|"finalize"| F["finalize"]
    C --> B
    D --> B
    E --> B
    F --> G["END"]
```

这个图只是建议，不是已经完全实现的业务流。

推荐对应到文件职责：

- `graph.py`：装配整张图
- `nodes.py`：实现各个节点
- `routing.py`：实现条件边判断

## 4. 状态设计

状态里建议只保存“可复用原始数据”，不保存已经和某个 prompt 强绑定的长字符串。

核心字段：

- `brief`: 用户创作需求
- `outline`: 大纲
- `draft`: 当前草稿
- `review_notes`: 审阅意见
- `final_story`: 最终故事
- `iteration`: 当前修订轮次
- `max_iterations`: 最大修订轮次
- `messages`: 运行轨迹消息

这样做的好处：

- planner、writer、reviewer 可以用同一份原始状态做不同格式化
- 调试时更容易看到每一步真实输入输出
- 后续切 prompt 不会破坏状态兼容性

## 5. 为什么建议不要一开始就写成单一大 agent

单一 agent 的问题通常是：

- prompt 职责混杂
- 调试困难
- 很难插入人工审批或额外约束
- 业务复杂后容易退化成“黑盒”

推荐拆成 specialist + graph orchestration：

- `planner` 只负责结构
- `writer` 只负责创作
- `reviewer` 只负责找问题
- `supervisor` 只负责下一步调度

## 6. 你学习时可以优先关注什么

### 第一步

先把 graph 跑通，不追求复杂能力。

### 第二步

再考虑 prompt、tool、状态设计是否合理。

### 第三步

最后再考虑持久化、可观测性、API 化。

## 7. 生产化建议

### 持久化

开发环境可以使用内存 checkpointer；生产建议换成持久化存储，例如 PostgreSQL。

### 可观测性

建议接入 LangSmith：

- 看每个节点的输入输出
- 看路由是否稳定
- 分析 token 成本和失败点

### 更强的多 agent 形态

如果要做更复杂的“协同写作系统”，下一步通常是：

1. 拆出 `world_builder`
2. 拆出 `character_designer`
3. 拆出 `continuity_reviewer`
4. 拆出 `style_reviewer`
5. 引入向量检索保存设定与章节记忆

### API 化

建议在这个骨架之上加一层 FastAPI：

- `POST /runs` 创建任务
- `GET /runs/{thread_id}` 查看状态
- `POST /runs/{thread_id}/resume` 人工介入后恢复执行

## 8. 推荐演进路线

1. 先把这个脚手架跑通
2. 把 `tools.py` 换成你的业务工具
3. 把 `supervisor` 规则和 prompt 贴近你的创作流程
4. 接持久化记忆和 LangSmith
5. 最后再上 Web/API 界面
