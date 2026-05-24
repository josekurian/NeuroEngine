from openai import AsyncAzureOpenAI

from neuro_engine_ai.providers.base import AIProvider, ChatRequest, StructuredRequest


class AzureOpenAIProvider(AIProvider):
    provider_name = "azure-openai"

    def __init__(self, api_key: str, endpoint: str, api_version: str) -> None:
        self._client = AsyncAzureOpenAI(
            api_key=api_key,
            azure_endpoint=endpoint,
            api_version=api_version,
        )

    async def chat(self, request: ChatRequest) -> dict:
        response = await self._client.responses.create(
            model=request.model,
            input=[message.model_dump() for message in request.messages],
            temperature=request.temperature,
        )
        return response.model_dump()

    async def structured_output(self, request: StructuredRequest) -> dict:
        response = await self._client.responses.create(
            model=request.model,
            input=[message.model_dump() for message in request.messages],
            text={
                "format": {
                    "type": "json_schema",
                    "name": request.schema_name,
                    "schema": request.schema,
                }
            },
            temperature=request.temperature,
        )
        return response.model_dump()
