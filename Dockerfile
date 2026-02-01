# Используем официальный Python образ
FROM python:3.13-slim

# Устанавливаем системные зависимости
RUN apt-get update && apt-get install -y \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Устанавливаем uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Копируем конфигурационные файлы
COPY pyproject.toml uv.lock ./

# Устанавливаем зависимости в системный Python
RUN uv pip install --system .

# Копируем исходный код
COPY . .
ENV PYTHONUNBUFFERED=1
# Устанавливаем PYTHONPATH
ENV PYTHONPATH=/app/src:/app

EXPOSE 50051

# Запускаем сервер
CMD ["python", "-m", "src.main"]