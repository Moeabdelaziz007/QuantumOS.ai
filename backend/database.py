from supabase import create_client, Client
from config import settings
import logging

# إعداد التسجيل
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.supabase: Client = None
        self._initialize_connection()
    
    def _initialize_connection(self):
        """تهيئة الاتصال بـ Supabase"""
        try:
            if settings.SUPABASE_URL == "your_supabase_url_here":
                logger.warning("Supabase URL not configured. Using mock database.")
                self.supabase = None
                return
                
            self.supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
            logger.info("Successfully connected to Supabase")
        except Exception as e:
            logger.error(f"Failed to connect to Supabase: {e}")
            self.supabase = None
    
    def is_connected(self) -> bool:
        """التحقق من حالة الاتصال"""
        return self.supabase is not None
    
    def create_identity(self, identity_data: dict):
        """إنشاء هوية جديدة في قاعدة البيانات"""
        if not self.is_connected():
            logger.warning("Database not connected. Using mock storage.")
            return {"id": "mock-id", "created_at": "2024-01-01T00:00:00Z"}
        
        try:
            result = self.supabase.table("identities").insert(identity_data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"Error creating identity: {e}")
            raise
    
    def get_identity(self, identity_id: str):
        """استرجاع هوية محددة"""
        if not self.is_connected():
            logger.warning("Database not connected. Using mock data.")
            return None
        
        try:
            result = self.supabase.table("identities").select("*").eq("id", identity_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"Error getting identity: {e}")
            raise
    
    def get_all_identities(self):
        """استرجاع جميع الهويات"""
        if not self.is_connected():
            logger.warning("Database not connected. Using mock data.")
            return []
        
        try:
            result = self.supabase.table("identities").select("*").execute()
            return result.data if result.data else []
        except Exception as e:
            logger.error(f"Error getting all identities: {e}")
            raise
    
    def store_knowledge(self, knowledge_data: dict):
        """تخزين المعرفة في قاعدة البيانات"""
        if not self.is_connected():
            logger.warning("Database not connected. Using mock storage.")
            return {"id": "mock-knowledge-id"}
        
        try:
            result = self.supabase.table("knowledge_vectors").insert(knowledge_data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"Error storing knowledge: {e}")
            raise
    
    def search_knowledge(self, identity_id: str, query: str = None):
        """البحث في المعرفة"""
        if not self.is_connected():
            logger.warning("Database not connected. Using mock data.")
            return []
        
        try:
            if query:
                result = self.supabase.table("knowledge_vectors").select("*").eq("identity_id", identity_id).ilike("content", f"%{query}%").execute()
            else:
                result = self.supabase.table("knowledge_vectors").select("*").eq("identity_id", identity_id).execute()
            return result.data if result.data else []
        except Exception as e:
            logger.error(f"Error searching knowledge: {e}")
            raise
    
    def store_knowledge_with_embedding(self, identity_id: str, content: str, embedding: list, metadata: dict = None):
        """تخزين المعرفة مع المتجه الرقمي"""
        if not self.is_connected():
            logger.warning("Database not connected. Using mock storage.")
            return {"id": "mock-knowledge-id"}
        
        try:
            knowledge_data = {
                "identity_id": identity_id,
                "content": content,
                "embedding": embedding,
                "metadata": metadata or {}
            }
            
            result = self.supabase.table("knowledge_vectors").insert(knowledge_data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"Error storing knowledge with embedding: {e}")
            raise
    
    def search_knowledge_by_embedding(self, identity_id: str, query_embedding: list, limit: int = 5, threshold: float = 0.7):
        """البحث في المعرفة باستخدام المتجه الرقمي"""
        if not self.is_connected():
            logger.warning("Database not connected. Using mock data.")
            return []
        
        try:
            # استخدام دالة SQL المخصصة للبحث
            result = self.supabase.rpc(
                "search_knowledge",
                {
                    "p_identity_id": identity_id,
                    "p_query_embedding": query_embedding,
                    "p_limit": limit,
                    "p_threshold": threshold
                }
            ).execute()
            
            return result.data if result.data else []
        except Exception as e:
            logger.error(f"Error searching knowledge by embedding: {e}")
            # البحث العادي كبديل
            return self.search_knowledge(identity_id)
    
    def create_conversation(self, identity_id: str):
        """إنشاء محادثة جديدة"""
        if not self.is_connected():
            logger.warning("Database not connected. Using mock storage.")
            return {"id": "mock-conversation-id", "created_at": "2024-01-01T00:00:00Z"}
        
        try:
            conversation_data = {
                "identity_id": identity_id,
                "title": "محادثة جديدة",
                "context": {}
            }
            
            result = self.supabase.table("conversations").insert(conversation_data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"Error creating conversation: {e}")
            raise
    
    def add_message_to_conversation(self, conversation_id: str, sender: str, content: str, metadata: dict = None):
        """إضافة رسالة جديدة إلى المحادثة"""
        if not self.is_connected():
            logger.warning("Database not connected. Using mock storage.")
            return {"id": "mock-message-id", "created_at": "2024-01-01T00:00:00Z"}
        
        try:
            message_data = {
                "conversation_id": conversation_id,
                "role": sender,  # 'user' أو 'assistant'
                "content": content,
                "metadata": metadata or {}
            }
            
            result = self.supabase.table("messages").insert(message_data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"Error adding message to conversation: {e}")
            raise
    
    def get_conversation_history(self, conversation_id: str, limit: int = 10):
        """استرجاع تاريخ المحادثة"""
        if not self.is_connected():
            logger.warning("Database not connected. Using mock data.")
            return []
        
        try:
            result = self.supabase.table("messages").select("*").eq("conversation_id", conversation_id).order("created_at", desc=True).limit(limit).execute()
            return result.data if result.data else []
        except Exception as e:
            logger.error(f"Error getting conversation history: {e}")
            raise
    
    def create_task(self, identity_id: str, content: str, due_date: str = None, priority: str = 'medium', metadata: dict = None):
        """إنشاء مهمة جديدة"""
        if not self.is_connected():
            logger.warning("Database not connected. Using mock storage.")
            return {"id": "mock-task-id", "created_at": "2024-01-01T00:00:00Z"}
        
        try:
            task_data = {
                "identity_id": identity_id,
                "content": content,
                "status": "pending",
                "due_date": due_date,
                "priority": priority,
                "metadata": metadata or {}
            }
            
            result = self.supabase.table("tasks").insert(task_data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"Error creating task: {e}")
            raise
    
    def get_tasks_by_identity(self, identity_id: str, status: str = None, limit: int = 50):
        """استرجاع مهام هوية معينة"""
        if not self.is_connected():
            logger.warning("Database not connected. Using mock data.")
            return []
        
        try:
            query = self.supabase.table("tasks").select("*").eq("identity_id", identity_id)
            
            if status:
                query = query.eq("status", status)
            
            result = query.order("created_at", desc=True).limit(limit).execute()
            return result.data if result.data else []
        except Exception as e:
            logger.error(f"Error getting tasks: {e}")
            raise
    
    def update_task_status(self, task_id: str, status: str, metadata: dict = None):
        """تحديث حالة المهمة"""
        if not self.is_connected():
            logger.warning("Database not connected. Using mock storage.")
            return {"id": task_id, "status": status}
        
        try:
            update_data = {"status": status}
            if metadata:
                update_data["metadata"] = metadata
            
            result = self.supabase.table("tasks").update(update_data).eq("id", task_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"Error updating task status: {e}")
            raise
    
    def get_task_by_id(self, task_id: str):
        """استرجاع مهمة بواسطة المعرف"""
        if not self.is_connected():
            logger.warning("Database not connected. Using mock data.")
            return None
        
        try:
            result = self.supabase.table("tasks").select("*").eq("id", task_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"Error getting task: {e}")
            raise

# إنشاء مثيل عام لإدارة قاعدة البيانات
db_manager = DatabaseManager()
