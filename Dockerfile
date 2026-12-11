# 34.2 используем образ Python 3.14-slim в соответствии с requires-python в pyproject.toml
FROM python:3.14-slim

# 34.2 отключаем запись .pyc файлов и буферизацию вывода логов
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 34.2 устанавливаем рабочую директорию внутри контейнера
WORKDIR /app

# 34.2 устанавливаем системные библиотеки для компиляции зависимостей и работы с PostgreSQL/Pillow
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 34.2 устанавливаем Poetry и отключаем создание вложенного виртуального окружения внутри контейнера
RUN pip install --no-cache-dir poetry && poetry config virtualenvs.create false

# 34.2 копируем файлы зависимостей и устанавливаем пакеты проекта (без dev-группы)
COPY pyproject.toml poetry.lock ./
RUN poetry install --no-interaction --no-ansi --no-root --without dev

# 34.2 копируем исходный код проекта в контейнер
COPY . .
