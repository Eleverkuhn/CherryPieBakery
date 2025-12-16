FROM python:3.13.11-slim

ENV POETRY_VERSION=2.1.4 \
    POETRY_VIRTUAL_ENV_CREATE=false \
    POETRY_NO_INTERACTION=1
RUN pip install "poetry==$POETRY_VERSION"

WORKDIR /app
COPY pyproject.toml poetry.lock .

RUN poetry config virtualenvs.create false \
  && poetry install --only main --no-interaction --no-ansi

COPY src ./src

EXPOSE 8000
