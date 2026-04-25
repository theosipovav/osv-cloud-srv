# Server Monitoring API

FastAPI сервис для мониторинга домашнего сервера с авторизацией через JWT токены.

## Функционал

1. **Авторизация**
   - Вход по логину и паролю (возвращает JWT token)
   - Регистрация первого пользователя (если пользователей нет в БД)
   - Выход из системы

2. **Мониторинг ресурсов ОС**
   - Информация о CPU (ядра, load average)
   - Информация о RAM (использование памяти)
   - Информация о диске (свободное место)
   - Uptime сервера

3. **Docker контейнеры**
   - Список запущенных контейнеров
   - Логи конкретных контейнеров
   - Список Docker образов

4. **Журналы логов**
   - Системные логи (journalctl)
   - Только ошибки
   - Логи аутентификации (auth.log/syslog)
   - Логи Docker контейнеров

5. **Управление пунктами меню**
   - Добавление новых пунктов меню (кнопок-ссылок на подразделы)
   - Удаление пунктов меню
   - Редактирование пунктов меню
   - Получение списка всех пунктов меню
   - Переключение активности пунктов меню
   
   Каждый пункт меню содержит:
   - Название иконки Lucide (обязательно)
   - Заголовок кнопки (обязательно)
   - Описание кнопки (опционально)
   - Очередность отображения (обязательно)
   - Ссылка на подраздел (обязательно)

## Установка

### 1. Создание базы данных MySQL

```sql
CREATE DATABASE server_monitoring CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'server_admin'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON server_monitoring.* TO 'server_admin'@'localhost';
FLUSH PRIVILEGES;
```

### 2. Настройка переменных окружения

Скопируйте `.env.example` в `.env` и настройте параметры:

```bash
cp .env.example .env
```

Отредактируйте `.env`:
- `SECRET_KEY` - секретный ключ для JWT (измените на случайную строку)
- `MYSQL_USER`, `MYSQL_PASSWORD` - учетные данные MySQL

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Запуск сервиса

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## API Endpoints

### Авторизация

| Метод | Endpoint | Описание |
|-------|----------|----------|
| POST | `/auth/register` | Регистрация нового пользователя |
| POST | `/auth/login` | Вход (получение JWT token) |
| POST | `/auth/logout` | Выход |

### Система

| Метод | Endpoint | Описание |
|-------|----------|----------|
| GET | `/system/resources` | Информация о ресурсах ОС |

### Docker

| Метод | Endpoint | Описание |
|-------|----------|----------|
| GET | `/docker/containers` | Список запущенных контейнеров |
| GET | `/docker/containers/{id}/logs` | Логи контейнера |
| GET | `/docker/images` | Список образов |

### Логи

| Метод | Endpoint | Описание |
|-------|----------|----------|
| GET | `/logs/system` | Системные логи |
| GET | `/logs/system/errors` | Только ошибки |
| GET | `/logs/docker/{name}` | Логи Docker контейнера |
| GET | `/logs/auth` | Логи аутентификации |

### Пункты меню (требуется авторизация для создания/удаления)

| Метод | Endpoint | Описание |
|-------|----------|----------|
| GET | `/menu` | Список активных пунктов меню (отсортировано по очередности) |
| GET | `/menu/all` | Все пункты меню (включая неактивные) |
| POST | `/menu` | Добавить новый пункт меню |
| GET | `/menu/{id}` | Получить пункт меню по ID |
| PUT | `/menu/{id}` | Обновить пункт меню |
| DELETE | `/menu/{id}` | Удалить пункт меню |
| PATCH | `/menu/{id}/toggle` | Переключить статус активности пункта меню

## Использование

### 1. Регистрация первого пользователя

```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "secure_password"}'
```

### 2. Вход и получение токена

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "secure_password"}'
```

Ответ:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. Запрос к защищенному endpoint

```bash
curl -X GET "http://localhost:8000/system/resources" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 4. Добавление пункта меню

Пример добавления кнопки для перехода на Jellyfin:

```bash
curl -X POST "http://localhost:8000/menu" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{
    "icon": "film",
    "title": "Jellyfin",
    "description": "Медиасервер для фильмов и сериалов",
    "order": 1,
    "url": "https://jellyfin.osvcloud.ru"
  }'
```

Пример добавления кнопки для Git-сервиса:

```bash
curl -X POST "http://localhost:8000/menu" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{
    "icon": "git-branch",
    "title": "Git",
    "description": "Репозиторий кода",
    "order": 2,
    "url": "https://git.osvcloud.ru"
  }'
```

### 5. Получение списка пунктов меню

```bash
curl -X GET "http://localhost:8000/menu"
```

Ответ:
```json
[
  {
    "id": 1,
    "icon": "film",
    "title": "Jellyfin",
    "description": "Медиасервер для фильмов и сериалов",
    "order": 1,
    "url": "https://jellyfin.osvcloud.ru",
    "is_active": true
  },
  {
    "id": 2,
    "icon": "git-branch",
    "title": "Git",
    "description": "Репозиторий кода",
    "order": 2,
    "url": "https://git.osvcloud.ru",
    "is_active": true
  }
]
```

### 6. Удаление пункта меню

```bash
curl -X DELETE "http://localhost:8000/menu/1" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## Документация API

После запуска сервиса откройте в браузере:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Требования к системе

- Python 3.10+
- MySQL 8.0+
- Docker (опционально, для функционала Docker)
- Debian 13 (для полного функционала мониторинга)

## Безопасность

⚠️ **Важно**: 
- Измените `SECRET_KEY` в production
- Используйте HTTPS в production
- Настройте firewall для ограничения доступа
- Регулярно обновляйте зависимости
