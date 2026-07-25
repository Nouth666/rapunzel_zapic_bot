#!/bin/bash
# Одна команда для запуска бота: ./start.sh
# Скрипт сам создаёт виртуальное окружение, ставит зависимости и запускает бота.

set -e
cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
    echo "Создаю виртуальное окружение..."
    python3 -m venv venv
fi

source venv/bin/activate

echo "Устанавливаю/обновляю зависимости..."
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

if [ ! -f ".env" ]; then
    echo "Файл .env не найден - создаю из примера .env.example."
    cp .env.example .env
    echo ""
    echo "⚠️  Откройте файл .env и укажите BOT_TOKEN и ADMIN_IDS перед следующим запуском!"
    exit 1
fi

echo "Запускаю бота..."
python bot.py
