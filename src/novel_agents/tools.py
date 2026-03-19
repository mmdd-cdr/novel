from langchain.tools import tool


@tool
def example_tool(input_text: str) -> str:
    """最小 tool 占位实现。

    你可以把它替换成自己的领域工具，例如：
    - 检索世界观设定
    - 加载角色档案
    - 校验输出约束
    """

    return f"TODO: 处理输入 -> {input_text}"
