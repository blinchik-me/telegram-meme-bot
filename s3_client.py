import boto3
import random
import logging
from botocore.exceptions import ClientError
from config import Config

logger = logging.getLogger(__name__)

class S3MemeClient:
    def __init__(self, sent_memes_manager):
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=Config.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=Config.AWS_SECRET_ACCESS_KEY,
            endpoint_url=Config.S3_ENDPOINT_URL,
            region_name=Config.AWS_REGION
        )
        self.bucket_name = Config.S3_BUCKET_NAME
        self.sent_memes_manager = sent_memes_manager
    
    def list_meme_files(self, limit=1000):
        """Получить список всех файлов мемов из S3"""
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                MaxKeys=limit
            )
            
            if 'Contents' not in response:
                return []
            
            # Фильтруем только изображения
            image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
            meme_files = [
                obj['Key'] for obj in response['Contents']
                if any(obj['Key'].lower().endswith(ext) for ext in image_extensions)
            ]
            
            logger.info(f"Found {len(meme_files)} meme files in S3")
            return meme_files
        
        except ClientError as e:
            logger.error(f"Error listing S3 objects: {e}")
            return []
    
    def get_random_unsent_memes(self, count=3):
        """Получить случайные мемы которые еще не отправлялись"""
        all_memes = self.list_meme_files()
        
        if not all_memes:
            logger.warning("No memes found in S3 storage")
            return []
        
        # Получаем мемы которые еще не отправлялись
        unsent_memes = self.sent_memes_manager.get_unsent_memes(all_memes)
        
        if not unsent_memes:
            logger.warning("All memes have been sent already!")
            return []
        
        logger.info(f"Found {len(unsent_memes)} unsent memes out of {len(all_memes)} total")
        
        # Если непосланных мемов меньше чем нужно, берем все что есть
        if len(unsent_memes) <= count:
            selected_memes = unsent_memes
        else:
            selected_memes = random.sample(unsent_memes, count)
        
        # Помечаем выбранные мемы как отправленные
        self.sent_memes_manager.mark_memes_sent(selected_memes)
        
        return selected_memes
    
    def get_meme_url(self, meme_key, expires_in=3600):
        """Получить временную ссылку на мем"""
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': meme_key
                },
                ExpiresIn=expires_in
            )
            return url
        except ClientError as e:
            logger.error(f"Error generating presigned URL for {meme_key}: {e}")
            return None
