FROM python:3.13-slim
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 CBB_HOME=/data
WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
RUN pip install ".[web]"
# One worker: the hourly job runs in-process.
CMD ["sh", "-c", "exec uvicorn cbb.web.app:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
