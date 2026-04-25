#!/bin/bash

# Скрипт запуска Server Monitoring API

echo "=== Server Monitoring API ==="
echo ""

# Проверка наличия .env файла
if [ ! -f ".env" ]; then
    echo "⚠️  Файл .env не найден. Копируем из .env.example..."
    cp .env.example .env
    echo "❗ Отредактируйте файл .env и укажите ваши параметры MySQL"
    exit 1
fi

# Проверка доступности MySQL
echo "Проверка подключения к MySQL..."
MYSQL_HOST=$(grep MYSQL_HOST .env | cut -d '=' -f2)
MYSQL_PORT=$(grep MYSQL_PORT .env | cut -d '=' -f2)
MYSQL_USER=$(grep MYSQL_USER .env | cut -d '=' -f2)
MYSQL_PASSWORD=$(grep MYSQL_PASSWORD .env | cut -d '=' -f2)
MYSQL_DATABASE=$(grep MYSQL_DATABASE .env | cut -d '=' -f2)

if ! mysql -h "$MYSQL_HOST" -P "$MYSQL_PORT" -u "$MYSQL_USER" -p"$MYSQL_PASSWORD" -e "USE $MYSQL_DATABASE;" 2>/dev/null; then
    echo "❌ Не удалось подключиться к MySQL"
    echo ""
    echo "Убедитесь, что:"
    echo "1. MySQL сервер запущен"
    echo "2. База данных '$MYSQL_DATABASE' существует"
    echo "3. Пользователь '$MYSQL_USER' имеет права доступа"
    echo ""
    echo "SQL команды для создания БД:"
    echo "CREATE DATABASE $MYSQL_DATABASE CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
    echo "CREATE USER '$MYSQL_USER'@'localhost' IDENTIFIED BY '$MYSQL_PASSWORD';"
    echo "GRANT ALL PRIVILEGES ON $MYSQL_DATABASE.* TO '$MYSQL_USER'@'localhost';"
    echo "FLUSH PRIVILEGES;"
    exit 1
fi

echo "✅ MySQL подключен успешно"
echo ""

# Запуск сервиса
echo "🚀 Запуск FastAPI сервиса..."
echo "Откройте http://localhost:8000/docs для просмотра API документации"
echo ""

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
