# Используем официальный образ Python
FROM python:3.13-alpine

# Установка переменных окружения
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Установка uv
RUN pip install uv

# Установка рабочей директории
WORKDIR /app

# Копируем только файлы зависимостей для лучшего кэширования
COPY pyproject.toml uv.lock* ./
RUN uv pip install --system --no-cache-dir .

# Копируем остальные файлы
COPY . .

# Создание пользователя для безопасности
RUN adduser --disabled-password --gecos '' appuser && \
    chown -R appuser:appuser /app
USER appuser

# Открываем порт
EXPOSE 8080

# Команда запуска приложения
CMD ["python", "server.py"]