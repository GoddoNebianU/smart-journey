from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    siliconflow_api_key: str = ""
    siliconflow_base_url: str = "https://api.siliconflow.cn/v1"

    admin_api_key: str = ""

    cors_origins: str = "http://localhost:5173"

    musetalk_device: str = "cpu"

    data_dir: str = "data"

    llm_model: str = "deepseek-ai/DeepSeek-V3"
    llm_temperature: float = 0.3

    asr_model: str = "FunAudioLLM/SenseVoiceSmall"

    tts_model: str = "FunAudioLLM/CosyVoice2-0.5B"

    embedding_model: str = "BAAI/bge-large-zh-v1.5"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
