FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml ./
COPY middleware/agent-orchestration/src ./middleware/agent-orchestration/src
RUN pip install --no-cache-dir fastapi uvicorn pydantic openai

ENV PYTHONPATH=/app/middleware/agent-orchestration/src
EXPOSE 8067
CMD ["uvicorn", "agent_orchestration.main:app", "--host", "0.0.0.0", "--port", "8067"]
