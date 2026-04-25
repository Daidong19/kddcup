FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml README.md README.zh.md /app/
COPY src /app/src
COPY configs /app/configs
COPY main.py /app/main.py
COPY entrypoint.sh /app/entrypoint.sh

RUN pip install --no-cache-dir .
RUN chmod +x /app/entrypoint.sh

ENTRYPOINT ["/app/entrypoint.sh"]
