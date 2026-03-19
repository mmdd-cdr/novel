# lru_cache 用来缓存函数结果，避免重复创建配置对象。
from functools import lru_cache

# Field 用来给配置字段提供默认值、校验和说明。
from pydantic import Field
# BaseSettings 会自动从环境变量中读取配置。
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """从环境变量中加载的应用配置。"""

    # 这里定义了 BaseSettings 的行为：
    # 1. 默认从 .env 文件中读取
    # 2. 环境变量统一使用 NOVEL_ 前缀
    # 3. 多余字段忽略，不报错
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="NOVEL_",
        extra="ignore",
    )

    # 模型名，例如 gpt-4.1-mini 或 ark-code-latest。
    model: str = Field(
        default="ark-code-latest",
        description="ChatOpenAI 使用的模型名，例如 gpt-4.1-mini 或 ark-code-latest。",
    )
    # OpenAI-compatible 接口的 base_url，可用于自定义网关。
    base_url: str | None = Field(
        default="https://ark.cn-beijing.volces.com/api/coding/v3",
        description="OpenAI-compatible 接口的可选 base_url。",
    )
    # 模型温度，控制输出的发散程度。
    temperature: float = Field(default=0.2, ge=0.0, le=1.0)
    # 最大迭代次数，用于限制工作流循环次数。
    max_iterations: int = Field(default=2, ge=1, le=10)
    # 是否启用 LangGraph 的内存 checkpointer。
    enable_memory: bool = True

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """返回缓存后的配置对象，供 CLI 和应用入口复用。"""

    # 创建 Settings 对象时，会自动读取 .env 和系统环境变量。
    settings = Settings()
    # 返回配置对象；因为有 lru_cache，多次调用会复用同一个实例。
    return settings
