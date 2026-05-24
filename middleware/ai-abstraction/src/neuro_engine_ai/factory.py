from neuro_engine_ai.config import AISettings
from neuro_engine_ai.providers.azure_openai_provider import AzureOpenAIProvider
from neuro_engine_ai.providers.base import AIProvider
from neuro_engine_ai.providers.openai_provider import OpenAIProvider


def create_provider(provider: str, settings: AISettings | None = None) -> AIProvider:
    settings = settings or AISettings()

    if provider == "openai":
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required for the openai provider")
        return OpenAIProvider(api_key=settings.openai_api_key)

    if provider == "azure-openai":
        if not settings.azure_openai_api_key or not settings.azure_openai_endpoint:
            raise ValueError("Azure OpenAI settings are incomplete")
        return AzureOpenAIProvider(
            api_key=settings.azure_openai_api_key,
            endpoint=settings.azure_openai_endpoint,
            api_version=settings.azure_openai_api_version,
        )

    raise ValueError(f"Unsupported provider: {provider}")
