FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY middleware/tuning-registry/src ./middleware/tuning-registry/src

RUN pip install --no-cache-dir fastapi uvicorn pydantic

ENV PYTHONPATH=/app/middleware/tuning-registry/src
EXPOSE 8069
CMD ["uvicorn", "tuning_registry.main:app", "--host", "0.0.0.0", "--port", "8069"]
