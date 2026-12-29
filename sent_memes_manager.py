import json
import logging
from datetime import datetime, timedelta
from config import Config

logger = logging.getLogger(__name__)

class SentMemesManager:
    def __init__(self):
        self.sent_memes_file = Config.SENT_MEMES_FILE
        self.sent_memes = self._load_sent_memes()
    
    def _load_sent_memes(self):
        """Загрузить историю отправленных мемов из файла"""
        try:
            with open(self.sent_memes_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                logger.info(f"Loaded {len(data)} sent memes from history")
                return set(data)  # Используем set для быстрого поиска
        except FileNotFoundError:
            logger.info("No sent memes history found, starting fresh")
            return set()
        except Exception as e:
            logger.error(f"Error loading sent memes: {e}")
            return set()
    
    def _save_sent_memes(self):
        """Сохранить историю отправленных мемов в файл"""
        try:
            with open(self.sent_memes_file, 'w', encoding='utf-8') as f:
                json.dump(list(self.sent_memes), f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Error saving sent memes: {e}")
    
    def is_meme_sent(self, meme_key):
        """Проверить, был ли мем уже отправлен"""
        return meme_key in self.sent_memes
    
    def mark_meme_sent(self, meme_key):
        """Пометить мем как отправленный"""
        self.sent_memes.add(meme_key)
        self._save_sent_memes()
        logger.debug(f"Marked meme as sent: {meme_key}")
    
    def mark_memes_sent(self, meme_keys):
        """Пометить несколько мемов как отправленные"""
        for meme_key in meme_keys:
            self.sent_memes.add(meme_key)
        self._save_sent_memes()
        logger.info(f"Marked {len(meme_keys)} memes as sent")
    
    def get_unsent_memes(self, all_memes):
        """Получить мемы которые еще не отправлялись"""
        return [meme for meme in all_memes if not self.is_meme_sent(meme)]
    
    def get_sent_count(self):
        """Получить количество отправленных мемов"""
        return len(self.sent_memes)
    
    def reset_history(self):
        """Очистить историю отправленных мемов (для тестирования)"""
        self.sent_memes = set()
        self._save_sent_memes()
        logger.info("Sent memes history reset")
    
    def cleanup_old_entries(self, days=30):
        """Очистить старые записи (если нужно по дате)"""
        # В будущем можно добавить логику очистки по дате
        # Пока просто сохраняем все
        pass
