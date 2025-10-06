from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from uuid import UUID, uuid4
from datetime import datetime
from typing import Optional, List
from database import db_manager
from config import settings
from services.embedding_service import embedding_service
from services.intent_service import intent_service
from services.synthesis_agent import create_synthesis_agent
from services.agent_framework import create_agent_framework
from services.project_synthesis_agent import create_project_synthesis_agent
import logging
import os

# إعداد التسجيل
logger = logging.getLogger(__name__)

app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic Models
class UserIdentityInput(BaseModel):
    llmId: str = Field(..., description="معرف نموذج اللغة الكبيرة", min_length=1)
    dataStorageAddress: str = Field(..., description="عنوان تخزين البيانات", min_length=1)
    
    class Config:
        json_schema_extra = {
            "example": {
                "llmId": "gpt-4",
                "dataStorageAddress": "https://storage.quantumos.ai/user123"
            }
        }

class UserIdentityResponse(BaseModel):
    userId: UUID = Field(..., description="معرف المستخدم الفريد")
    llmId: str = Field(..., description="معرف نموذج اللغة الكبيرة")
    dataStorageAddress: str = Field(..., description="عنوان تخزين البيانات")
    createdAt: datetime = Field(..., description="تاريخ ووقت الإنشاء")
    
    class Config:
        json_schema_extra = {
            "example": {
                "userId": "123e4567-e89b-12d3-a456-426614174000",
                "llmId": "gpt-4",
                "dataStorageAddress": "https://storage.quantumos.ai/user123",
                "createdAt": "2024-01-01T12:00:00Z"
            }
        }

class KnowledgeInput(BaseModel):
    identity_id: UUID = Field(..., description="معرف الهوية")
    content: str = Field(..., description="المحتوى المراد تخزينه", min_length=1)
    metadata: Optional[dict] = Field(default=None, description="بيانات إضافية")
    
    class Config:
        json_schema_extra = {
            "example": {
                "identity_id": "123e4567-e89b-12d3-a456-426614174000",
                "content": "أنا أعمل في مجال الذكاء الاصطناعي وأهتم بتطوير أنظمة RAG",
                "metadata": {"source": "user_input", "category": "professional"}
            }
        }

class KnowledgeResponse(BaseModel):
    id: UUID = Field(..., description="معرف المعرفة")
    identity_id: UUID = Field(..., description="معرف الهوية")
    content: str = Field(..., description="المحتوى")
    metadata: dict = Field(..., description="بيانات إضافية")
    created_at: datetime = Field(..., description="تاريخ الإنشاء")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "identity_id": "123e4567-e89b-12d3-a456-426614174000",
                "content": "أنا أعمل في مجال الذكاء الاصطناعي",
                "metadata": {"source": "user_input"},
                "created_at": "2024-01-01T12:00:00Z"
            }
        }

class QueryInput(BaseModel):
    identity_id: UUID = Field(..., description="معرف الهوية")
    query_text: str = Field(..., description="النص المراد البحث عنه", min_length=1)
    conversation_id: Optional[UUID] = Field(default=None, description="معرف المحادثة (اختياري)")
    limit: Optional[int] = Field(default=5, description="عدد النتائج المطلوبة")
    threshold: Optional[float] = Field(default=0.7, description="حد التشابه")
    
    class Config:
        json_schema_extra = {
            "example": {
                "identity_id": "123e4567-e89b-12d3-a456-426614174000",
                "query_text": "ما هي اهتماماتي المهنية؟",
                "conversation_id": "123e4567-e89b-12d3-a456-426614174001",
                "limit": 5,
                "threshold": 0.7
            }
        }

class QueryResponse(BaseModel):
    results: list = Field(..., description="نتائج البحث")
    query_text: str = Field(..., description="النص المستعلم عنه")
    total_results: int = Field(..., description="إجمالي النتائج")
    
    class Config:
        json_schema_extra = {
            "example": {
                "results": [
                    {
                        "id": "123e4567-e89b-12d3-a456-426614174000",
                        "content": "أنا أعمل في مجال الذكاء الاصطناعي",
                        "similarity": 0.95,
                        "metadata": {"source": "user_input"}
                    }
                ],
                "query_text": "ما هي اهتماماتي المهنية؟",
                "total_results": 1
            }
        }

class ConversationCreateRequest(BaseModel):
    identity_id: UUID = Field(..., description="معرف الهوية")
    title: Optional[str] = Field(default="محادثة جديدة", description="عنوان المحادثة")
    
    class Config:
        json_schema_extra = {
            "example": {
                "identity_id": "123e4567-e89b-12d3-a456-426614174000",
                "title": "مناقشة حول الذكاء الاصطناعي"
            }
        }

class ConversationResponse(BaseModel):
    id: UUID = Field(..., description="معرف المحادثة")
    identity_id: UUID = Field(..., description="معرف الهوية")
    title: str = Field(..., description="عنوان المحادثة")
    created_at: datetime = Field(..., description="تاريخ الإنشاء")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174001",
                "identity_id": "123e4567-e89b-12d3-a456-426614174000",
                "title": "مناقشة حول الذكاء الاصطناعي",
                "created_at": "2024-01-01T12:00:00Z"
            }
        }

class MessageResponse(BaseModel):
    id: UUID = Field(..., description="معرف الرسالة")
    conversation_id: UUID = Field(..., description="معرف المحادثة")
    role: str = Field(..., description="دور المرسل")
    content: str = Field(..., description="محتوى الرسالة")
    created_at: datetime = Field(..., description="تاريخ الإنشاء")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174002",
                "conversation_id": "123e4567-e89b-12d3-a456-426614174001",
                "role": "user",
                "content": "مرحباً، كيف حالك؟",
                "created_at": "2024-01-01T12:00:00Z"
            }
        }

class TaskCreateRequest(BaseModel):
    identity_id: UUID = Field(..., description="معرف الهوية")
    content: str = Field(..., description="محتوى المهمة", min_length=1)
    due_date: Optional[str] = Field(default=None, description="تاريخ الاستحقاق")
    priority: Optional[str] = Field(default="medium", description="أولوية المهمة")
    
    class Config:
        json_schema_extra = {
            "example": {
                "identity_id": "123e4567-e89b-12d3-a456-426614174000",
                "content": "شراء الحليب",
                "due_date": "2024-01-02T10:00:00Z",
                "priority": "medium"
            }
        }

class TaskResponse(BaseModel):
    id: UUID = Field(..., description="معرف المهمة")
    identity_id: UUID = Field(..., description="معرف الهوية")
    content: str = Field(..., description="محتوى المهمة")
    status: str = Field(..., description="حالة المهمة")
    due_date: Optional[str] = Field(default=None, description="تاريخ الاستحقاق")
    priority: str = Field(..., description="أولوية المهمة")
    created_at: datetime = Field(..., description="تاريخ الإنشاء")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174003",
                "identity_id": "123e4567-e89b-12d3-a456-426614174000",
                "content": "شراء الحليب",
                "status": "pending",
                "due_date": "2024-01-02T10:00:00Z",
                "priority": "medium",
                "created_at": "2024-01-01T12:00:00Z"
            }
        }

class TaskUpdateRequest(BaseModel):
    status: str = Field(..., description="الحالة الجديدة")
    metadata: Optional[dict] = Field(default=None, description="بيانات إضافية")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "completed",
                "metadata": {"completed_at": "2024-01-01T15:00:00Z"}
            }
        }

class ProjectSynthesisRequest(BaseModel):
    node_id: str = Field(..., description="معرف العقدة المحددة")
    identity_id: UUID = Field(..., description="معرف الهوية")
    
    class Config:
        json_schema_extra = {
            "example": {
                "node_id": "task_123",
                "identity_id": "123e4567-e89b-12d3-a456-426614174000"
            }
        }

class ProjectSynthesisResponse(BaseModel):
    node_id: str = Field(..., description="معرف العقدة")
    identity_id: str = Field(..., description="معرف الهوية")
    synthesis_timestamp: str = Field(..., description="وقت التوليف")
    project_summary: str = Field(..., description="ملخص المشروع")
    data_sources: List[str] = Field(..., description="مصادر البيانات")
    insights: List[str] = Field(..., description="الرؤى المستخرجة")
    recommendations: List[str] = Field(..., description="التوصيات")
    
    class Config:
        json_schema_extra = {
            "example": {
                "node_id": "task_123",
                "identity_id": "123e4567-e89b-12d3-a456-426614174000",
                "synthesis_timestamp": "2024-01-01T12:00:00Z",
                "project_summary": "ملخص ذكي للمشروع...",
                "data_sources": ["tasks", "knowledge", "conversations"],
                "insights": ["تم إكمال 3 مهام", "هناك 2 مهمة قيد التنفيذ"],
                "recommendations": ["يُنصح ببدء المهام المعلقة", "جدولة اجتماعات منتظمة"]
            }
        }

# مخزن البيانات المؤقت في الذاكرة
temp_db: dict[UUID, UserIdentityResponse] = {}

@app.get("/")
async def root():
    return {"message": "AuraOS Genesis Block Initialized"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "QuantumOS.ai Backend"}

@app.post("/v1/identity/create-simple", response_model=UserIdentityResponse)
async def create_simple_identity():
    """
    إنشاء هوية مستخدم جديدة بسيطة للاستخدام الأول
    
    هذا النقطة تقوم بإنشاء هوية جديدة مع إعدادات افتراضية
    """
    try:
        # إعدادات افتراضية
        default_llm_id = "gpt-4"
        default_storage = f"https://storage.quantumos.ai/user_{uuid4()}"
        
        # إنشاء UUID جديد وطابع زمني حالي
        user_id = uuid4()
        created_at = datetime.now()
        
        # إعداد البيانات للحفظ في قاعدة البيانات
        identity_data = {
            "id": str(user_id),
            "llm_id": default_llm_id,
            "data_storage_address": default_storage,
            "created_at": created_at.isoformat()
        }
        
        # حفظ البيانات في قاعدة البيانات
        if db_manager.is_connected():
            db_result = db_manager.create_identity(identity_data)
            if db_result:
                logger.info(f"Simple identity {user_id} saved to database")
        else:
            # استخدام المخزن المؤقت كبديل
            temp_db[user_id] = UserIdentityResponse(
                userId=user_id,
                llmId=default_llm_id,
                dataStorageAddress=default_storage,
                createdAt=created_at
            )
            logger.warning("Using temporary storage - database not connected")
        
        # إنشاء كائن الاستجابة
        user_identity = UserIdentityResponse(
            userId=user_id,
            llmId=default_llm_id,
            dataStorageAddress=default_storage,
            createdAt=created_at
        )
        
        return user_identity
    except Exception as e:
        logger.error(f"Error creating simple identity: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في إنشاء الهوية البسيطة: {str(e)}. يرجى المحاولة مرة أخرى."
        )

@app.post("/v1/identity/create", response_model=UserIdentityResponse)
async def create_user_identity(user_input: UserIdentityInput):
    """
    إنشاء هوية مستخدم جديدة
    
    هذا النقطة تقبل بيانات المستخدم وتقوم بإنشاء هوية فريدة مع:
    - معرف مستخدم فريد (UUID)
    - طابع زمني للإنشاء
    - معلومات نموذج اللغة الكبيرة وعنوان التخزين
    """
    try:
        # إنشاء UUID جديد وطابع زمني حالي
        user_id = uuid4()
        created_at = datetime.now()
        
        # إعداد البيانات للحفظ في قاعدة البيانات
        identity_data = {
            "id": str(user_id),
            "llm_id": user_input.llmId,
            "data_storage_address": user_input.dataStorageAddress,
            "created_at": created_at.isoformat()
        }
        
        # حفظ البيانات في قاعدة البيانات
        if db_manager.is_connected():
            db_result = db_manager.create_identity(identity_data)
            if db_result:
                logger.info(f"Identity {user_id} saved to database")
        else:
            # استخدام المخزن المؤقت كبديل
            temp_db[user_id] = UserIdentityResponse(
                userId=user_id,
                llmId=user_input.llmId,
                dataStorageAddress=user_input.dataStorageAddress,
                createdAt=created_at
            )
            logger.warning("Using temporary storage - database not connected")
        
        # إنشاء كائن الاستجابة
        user_identity = UserIdentityResponse(
            userId=user_id,
            llmId=user_input.llmId,
            dataStorageAddress=user_input.dataStorageAddress,
            createdAt=created_at
        )
        
        return user_identity
    except Exception as e:
        logger.error(f"Error creating identity: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في إنشاء الهوية: {str(e)}. يرجى المحاولة مرة أخرى أو التواصل مع الدعم الفني."
        )

@app.get("/v1/identity/{user_id}", response_model=UserIdentityResponse)
async def get_user_identity(user_id: UUID):
    """
    استرجاع هوية مستخدم بواسطة معرف المستخدم
    
    هذا النقطة تقوم باسترجاع بيانات المستخدم من قاعدة البيانات
    """
    try:
        if db_manager.is_connected():
            # البحث في قاعدة البيانات
            db_result = db_manager.get_identity(str(user_id))
            if not db_result:
                raise HTTPException(
                    status_code=404,
                    detail="المستخدم غير موجود"
                )
            
            # تحويل النتيجة إلى UserIdentityResponse
            return UserIdentityResponse(
                userId=UUID(db_result["id"]),
                llmId=db_result["llm_id"],
                dataStorageAddress=db_result["data_storage_address"],
                createdAt=datetime.fromisoformat(db_result["created_at"].replace("Z", "+00:00"))
            )
        else:
            # استخدام المخزن المؤقت كبديل
            if user_id not in temp_db:
                raise HTTPException(
                    status_code=404,
                    detail="المستخدم غير موجود"
                )
            return temp_db[user_id]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في استرجاع الهوية: {str(e)}"
        )

@app.get("/v1/identity/", response_model=list[UserIdentityResponse])
async def get_all_identities():
    """
    استرجاع جميع هويات المستخدمين
    
    هذا النقطة تقوم بإرجاع قائمة بجميع المستخدمين المسجلين
    """
    try:
        if db_manager.is_connected():
            # استرجاع من قاعدة البيانات
            db_results = db_manager.get_all_identities()
            identities = []
            for result in db_results:
                identities.append(UserIdentityResponse(
                    userId=UUID(result["id"]),
                    llmId=result["llm_id"],
                    dataStorageAddress=result["data_storage_address"],
                    createdAt=datetime.fromisoformat(result["created_at"].replace("Z", "+00:00"))
                ))
            return identities
        else:
            # استخدام المخزن المؤقت كبديل
            return list(temp_db.values())
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في استرجاع الهويات: {str(e)}"
        )

@app.post("/v1/knowledge/embed", response_model=KnowledgeResponse)
async def embed_knowledge(knowledge_input: KnowledgeInput):
    """
    تخزين المعرفة مع تحويلها إلى متجه رقمي
    
    هذا النقطة تقوم بتحويل النص إلى متجه رقمي وتخزينه في قاعدة البيانات
    """
    try:
        # تحويل النص إلى متجه رقمي
        embedding = await embedding_service.generate_embedding(knowledge_input.content)
        
        # تخزين المعرفة في قاعدة البيانات
        if db_manager.is_connected():
            result = db_manager.store_knowledge_with_embedding(
                identity_id=str(knowledge_input.identity_id),
                content=knowledge_input.content,
                embedding=embedding,
                metadata=knowledge_input.metadata or {}
            )
            
            if result:
                logger.info(f"Knowledge stored for identity {knowledge_input.identity_id}")
                return KnowledgeResponse(
                    id=UUID(result["id"]),
                    identity_id=knowledge_input.identity_id,
                    content=knowledge_input.content,
                    metadata=result.get("metadata", {}),
                    created_at=datetime.fromisoformat(result["created_at"].replace("Z", "+00:00"))
                )
        else:
            logger.warning("Database not connected. Using mock storage.")
            # إنشاء معرف وهمي
            knowledge_id = uuid4()
            return KnowledgeResponse(
                id=knowledge_id,
                identity_id=knowledge_input.identity_id,
                content=knowledge_input.content,
                metadata=knowledge_input.metadata or {},
                created_at=datetime.now()
            )
        
        raise HTTPException(
            status_code=500,
            detail="فشل في تخزين المعرفة"
        )
        
    except Exception as e:
        logger.error(f"Error embedding knowledge: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في تخزين المعرفة: {str(e)}"
        )

@app.post("/v1/knowledge/query", response_model=QueryResponse)
async def query_knowledge(query_input: QueryInput):
    """
    البحث في المعرفة باستخدام النص مع دعم السياق
    
    هذا النقطة تقوم بتحويل النص المستعلم إلى متجه رقمي والبحث في المعرفة
    مع إمكانية استخدام سياق المحادثة إذا تم توفير conversation_id
    """
    try:
        # تجميع السياق إذا تم توفير معرف المحادثة
        context_text = query_input.query_text
        if query_input.conversation_id:
            try:
                # استرجاع تاريخ المحادثة
                history = db_manager.get_conversation_history(str(query_input.conversation_id), limit=5)
                if history:
                    # بناء سياق من الرسائل الأخيرة
                    context_messages = []
                    for msg in reversed(history):  # ترتيب زمني صحيح
                        context_messages.append(f"{msg['role']}: {msg['content']}")
                    
                    # دمج السياق مع السؤال الحالي
                    context_text = "\n".join(context_messages) + f"\nuser: {query_input.query_text}"
                    logger.info(f"Enhanced query with context: {context_text[:200]}...")
            except Exception as e:
                logger.warning(f"Failed to get conversation context: {e}")
                # المتابعة بدون سياق
        
        # تحويل النص المحسن إلى متجه رقمي
        query_embedding = await embedding_service.generate_embedding(context_text)
        
        # البحث في قاعدة البيانات
        if db_manager.is_connected():
            results = db_manager.search_knowledge_by_embedding(
                identity_id=str(query_input.identity_id),
                query_embedding=query_embedding,
                limit=query_input.limit,
                threshold=query_input.threshold
            )
        else:
            logger.warning("Database not connected. Using mock search.")
            # البحث الوهمي
            results = [
                {
                    "id": str(uuid4()),
                    "content": f"نتيجة وهمية للبحث عن: {query_input.query_text}",
                    "similarity": 0.85,
                    "metadata": {"source": "mock"}
                }
            ]
        
        logger.info(f"Found {len(results)} results for query: {query_input.query_text}")
        
        return QueryResponse(
            results=results,
            query_text=query_input.query_text,
            total_results=len(results)
        )
        
    except Exception as e:
        logger.error(f"Error querying knowledge: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في البحث: {str(e)}"
        )

@app.get("/v1/knowledge/{identity_id}")
async def get_knowledge(identity_id: UUID):
    """
    استرجاع جميع المعرفة لهوية محددة
    
    هذا النقطة تقوم بإرجاع جميع المعرفة المخزنة لهوية معينة
    """
    try:
        if db_manager.is_connected():
            results = db_manager.search_knowledge(str(identity_id))
        else:
            logger.warning("Database not connected. Using mock data.")
            results = [
                {
                    "id": str(uuid4()),
                    "content": "معرفة وهمية",
                    "metadata": {"source": "mock"},
                    "created_at": datetime.now().isoformat()
                }
            ]
        
        return {
            "identity_id": str(identity_id),
            "knowledge": results,
            "total_count": len(results)
        }
        
    except Exception as e:
        logger.error(f"Error getting knowledge: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في استرجاع المعرفة: {str(e)}"
        )

@app.post("/v1/conversations", response_model=ConversationResponse)
async def create_conversation(conversation_request: ConversationCreateRequest):
    """
    إنشاء محادثة جديدة
    
    هذا النقطة تقوم بإنشاء محادثة جديدة لهوية معينة
    """
    try:
        if db_manager.is_connected():
            result = db_manager.create_conversation(str(conversation_request.identity_id))
            if result:
                logger.info(f"Conversation created for identity {conversation_request.identity_id}")
                return ConversationResponse(
                    id=UUID(result["id"]),
                    identity_id=conversation_request.identity_id,
                    title=conversation_request.title,
                    created_at=datetime.fromisoformat(result["created_at"].replace("Z", "+00:00"))
                )
        else:
            logger.warning("Database not connected. Using mock storage.")
            # إنشاء محادثة وهمية
            conversation_id = uuid4()
            return ConversationResponse(
                id=conversation_id,
                identity_id=conversation_request.identity_id,
                title=conversation_request.title,
                created_at=datetime.now()
            )
        
        raise HTTPException(
            status_code=500,
            detail="فشل في إنشاء المحادثة"
        )
        
    except Exception as e:
        logger.error(f"Error creating conversation: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في إنشاء المحادثة: {str(e)}"
        )

@app.get("/v1/conversations/{conversation_id}")
async def get_conversation_history(conversation_id: UUID):
    """
    استرجاع تاريخ المحادثة
    
    هذا النقطة تقوم بإرجاع آخر 10 رسائل من محادثة معينة
    """
    try:
        if db_manager.is_connected():
            messages = db_manager.get_conversation_history(str(conversation_id), limit=10)
            # تحويل الرسائل إلى MessageResponse
            message_responses = []
            for msg in messages:
                message_responses.append(MessageResponse(
                    id=UUID(msg["id"]),
                    conversation_id=UUID(msg["conversation_id"]),
                    role=msg["role"],
                    content=msg["content"],
                    created_at=datetime.fromisoformat(msg["created_at"].replace("Z", "+00:00"))
                ))
            
            return {
                "conversation_id": str(conversation_id),
                "messages": message_responses,
                "total_count": len(message_responses)
            }
        else:
            logger.warning("Database not connected. Using mock data.")
            # بيانات وهمية
            mock_messages = [
                MessageResponse(
                    id=uuid4(),
                    conversation_id=conversation_id,
                    role="user",
                    content="مرحباً، كيف حالك؟",
                    created_at=datetime.now()
                ),
                MessageResponse(
                    id=uuid4(),
                    conversation_id=conversation_id,
                    role="assistant",
                    content="أهلاً وسهلاً! أنا بخير، شكراً لك. كيف يمكنني مساعدتك اليوم؟",
                    created_at=datetime.now()
                )
            ]
            
            return {
                "conversation_id": str(conversation_id),
                "messages": mock_messages,
                "total_count": len(mock_messages)
            }
        
    except Exception as e:
        logger.error(f"Error getting conversation history: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في استرجاع تاريخ المحادثة: {str(e)}"
        )

@app.post("/v1/conversations/{conversation_id}/messages", response_model=MessageResponse)
async def add_message_to_conversation(
    conversation_id: UUID,
    message_data: dict
):
    """
    إضافة رسالة جديدة إلى المحادثة مع تمييز النية
    
    هذا النقطة تقوم بإضافة رسالة جديدة (من المستخدم أو المساعد) إلى المحادثة
    وتقوم بتمييز نية المستخدم لتنفيذ الإجراء المناسب
    """
    try:
        role = message_data.get("role")
        content = message_data.get("content")
        metadata = message_data.get("metadata", {})
        
        # تمييز نية المستخدم إذا كانت الرسالة من المستخدم
        intent_result = None
        if role == "user":
            intent_result = intent_service.recognize_intent(content)
            logger.info(f"Intent recognized: {intent_result}")
            
            # تنفيذ الإجراء بناءً على النية
            if intent_result["intent"] == "create_task":
                # إنشاء مهمة جديدة
                task_details = intent_result["details"]
                task_result = db_manager.create_task(
                    identity_id=str(metadata.get("identity_id", "00000000-0000-0000-0000-000000000000")),
                    content=task_details["content"],
                    due_date=task_details.get("due_date"),
                    priority=task_details.get("priority", "medium")
                )
                
                if task_result:
                    # تحديث محتوى الرسالة لتشمل تأكيد إنشاء المهمة
                    content = f"تمت إضافة المهمة: {task_details['content']}"
                    logger.info(f"Task created: {task_result['id']}")
        
        if db_manager.is_connected():
            result = db_manager.add_message_to_conversation(
                str(conversation_id),
                role,
                content,
                metadata
            )
            if result:
                logger.info(f"Message added to conversation {conversation_id}")
                return MessageResponse(
                    id=UUID(result["id"]),
                    conversation_id=conversation_id,
                    role=role,
                    content=content,
                    created_at=datetime.fromisoformat(result["created_at"].replace("Z", "+00:00"))
                )
        else:
            logger.warning("Database not connected. Using mock storage.")
            # إنشاء رسالة وهمية
            message_id = uuid4()
            return MessageResponse(
                id=message_id,
                conversation_id=conversation_id,
                role=role,
                content=content,
                created_at=datetime.now()
            )
        
        raise HTTPException(
            status_code=500,
            detail="فشل في إضافة الرسالة"
        )
        
    except Exception as e:
        logger.error(f"Error adding message: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في إضافة الرسالة: {str(e)}"
        )

@app.post("/v1/tasks", response_model=TaskResponse)
async def create_task(task_request: TaskCreateRequest):
    """
    إنشاء مهمة جديدة
    
    هذا النقطة تقوم بإنشاء مهمة جديدة لهوية معينة
    """
    try:
        if db_manager.is_connected():
            result = db_manager.create_task(
                identity_id=str(task_request.identity_id),
                content=task_request.content,
                due_date=task_request.due_date,
                priority=task_request.priority
            )
            if result:
                logger.info(f"Task created for identity {task_request.identity_id}")
                return TaskResponse(
                    id=UUID(result["id"]),
                    identity_id=task_request.identity_id,
                    content=result["content"],
                    status=result["status"],
                    due_date=result.get("due_date"),
                    priority=result["priority"],
                    created_at=datetime.fromisoformat(result["created_at"].replace("Z", "+00:00"))
                )
        else:
            logger.warning("Database not connected. Using mock storage.")
            # إنشاء مهمة وهمية
            task_id = uuid4()
            return TaskResponse(
                id=task_id,
                identity_id=task_request.identity_id,
                content=task_request.content,
                status="pending",
                due_date=task_request.due_date,
                priority=task_request.priority,
                created_at=datetime.now()
            )
        
        raise HTTPException(
            status_code=500,
            detail="فشل في إنشاء المهمة"
        )
        
    except Exception as e:
        logger.error(f"Error creating task: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في إنشاء المهمة: {str(e)}"
        )

@app.get("/v1/tasks/{identity_id}")
async def get_tasks(identity_id: UUID, status: Optional[str] = None):
    """
    استرجاع مهام هوية معينة
    
    هذا النقطة تقوم بإرجاع جميع المهام لهوية معينة
    """
    try:
        if db_manager.is_connected():
            tasks = db_manager.get_tasks_by_identity(str(identity_id), status)
        else:
            logger.warning("Database not connected. Using mock data.")
            # بيانات وهمية
            tasks = [
                {
                    "id": str(uuid4()),
                    "content": "مهمة وهمية",
                    "status": "pending",
                    "priority": "medium",
                    "created_at": datetime.now().isoformat()
                }
            ]
        
        return {
            "identity_id": str(identity_id),
            "tasks": tasks,
            "total_count": len(tasks)
        }
        
    except Exception as e:
        logger.error(f"Error getting tasks: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في استرجاع المهام: {str(e)}"
        )

@app.put("/v1/tasks/{task_id}", response_model=TaskResponse)
async def update_task_status(task_id: UUID, update_request: TaskUpdateRequest):
    """
    تحديث حالة المهمة
    
    هذا النقطة تقوم بتحديث حالة مهمة معينة
    """
    try:
        if db_manager.is_connected():
            result = db_manager.update_task_status(
                str(task_id),
                update_request.status,
                update_request.metadata
            )
            if result:
                logger.info(f"Task {task_id} status updated to {update_request.status}")
                return TaskResponse(
                    id=task_id,
                    identity_id=UUID(result["identity_id"]),
                    content=result["content"],
                    status=result["status"],
                    due_date=result.get("due_date"),
                    priority=result["priority"],
                    created_at=datetime.fromisoformat(result["created_at"].replace("Z", "+00:00"))
                )
        else:
            logger.warning("Database not connected. Using mock storage.")
            # تحديث وهمي
            return TaskResponse(
                id=task_id,
                identity_id=UUID("00000000-0000-0000-0000-000000000000"),
                content="مهمة وهمية",
                status=update_request.status,
                due_date=None,
                priority="medium",
                created_at=datetime.now()
            )
        
        raise HTTPException(
            status_code=500,
            detail="فشل في تحديث المهمة"
        )
        
    except Exception as e:
        logger.error(f"Error updating task: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في تحديث المهمة: {str(e)}"
        )

@app.get("/v1/knowledge/{identity_id}/graph")
async def get_knowledge_graph(identity_id: UUID):
    """
    استرجاع المعرفة بتنسيق الرسم البياني
    
    هذا النقطة تقوم بإرجاع المعرفة بتنسيق مناسب للرسم البياني ثلاثي الأبعاد
    """
    try:
        if db_manager.is_connected():
            # جلب جميع المعرفة للهوية
            knowledge_items = db_manager.search_knowledge(str(identity_id))
            
            # تحويل البيانات إلى تنسيق الرسم البياني
            graph_nodes = []
            for i, item in enumerate(knowledge_items):
                # حساب الموضع في الفضاء ثلاثي الأبعاد
                angle = (i * 2 * 3.14159) / len(knowledge_items) if len(knowledge_items) > 0 else 0
                radius = 5.0 + (i % 3) * 2  # توزيع على مستويات مختلفة
                
                node = {
                    "id": item["id"],
                    "content": item["content"],
                    "metadata": item.get("metadata", {}),
                    "position": {
                        "x": radius * 0.8 * (0.5 - (i % 2) * 1.0),  # توزيع أفقي
                        "y": radius * 0.6 * (0.5 - (i % 3) * 0.33),  # توزيع عمودي
                        "z": radius * 0.4 * (0.5 - (i % 4) * 0.25)   # توزيع عمق
                    },
                    "size": 1.0 + (len(item["content"]) / 100.0),  # حجم يعتمد على طول المحتوى
                    "color": _get_node_color(item.get("metadata", {})),
                    "created_at": item["created_at"]
                }
                graph_nodes.append(node)
            
            # إضافة العقدة المركزية (المستخدم)
            center_node = {
                "id": f"user_{identity_id}",
                "content": "مركز المعرفة",
                "metadata": {"type": "user_center"},
                "position": {"x": 0, "y": 0, "z": 0},
                "size": 2.0,
                "color": "#3B82F6",
                "created_at": datetime.now().isoformat()
            }
            graph_nodes.insert(0, center_node)
            
            # إنشاء الوصلات (ربط كل عقدة بالمركز)
            edges = []
            for node in graph_nodes[1:]:  # تخطي العقدة المركزية
                edge = {
                    "from": center_node["id"],
                    "to": node["id"],
                    "strength": 0.5 + (len(node["content"]) / 200.0)
                }
                edges.append(edge)
            
            return {
                "identity_id": str(identity_id),
                "nodes": graph_nodes,
                "edges": edges,
                "total_nodes": len(graph_nodes),
                "center_position": {"x": 0, "y": 0, "z": 0}
            }
        else:
            logger.warning("Database not connected. Using mock graph data.")
            # بيانات وهمية للرسم البياني
            mock_nodes = [
                {
                    "id": f"user_{identity_id}",
                    "content": "مركز المعرفة",
                    "metadata": {"type": "user_center"},
                    "position": {"x": 0, "y": 0, "z": 0},
                    "size": 2.0,
                    "color": "#3B82F6",
                    "created_at": datetime.now().isoformat()
                },
                {
                    "id": "mock_1",
                    "content": "معرفة وهمية 1",
                    "metadata": {"type": "knowledge"},
                    "position": {"x": 3, "y": 2, "z": 1},
                    "size": 1.2,
                    "color": "#10B981",
                    "created_at": datetime.now().isoformat()
                },
                {
                    "id": "mock_2", 
                    "content": "معرفة وهمية 2",
                    "metadata": {"type": "knowledge"},
                    "position": {"x": -2, "y": 3, "z": -1},
                    "size": 1.0,
                    "color": "#F59E0B",
                    "created_at": datetime.now().isoformat()
                }
            ]
            
            mock_edges = [
                {"from": f"user_{identity_id}", "to": "mock_1", "strength": 0.8},
                {"from": f"user_{identity_id}", "to": "mock_2", "strength": 0.6}
            ]
            
            return {
                "identity_id": str(identity_id),
                "nodes": mock_nodes,
                "edges": mock_edges,
                "total_nodes": len(mock_nodes),
                "center_position": {"x": 0, "y": 0, "z": 0}
            }
        
    except Exception as e:
        logger.error(f"Error getting knowledge graph: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في استرجاع الرسم البياني: {str(e)}"
        )

def _get_node_color(metadata: dict) -> str:
    """تحديد لون العقدة بناءً على البيانات الوصفية"""
    node_type = metadata.get("type", "knowledge")
    
    color_map = {
        "user_center": "#3B82F6",      # أزرق
        "knowledge": "#10B981",        # أخضر
        "task": "#F59E0B",            # برتقالي
        "conversation": "#8B5CF6",    # بنفسجي
        "important": "#EF4444",       # أحمر
        "recent": "#06B6D4"           # سماوي
    }
    
    return color_map.get(node_type, "#6B7280")  # رمادي افتراضي

@app.post("/v1/synthesis/project", response_model=ProjectSynthesisResponse)
async def synthesize_project_status(request: ProjectSynthesisRequest):
    """
    توليف حالة المشروع باستخدام الذكاء الاصطناعي المتقدم
    
    هذا النقطة تقوم بجمع البيانات من مصادر متعددة (المهام، المعرفة، المحادثات)
    وتوليفها في ملخص ذكي باستخدام الذكاء الاصطناعي
    """
    try:
        # إنشاء وكيل التوليف
        synthesis_agent = create_synthesis_agent(db_manager, embedding_service)
        
        # توليف حالة المشروع
        result = await synthesis_agent.synthesize_project_status(
            request.node_id, 
            str(request.identity_id)
        )
        
        if "error" in result:
            raise HTTPException(
                status_code=500,
                detail=f"خطأ في توليف حالة المشروع: {result['error']}"
            )
        
        logger.info(f"Project synthesis completed for node {request.node_id}")
        
        return ProjectSynthesisResponse(
            node_id=result["node_id"],
            identity_id=result["identity_id"],
            synthesis_timestamp=result["synthesis_timestamp"],
            project_summary=result["project_summary"],
            data_sources=result["data_sources"],
            insights=result["insights"],
            recommendations=result["recommendations"]
        )
        
    except Exception as e:
        logger.error(f"Error in project synthesis: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في توليف حالة المشروع: {str(e)}"
        )

@app.post("/v1/agents/project-synthesis", response_model=ProjectSynthesisResponse)
async def analyze_with_agent_framework(request: ProjectSynthesisRequest):
    """
    تحليل حالة المشروع باستخدام إطار عمل الوكلاء الجديد
    
    هذا النقطة تستخدم الإطار الجديد للوكلاء مع الأدوات المتقدمة
    """
    try:
        # إنشاء إطار عمل الوكلاء
        data_access, cognitive_core, tooling_layer = create_agent_framework(db_manager, embedding_service)
        
        # إنشاء وكيل توليف المشاريع
        agent = create_project_synthesis_agent(data_access, cognitive_core, tooling_layer)
        
        # تحليل حالة المشروع
        result = await agent.analyze(
            identity_id=str(request.identity_id),
            context={"node_id": request.node_id}
        )
        
        if "error" in result:
            raise HTTPException(
                status_code=500,
                detail=f"خطأ في تحليل حالة المشروع: {result['error']}"
            )
        
        logger.info(f"Agent-based project analysis completed for node {request.node_id}")
        
        return ProjectSynthesisResponse(
            node_id=result["node_id"],
            identity_id=result["identity_id"],
            synthesis_timestamp=result["synthesis_timestamp"],
            project_summary=result["summary"],
            data_sources=result["data_sources"],
            insights=result["insights"],
            recommendations=result["recommendations"]
        )
        
    except Exception as e:
        logger.error(f"Error in agent-based analysis: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"خطأ في تحليل حالة المشروع: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
