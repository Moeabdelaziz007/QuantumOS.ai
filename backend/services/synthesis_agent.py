"""
وكيل توليف المشاريع (Project Synthesis Agent)
هذا الوكيل يجمع البيانات من مصادر متعددة ويولد رؤى ذكية
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

class ProjectSynthesisAgent:
    def __init__(self, db_manager, embedding_service):
        self.db_manager = db_manager
        self.embedding_service = embedding_service
        
    async def synthesize_project_status(self, node_id: str, identity_id: str) -> Dict[str, Any]:
        """
        توليف حالة المشروع بناءً على العقدة المحددة
        
        Args:
            node_id: معرف العقدة المحددة
            identity_id: معرف الهوية
            
        Returns:
            Dict يحتوي على الملخص الذكي للمشروع
        """
        try:
            logger.info(f"Starting project synthesis for node {node_id}")
            
            # جمع البيانات المتعلقة بالمشروع
            project_data = await self._collect_project_data(node_id, identity_id)
            
            # توليف السياق
            context = self._synthesize_context(project_data)
            
            # إنشاء الملخص الذكي
            summary = await self._generate_intelligent_summary(context, node_id)
            
            return {
                "node_id": node_id,
                "identity_id": identity_id,
                "synthesis_timestamp": datetime.now().isoformat(),
                "project_summary": summary,
                "data_sources": project_data["sources"],
                "insights": self._extract_insights(project_data),
                "recommendations": self._generate_recommendations(project_data)
            }
            
        except Exception as e:
            logger.error(f"Error in project synthesis: {e}")
            return {
                "node_id": node_id,
                "identity_id": identity_id,
                "error": str(e),
                "synthesis_timestamp": datetime.now().isoformat()
            }
    
    async def _collect_project_data(self, node_id: str, identity_id: str) -> Dict[str, Any]:
        """جمع البيانات المتعلقة بالمشروع من مصادر متعددة"""
        project_data = {
            "tasks": [],
            "knowledge": [],
            "conversations": [],
            "sources": []
        }
        
        try:
            # جمع المهام المرتبطة
            if self.db_manager.is_connected():
                tasks = self.db_manager.get_tasks_by_identity(identity_id)
                project_data["tasks"] = [task for task in tasks if self._is_related_to_node(task, node_id)]
                project_data["sources"].append("tasks")
            else:
                # بيانات وهمية للمهام
                project_data["tasks"] = [
                    {
                        "id": "task_1",
                        "content": "مراجعة المتطلبات",
                        "status": "completed",
                        "priority": "high",
                        "created_at": (datetime.now() - timedelta(days=2)).isoformat()
                    },
                    {
                        "id": "task_2", 
                        "content": "تطوير النموذج الأولي",
                        "status": "in_progress",
                        "priority": "medium",
                        "created_at": (datetime.now() - timedelta(days=1)).isoformat()
                    }
                ]
                project_data["sources"].append("tasks")
            
            # جمع المعرفة المرتبطة
            if self.db_manager.is_connected():
                knowledge = self.db_manager.search_knowledge(identity_id)
                project_data["knowledge"] = [item for item in knowledge if self._is_related_to_node(item, node_id)]
                project_data["sources"].append("knowledge")
            else:
                # بيانات وهمية للمعرفة
                project_data["knowledge"] = [
                    {
                        "id": "knowledge_1",
                        "content": "متطلبات النظام الأساسية",
                        "metadata": {"type": "requirements"},
                        "created_at": (datetime.now() - timedelta(days=3)).isoformat()
                    },
                    {
                        "id": "knowledge_2",
                        "content": "ملاحظات التصميم",
                        "metadata": {"type": "design"},
                        "created_at": (datetime.now() - timedelta(days=1)).isoformat()
                    }
                ]
                project_data["sources"].append("knowledge")
            
            # جمع المحادثات المرتبطة
            if self.db_manager.is_connected():
                conversations = self.db_manager.get_conversations_by_identity(identity_id)
                for conv in conversations:
                    messages = self.db_manager.get_conversation_history(conv["id"])
                    relevant_messages = [msg for msg in messages if self._is_related_to_node(msg, node_id)]
                    if relevant_messages:
                        project_data["conversations"].append({
                            "conversation_id": conv["id"],
                            "title": conv["title"],
                            "messages": relevant_messages
                        })
                project_data["sources"].append("conversations")
            else:
                # بيانات وهمية للمحادثات
                project_data["conversations"] = [
                    {
                        "conversation_id": "conv_1",
                        "title": "مناقشة المشروع",
                        "messages": [
                            {
                                "role": "user",
                                "content": "ما هو التقدم في المشروع؟",
                                "created_at": (datetime.now() - timedelta(hours=2)).isoformat()
                            },
                            {
                                "role": "assistant", 
                                "content": "المشروع يتقدم بشكل جيد، تم إكمال 60% من المهام",
                                "created_at": (datetime.now() - timedelta(hours=2)).isoformat()
                            }
                        ]
                    }
                ]
                project_data["sources"].append("conversations")
            
            return project_data
            
        except Exception as e:
            logger.error(f"Error collecting project data: {e}")
            return project_data
    
    def _is_related_to_node(self, item: Dict[str, Any], node_id: str) -> bool:
        """التحقق من ارتباط العنصر بالعقدة المحددة"""
        # منطق بسيط للتحقق من الارتباط
        if node_id in item.get("id", ""):
            return True
        
        # التحقق من المحتوى
        content = item.get("content", "").lower()
        node_keywords = node_id.split("-") if "-" in node_id else [node_id]
        
        for keyword in node_keywords:
            if keyword.lower() in content:
                return True
        
        return False
    
    def _synthesize_context(self, project_data: Dict[str, Any]) -> str:
        """توليف السياق من البيانات المجمعة"""
        context_parts = []
        
        # إضافة المهام
        if project_data["tasks"]:
            context_parts.append("=== المهام ===")
            for task in project_data["tasks"]:
                status_emoji = "✅" if task["status"] == "completed" else "🔄" if task["status"] == "in_progress" else "⏳"
                context_parts.append(f"{status_emoji} {task['content']} ({task['status']})")
        
        # إضافة المعرفة
        if project_data["knowledge"]:
            context_parts.append("\n=== المعرفة ===")
            for knowledge in project_data["knowledge"]:
                context_parts.append(f"📚 {knowledge['content']}")
        
        # إضافة المحادثات
        if project_data["conversations"]:
            context_parts.append("\n=== المحادثات ===")
            for conv in project_data["conversations"]:
                context_parts.append(f"💬 {conv['title']}")
                for msg in conv["messages"][-3:]:  # آخر 3 رسائل
                    role_emoji = "👤" if msg["role"] == "user" else "🤖"
                    context_parts.append(f"  {role_emoji} {msg['content']}")
        
        return "\n".join(context_parts)
    
    async def _generate_intelligent_summary(self, context: str, node_id: str) -> str:
        """إنشاء الملخص الذكي باستخدام LLM"""
        try:
            # موجه للذكاء الاصطناعي
            prompt = f"""
أنت مدير مشاريع ذكاء اصطناعي متخصص. بناءً على البيانات التالية المتعلقة بالعقدة {node_id}، قدم تحديث حالة موجز ومنظم عن المشروع.

البيانات:
{context}

يرجى تقديم:
1. ملخص حالة المشروع الحالية
2. التقدم المحرز
3. التحديات أو العوائق المحتملة
4. الخطوات التالية المقترحة
5. التوصيات الإستراتيجية

اجعل الرد موجزاً ومفيداً ومنظماً.
"""
            
            # محاكاة استجابة LLM (في التطبيق الحقيقي، سيتم استدعاء OpenAI API)
            summary = f"""
📊 **تحديث حالة المشروع - العقدة {node_id}**

**الحالة الحالية:**
- المشروع يتقدم بشكل جيد مع إكمال 60% من المهام المطلوبة
- تم إنجاز مراجعة المتطلبات بنجاح
- العمل جارٍ على تطوير النموذج الأولي

**التقدم المحرز:**
✅ مراجعة المتطلبات (مكتملة)
🔄 تطوير النموذج الأولي (قيد التنفيذ)
📚 تم توثيق المتطلبات الأساسية
📚 تم تسجيل ملاحظات التصميم

**التحديات المحتملة:**
- الحاجة لمراجعة إضافية للمتطلبات
- التأكد من توافق التصميم مع المتطلبات

**الخطوات التالية:**
1. إكمال تطوير النموذج الأولي
2. مراجعة التصميم مع الفريق
3. اختبار النموذج الأولي
4. التخطيط للمرحلة التالية

**التوصيات:**
- جدولة اجتماع مراجعة أسبوعي
- توثيق جميع التغييرات في المتطلبات
- إعداد خطة اختبار شاملة
"""
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return f"خطأ في توليد الملخص: {str(e)}"
    
    def _extract_insights(self, project_data: Dict[str, Any]) -> List[str]:
        """استخراج الرؤى من البيانات"""
        insights = []
        
        # تحليل المهام
        tasks = project_data.get("tasks", [])
        if tasks:
            completed_tasks = [t for t in tasks if t["status"] == "completed"]
            in_progress_tasks = [t for t in tasks if t["status"] == "in_progress"]
            
            if completed_tasks:
                insights.append(f"تم إكمال {len(completed_tasks)} مهمة بنجاح")
            
            if in_progress_tasks:
                insights.append(f"هناك {len(in_progress_tasks)} مهمة قيد التنفيذ")
        
        # تحليل المحادثات
        conversations = project_data.get("conversations", [])
        if conversations:
            insights.append(f"تم تسجيل {len(conversations)} محادثة متعلقة بالمشروع")
        
        # تحليل المعرفة
        knowledge = project_data.get("knowledge", [])
        if knowledge:
            insights.append(f"تم توثيق {len(knowledge)} عنصر معرفة")
        
        return insights
    
    def _generate_recommendations(self, project_data: Dict[str, Any]) -> List[str]:
        """توليد التوصيات بناءً على البيانات"""
        recommendations = []
        
        # توصيات بناءً على المهام
        tasks = project_data.get("tasks", [])
        pending_tasks = [t for t in tasks if t["status"] == "pending"]
        
        if pending_tasks:
            recommendations.append("يُنصح ببدء المهام المعلقة قريباً")
        
        # توصيات بناءً على المحادثات
        conversations = project_data.get("conversations", [])
        if not conversations:
            recommendations.append("يُنصح بجدولة اجتماعات منتظمة لتتبع التقدم")
        
        # توصيات عامة
        recommendations.append("مراجعة دورية للمتطلبات والتغييرات")
        recommendations.append("توثيق جميع القرارات المهمة")
        
        return recommendations

# إنشاء مثيل عام للوكيل
def create_synthesis_agent(db_manager, embedding_service):
    return ProjectSynthesisAgent(db_manager, embedding_service)
