"""
Central configuration for DocuMind AI, loaded from environment variables.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "DocuMind AI"
    debug: bool = True

    openai_api_key: str
    llm_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"

    chroma_persist_dir: str = "./data/chroma"
    chroma_collection_name: str = "documind_docs"

    chunk_size: int = 800
    chunk_overlap: int = 120
    retrieval_top_k: int = 4

    mcp_ticket_server_command: str = "python"
    mcp_ticket_server_args: str = "app/mcp_tools/ticket_server.py"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
