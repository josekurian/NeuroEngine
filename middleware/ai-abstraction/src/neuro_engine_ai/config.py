from pydantic_settings import BaseSettings, SettingsConfigDict


class AISettings(BaseSettings):
    openai_api_key: str | None = None
    azure_openai_api_key: str | None = None
    azure_openai_endpoint: str | None = None
    azure_openai_api_version: str = "2024-10-21"
    azure_openai_deployment: str = "gpt-5"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
