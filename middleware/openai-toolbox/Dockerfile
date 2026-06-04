FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY middleware/openai-toolbox/src ./middleware/openai-toolbox/src

RUN pip install --no-cache-dir fastapi uvicorn pydantic

ENV PYTHONPATH=/app/middleware/openai-toolbox/src
EXPOSE 8068
CMD ["uvicorn", "openai_toolbox.main:app", "--host", "0.0.0.0", "--port", "8068"]
