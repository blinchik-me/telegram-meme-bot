# Telegram Meme Bot

Telegram-бот отправляет мемы из S3-совместимого хранилища. По команде выдаёт несколько ещё не показанных изображений и раз в день запускает рассылку по расписанию. История отправок хранится локально, чтобы одно и то же изображение не уходило повторно, пока в бакете есть новые файлы.

Стек: Python, python-telegram-bot, boto3, APScheduler.

## Команды

| Команда | Назначение |
| --- | --- |
| `/start` | приветствие и список команд |
| `/help` | справка |
| `/memes` | три случайных мема без повторов |
| `/stats` | статистика по хранилищу и истории |
| `/reset` | сброс истории отправок, только для администратора |

## Конфигурация

Скопируйте `.env.example` в `.env` и заполните переменные:

- `TELEGRAM_BOT_TOKEN` — токен бота
- `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION` — доступ к хранилищу
- `S3_BUCKET_NAME` — имя бакета
- `S3_ENDPOINT_URL` — endpoint S3
- `ADMIN_CHAT_ID` — чат для ежедневной рассылки и административных команд

Файл `.env` в репозиторий не входит.

## Запуск

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python main.py
```

## Модули

- `bot.py` — обработчики команд и отправка изображений
- `s3_client.py` — чтение списка файлов из бакета
- `sent_memes_manager.py` — учёт уже отправленных мемов
- `scheduler.py` — ежедневная задача по расписанию
- `config.py` — чтение настроек из окружения

Связанный аккаунт: [github.com/EZharavin](https://github.com/EZharavin).
