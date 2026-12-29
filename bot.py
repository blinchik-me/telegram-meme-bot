import logging
from telegram import Update, InputMediaPhoto
from telegram.ext import Application, CommandHandler, ContextTypes
from s3_client import S3MemeClient
from sent_memes_manager import SentMemesManager
from config import Config
import asyncio

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class MemeBot:
    def __init__(self):
        # Инициализируем менеджер отправленных мемов
        self.sent_memes_manager = SentMemesManager()
        
        # Передаем менеджер в S3 клиент
        self.s3_client = S3MemeClient(self.sent_memes_manager)
        
        # Создаем application с увеличенными таймаутами
        self.application = Application.builder() \
            .token(Config.TELEGRAM_BOT_TOKEN) \
            .connect_timeout(30.0) \
            .read_timeout(60.0) \
            .write_timeout(60.0) \
            .pool_timeout(30.0) \
            .build()
        
        self.setup_handlers()
    
    def setup_handlers(self):
        """Настройка обработчиков команд"""
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("memes", self.send_memes))
        self.application.add_handler(CommandHandler("stats", self.stats))
        self.application.add_handler(CommandHandler("reset", self.reset_history))
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        welcome_text = """
🤖 Добро пожаловать в Meme Bot!

Команды:
/memes - Получить 3 случайных мема (не повторяются!)
/stats - Статистика мемов
/help - Помощь

Бот автоматически присылает мемы каждый день!
📝 Бот запоминает отправленные мемы и не повторяет их!
        """
        await update.message.reply_text(welcome_text)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /help"""
        help_text = """
📖 Помощь по боту:

/memes - Получить 3 случайных мема которые еще не отправлялись
/stats - Показать статистику мемов
/reset - Сбросить историю отправленных мемов (только для админа)
/help - Эта справка

🎯 Особенности:
- Бот не повторяет отправленные мемы
- Когда все мемы будут отправлены, бот сообщит об этом
- История хранится локально на сервере
        """
        await update.message.reply_text(help_text)
    
    async def send_memes(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Отправить 3 случайных мема которые еще не отправлялись"""
        chat_id = update.effective_chat.id
        
        await update.message.reply_text("🎲 Ищу новые мемы в хранилище...")
        
        # Получаем непосланные мемы
        meme_keys = self.s3_client.get_random_unsent_memes(3)
        
        if not meme_keys:
            total_memes = len(self.s3_client.list_meme_files())
            sent_count = self.sent_memes_manager.get_sent_count()
            
            message = f"""
😔 Все мемы уже были отправлены!

📊 Статистика:
• Всего мемов в хранилище: {total_memes}
• Отправлено мемов: {sent_count}

Используйте /reset чтобы сбросить историю (только для админа)
"""
            await update.message.reply_text(message)
            return
        
        sent_count = 0
        failed_count = 0
        failed_memes = []
        
        for meme_key in meme_keys:
            meme_url = self.s3_client.get_meme_url(meme_key)
            if meme_url:
                try:
                    await context.bot.send_photo(
                        chat_id=chat_id,
                        photo=meme_url,
                        read_timeout=30,
                        write_timeout=30
                    )
                    sent_count += 1
                    logger.info(f"✅ Отправлен мем: {meme_key}")
                    
                    # Небольшая пауза между отправками
                    await asyncio.sleep(1)
                    
                except Exception as e:
                    failed_count += 1
                    failed_memes.append(meme_key)
                    logger.error(f"❌ Ошибка отправки мема {meme_key}: {e}")
            else:
                failed_count += 1
                failed_memes.append(meme_key)
                logger.error(f"❌ Не удалось получить URL для мема: {meme_key}")
        
        # Отправляем итоговое сообщение
        if sent_count > 0:
            total_memes = len(self.s3_client.list_meme_files())
            remaining = total_memes - self.sent_memes_manager.get_sent_count()
            
            result_message = f"✅ Отправлено {sent_count} из {len(meme_keys)} мемов!"
            if remaining >= 0:
                result_message += f"\n📊 Осталось непосланных: {remaining}"
            
            if failed_count > 0:
                result_message += f"\n⚠️ Не удалось отправить {failed_count} мем(ов)"
                # Показываем только первые 2-3 неудачных мема
                failed_names = [name.split('/')[-1][:30] for name in failed_memes[:3]]
                if failed_names:
                    result_message += f"\n❌ Проблемные: {', '.join(failed_names)}"
            
            await update.message.reply_text(result_message)
        else:
            # Ни одного мема не отправлено
            await update.message.reply_text(
                f"❌ Не удалось отправить ни одного мема из {len(meme_keys)}.\n"
                f"Попробуйте позже или используйте /reset для сброса истории."
            )
    
    async def stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать статистику мемов"""
        all_memes = self.s3_client.list_meme_files()
        total_memes = len(all_memes)
        sent_count = self.sent_memes_manager.get_sent_count()
        remaining = max(0, total_memes - sent_count)
        
        stats_text = f"""
📊 Статистика мемов:

Всего мемов в хранилище: {total_memes}
Уже отправлено: {sent_count}
Осталось непосланных: {remaining}

Используйте /memes чтобы получить новые мемы!
        """
        await update.message.reply_text(stats_text)
    
    async def reset_history(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Сбросить историю отправленных мемов (только для админа)"""
        chat_id = update.effective_chat.id
        
        # Проверяем что команду вызывает админ
        if str(chat_id) != Config.ADMIN_CHAT_ID:
            await update.message.reply_text("❌ Эта команда только для администратора!")
            return
        
        self.sent_memes_manager.reset_history()
        await update.message.reply_text("✅ История отправленных мемов сброшена!")
    
    async def send_daily_memes(self):
        """Отправка ежедневных мемов"""
        logger.info("🕒 Starting daily memes sending process...")
        
        chat_id = Config.ADMIN_CHAT_ID
        
        if not chat_id:
            logger.error("❌ ADMIN_CHAT_ID not set in config!")
            return
        
        logger.info(f"📨 Preparing to send daily memes to chat: {chat_id}")
        
        meme_keys = self.s3_client.get_random_unsent_memes(3)
        logger.info(f"📦 Found {len(meme_keys)} unsent memes for daily sending")
        
        if not meme_keys:
            total_memes = len(self.s3_client.list_meme_files())
            sent_count = self.sent_memes_manager.get_sent_count()
            
            logger.warning(f"📭 No unsent memes available. Total: {total_memes}, Sent: {sent_count}")
            
            try:
                await self.application.bot.send_message(
                    chat_id=chat_id,
                    text=f"📅 Все мемы уже отправлены! Всего: {total_memes}"
                )
            except Exception as e:
                logger.error(f"❌ Failed to send notification: {e}")
            return
        
        sent_count = 0
        failed_count = 0
        failed_memes = []
        
        for i, meme_key in enumerate(meme_keys):
            logger.info(f"🖼️ Processing meme {i+1}/{len(meme_keys)}: {meme_key}")
            
            meme_url = self.s3_client.get_meme_url(meme_key)
            if not meme_url:
                failed_count += 1
                failed_memes.append(meme_key)
                logger.error(f"❌ Failed to get URL for {meme_key}")
                continue
            
            # Пробуем отправить с повторными попытками
            max_retries = 2
            sent = False
            
            for attempt in range(max_retries):
                try:
                    logger.info(f"📤 Sending meme {meme_key}... (попытка {attempt + 1}/{max_retries})")
                    
                    await self.application.bot.send_photo(
                        chat_id=chat_id,
                        photo=meme_url,
                        read_timeout=45,
                        write_timeout=45,
                        connect_timeout=30
                    )
                    
                    sent_count += 1
                    sent = True
                    logger.info(f"✅ Meme {i+1} sent successfully")
                    
                    # Пауза между отправками
                    await asyncio.sleep(2)
                    break
                    
                except Exception as e:
                    if attempt == max_retries - 1:
                        failed_count += 1
                        failed_memes.append(meme_key)
                        logger.error(f"❌ Failed to send {meme_key} after {max_retries} attempts: {e}")
                    else:
                        logger.warning(f"⚠️ Attempt {attempt + 1} failed: {e}. Retrying...")
                        await asyncio.sleep(3)
        
        # Отправляем итоговое сообщение
        try:
            if sent_count > 0:
                total_memes = len(self.s3_client.list_meme_files())
                remaining = total_memes - self.sent_memes_manager.get_sent_count()
                
                message = f"📅 Отправлено {sent_count} из {len(meme_keys)} ежедневных мемов\nОсталось: {remaining}"
                
                if failed_count > 0:
                    message += f"\n⚠️ Не удалось: {failed_count} мем(ов)"
                    if failed_memes:
                        failed_names = [name.split()[1] if ' ' in name else name[:30] for name in failed_memes[:2]]
                        message += f"\n❌ {', '.join(failed_names)}"
                
                await self.application.bot.send_message(
                    chat_id=chat_id,
                    text=message
                )
                logger.info(f"✅ Daily summary: {sent_count} sent, {failed_count} failed")
            else:
                await self.application.bot.send_message(
                    chat_id=chat_id,
                    text=f"❌ Не удалось отправить ни одного из {len(meme_keys)} ежедневных мемов"
                )
                logger.error("❌ Failed to send any daily memes")
                
        except Exception as e:
            logger.error(f"❌ Failed to send daily summary: {e}")
        
        logger.info(f"📊 Daily sending completed: {sent_count} sent, {failed_count} failed")
    
    def run(self):
        """Запуск бота"""
        logger.info("Starting Meme Bot...")
        self.application.run_polling()