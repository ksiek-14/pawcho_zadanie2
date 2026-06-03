# syntax=docker/dockerfile:1.7

FROM python:3.12-alpine AS builder

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

WORKDIR /install

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt


FROM python:3.12-alpine

LABEL org.opencontainers.image.authors="Krzysztof Charuk"

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

WORKDIR /app

COPY --from=builder /install /usr/local
COPY app.py .
COPY templates ./templates

EXPOSE 8080

RUN apk add --no-cache curl
HEALTHCHECK --interval=30s --timeout=5s --start-period=3s --retries=3 \
    CMD curl -f http://localhost:8080/ || exit 1

RUN adduser -D -u 1000 appuser
USER appuser

CMD ["python", "app.py"]
