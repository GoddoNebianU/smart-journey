from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SILICONFLOW_API_KEY: str = "sk-xxx"
    DATABASE_URL: str = "sqlite+aiosqlite:///./smart_journey.db"

    SILICONFLOW_BASE_URL: str = "https://api.siliconflow.cn/v1"
    LLM_MODEL: str = "deepseek-ai/DeepSeek-V4-Flash"
    EMBEDDING_MODEL: str = "Qwen/Qwen3-Embedding-0.6B"

    ASR_MODEL: str = "iic/SenseVoiceSmall"
    TTS_DEFAULT_VOICE: str = "zh-CN-XiaoxiaoNeural"

    PORT: int = 8321

    AVATAR_ENABLED: bool = True
    AVATAR_IMAGE_PATH: str = "data/avatar.jpg"

    VECTOR_STORE_PATH: str = "data/vector_store"
    DATA_RAW_PATH: str = "data/raw"
    DATA_PROCESSED_PATH: str = "data/processed"


settings = Settings()
