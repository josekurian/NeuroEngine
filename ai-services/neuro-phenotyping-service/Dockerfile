FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml README.md ./
COPY ai-services ./ai-services
COPY gateway ./gateway
COPY middleware ./middleware

RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -e .

EXPOSE 8059

CMD ["uvicorn", "neuro_phenotyping_service.main:app", "--host", "0.0.0.0", "--port", "8059"]
