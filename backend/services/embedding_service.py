import openai
import numpy as np
from typing import List, Optional
import logging
from config import settings

# إعداد التسجيل
logger = logging.getLogger(__name__)

class EmbeddingService:
    def __init__(self):
        """تهيئة خدمة التحويل"""
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """تهيئة عميل OpenAI"""
        try:
            if settings.OPENAI_API_KEY == "your_openai_api_key_here":
                logger.warning("OpenAI API key not configured. Using mock embeddings.")
                self.client = None
                return
                
            openai.api_key = settings.OPENAI_API_KEY
            self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
            logger.info("Successfully initialized OpenAI client")
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI client: {e}")
            self.client = None
    
    def is_available(self) -> bool:
        """التحقق من توفر خدمة التحويل"""
        return self.client is not None
    
    async def generate_embedding(self, text: str, model: str = "text-embedding-3-small") -> List[float]:
        """
        تحويل النص إلى متجه رقمي
        
        Args:
            text: النص المراد تحويله
            model: نموذج التحويل (افتراضي: text-embedding-3-small)
            
        Returns:
            List[float]: المتجه الرقمي للنص
        """
        try:
            if not self.is_available():
                logger.warning("OpenAI client not available. Using mock embedding.")
                return self._generate_mock_embedding(text)
            
            # تحويل النص إلى متجه رقمي
            response = self.client.embeddings.create(
                input=text,
                model=model
            )
            
            embedding = response.data[0].embedding
            logger.info(f"Generated embedding for text: {text[:50]}...")
            return embedding
            
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            # إرجاع متجه وهمي في حالة الخطأ
            return self._generate_mock_embedding(text)
    
    def _generate_mock_embedding(self, text: str) -> List[float]:
        """إنشاء متجه وهمي للنص (للاستخدام في التطوير)"""
        # إنشاء متجه عشوائي ثابت بناءً على النص
        np.random.seed(hash(text) % 2**32)
        embedding = np.random.normal(0, 1, 1536).tolist()
        logger.info(f"Generated mock embedding for text: {text[:50]}...")
        return embedding
    
    async def generate_embeddings_batch(self, texts: List[str], model: str = "text-embedding-3-small") -> List[List[float]]:
        """
        تحويل مجموعة من النصوص إلى متجهات رقمية
        
        Args:
            texts: قائمة النصوص المراد تحويلها
            model: نموذج التحويل
            
        Returns:
            List[List[float]]: قائمة المتجهات الرقمية
        """
        try:
            if not self.is_available():
                logger.warning("OpenAI client not available. Using mock embeddings.")
                return [self._generate_mock_embedding(text) for text in texts]
            
            # تحويل النصوص إلى متجهات رقمية
            response = self.client.embeddings.create(
                input=texts,
                model=model
            )
            
            embeddings = [data.embedding for data in response.data]
            logger.info(f"Generated {len(embeddings)} embeddings for batch")
            return embeddings
            
        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            # إرجاع متجهات وهمية في حالة الخطأ
            return [self._generate_mock_embedding(text) for text in texts]
    
    def calculate_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """
        حساب التشابه بين متجهين رقميين
        
        Args:
            embedding1: المتجه الأول
            embedding2: المتجه الثاني
            
        Returns:
            float: درجة التشابه (0-1)
        """
        try:
            # تحويل إلى numpy arrays
            vec1 = np.array(embedding1)
            vec2 = np.array(embedding2)
            
            # حساب التشابه باستخدام cosine similarity
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            similarity = dot_product / (norm1 * norm2)
            return float(similarity)
            
        except Exception as e:
            logger.error(f"Error calculating similarity: {e}")
            return 0.0

# إنشاء مثيل عام لخدمة التحويل
embedding_service = EmbeddingService()
