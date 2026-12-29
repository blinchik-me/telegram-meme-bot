import signal
import sys
import logging
from bot import MemeBot
from scheduler import MemeScheduler

logger = logging.getLogger(__name__)

def signal_handler(signum, frame):
    """Обработчик сигналов для graceful shutdown"""
    logger.info("Received shutdown signal")
    sys.exit(0)

def main():
    # Настройка обработчиков сигналов
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Создаем и настраиваем бота
        bot = MemeBot()
        
        # Запускаем планировщик для ежедневной отправки
        scheduler = MemeScheduler(bot)
        scheduler.start()
        
        logger.info("Meme Bot is starting...")
        
        # Запускаем бота
        bot.run()
        
    except Exception as e:
        logger.error(f"Failed to start bot: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
