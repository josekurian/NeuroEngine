from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    model: str
    messages: list[ChatMessage]
    temperature: float = Field(default=0.2, ge=0.0, le=2.0)


class StructuredRequest(ChatRequest):
    schema_name: str
    schema: dict[str, Any]


class AIProvider(ABC):
    provider_name: str

    @abstractmethod
    async def chat(self, request: ChatRequest) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def structured_output(self, request: StructuredRequest) -> dict[str, Any]:
        raise NotImplementedError

    async def multimodal(self, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError("multimodal is not implemented for this provider")

    async def embeddings(self, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError("embeddings is not implemented for this provider")

    async def speech_to_text(self, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError("speech_to_text is not implemented for this provider")
