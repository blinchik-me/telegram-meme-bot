import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
    AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
    S3_BUCKET_NAME = os.getenv('S3_BUCKET_NAME')
    ADMIN_CHAT_ID = os.getenv('ADMIN_CHAT_ID')
    S3_ENDPOINT_URL = os.getenv('S3_ENDPOINT_URL', 'https://s3.ru1.storage.beget.cloud')
    
    # Время отправки ежедневных мемов (в UTC)
    DAILY_SEND_TIME = "09:00"

    # Файл для хранения истории отправленных мемов
    SENT_MEMES_FILE = "sent_memes.json"

