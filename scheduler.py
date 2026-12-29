from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from telegram.ext import ContextTypes
from bot import MemeBot
from config import Config
import logging
import asyncio

logger = logging.getLogger(__name__)

class MemeScheduler:
    def __init__(self, bot: MemeBot):
        self.bot = bot
        self.scheduler = BackgroundScheduler()
    
    def setup_daily_job(self):
        """Настройка ежедневной отправки мемов"""
        hour, minute = map(int, Config.DAILY_SEND_TIME.split(':'))
        
        job = self.scheduler.add_job(
            self.send_daily_memes_job,
            trigger=CronTrigger(hour=hour, minute=minute),
            id='daily_memes',
            name='Send daily memes',
            replace_existing=True
        )
        
        logger.info(f"📅 Daily meme job scheduled for {Config.DAILY_SEND_TIME} UTC")
        return job
    
    def send_daily_memes_job(self):
        """Задача для отправки ежедневных мемов (синхронная обертка)"""
        logger.info("🕒 SCHEDULER TRIGGERED - Starting daily memes job")
        
        # Создаем новое событийное loop для асинхронного вызова
        try:
            # Используем get_event_loop вместо new_event_loop для существующего loop
            try:
                loop = asyncio.get_event_loop()
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
            
            # Запускаем асинхронную функцию и ждем полного завершения
            if loop.is_running():
                # Если loop уже запущен, используем create_task
                asyncio.create_task(self._async_daily_memes_job())
            else:
                # Если loop не запущен, запускаем его
                loop.run_until_complete(self._async_daily_memes_job())
            
            logger.info("✅ DAILY MEMES JOB COMPLETED")
        except Exception as e:
            logger.error(f"❌ DAILY MEMES JOB FAILED: {e}")
    
    async def _async_daily_memes_job(self):
        """Асинхронная часть задачи для отправки ежедневных мемов"""
        try:
            await self.bot.send_daily_memes()
        except Exception as e:
            logger.error(f"❌ Async daily job failed: {e}")
            raise
    
    def start(self):
        """Запуск планировщика"""
        self.setup_daily_job()
        self.scheduler.start()
        logger.info("🚀 Scheduler started successfully")
    
    def shutdown(self):
        """Остановка планировщика"""
        self.scheduler.shutdown()
        logger.info("🛑 Scheduler stopped")
