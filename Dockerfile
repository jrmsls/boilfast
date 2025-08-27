FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1         PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml ./
RUN pip install --no-cache-dir poetry && poetry config virtualenvs.create false
RUN poetry install --no-root --no-interaction --no-ansi

COPY src/ ./src/
ENV PYTHONPATH=/app/src

EXPOSE 8000
CMD ["uvicorn", "boilfast.main:app", "--host", "0.0.0.0", "--port", "8000"]
