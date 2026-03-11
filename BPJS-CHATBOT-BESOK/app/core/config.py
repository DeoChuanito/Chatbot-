from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8')

    app_name: str = 'BPJS Chatbot'
    app_env: str = 'dev'
    app_port: int = 8000

    ollama_base_url: str = 'http://localhost:11434'
    ollama_chat_model: str = 'qwen2.5:1.5b-instruct'
    ollama_embed_model: str = 'nomic-embed-text'

    qdrant_url: str = 'local'
    qdrant_path: str = './.qdrant'
    qdrant_collection: str = 'bpjs_faq'

    postgres_url: str = 'sqlite:///./bpjs_chatbot.db'
    redis_url: str = 'redis://localhost:6379/0'
    top_k: int = 5
    min_score: float = 0.72


settings = Settings()
