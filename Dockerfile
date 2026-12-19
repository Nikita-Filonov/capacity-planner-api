FROM python:3.12-slim AS builder

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN useradd --uid 10001 --create-home app
COPY --from=builder /install /usr/local

COPY alembic.ini config.py main.py ./
COPY apps ./apps
COPY libs ./libs
COPY migrations ./migrations
COPY services ./services
COPY static ./static

USER app
EXPOSE 13000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "13000"]
