"""
وكيل توليف المشاريع (Project Synthesis Agent) - الإصدار الجديد
مبني على إطار عمل الوكلاء الجديد
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime
from services.agent_framework import Agent, DataAccessLayer, CognitiveCore, ToolingLayer
from services.tools import create_summary_document, send_notification, schedule_task

logger = logging.getLogger(__name__)

class ProjectSynthesisAgent(Agent):
    """وكيل توليف المشاريع - الإصدار الجديد"""
    
    def __init__(self, data_access: DataAccessLayer, cognitive_core: CognitiveCore, tooling_layer: ToolingLayer):
        super().__init__(
            name="Project Synthesis Agent",
            description="وكيل متخصص في توليف وتحليل حالة المشاريع",
            data_access=data_access,
            cognitive_core=cognitive_core,
            tooling_layer=tooling_layer
        )
        
        # تسجيل الأدوات المتاحة
        self._register_tools()
    
    def _register_tools(self):
        """تسجيل الأدوات المتاحة للوكيل"""
        from services.agent_framework import Tool
        
        # أداة إنشاء مستند ملخص
        summary_tool = Tool(
            name="create_summary_document",
            description="إنشاء مستند ملخص وحفظه كمعرفة",
            function=create_summary_document
        )
        self.tooling_layer.register_tool(summary_tool)
        
        # أداة إرسال إشعار
        notification_tool = Tool(
            name="send_notification",
            description="إرسال إشعار للمستخدم",
            function=send_notification
        )
        self.tooling_layer.register_tool(notification_tool)
        
        # أداة جدولة مهمة
        task_tool = Tool(
            name="schedule_task",
            description="جدولة مهمة جديدة",
            function=schedule_task
        )
        self.tooling_layer.register_tool(task_tool)
    
    async def analyze(self, identity_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        تحليل حالة المشروع وإنتاج الرؤى
        
        Args:
            identity_id: معرف الهوية
            context: السياق (يجب أن يحتوي على node_id)
            
        Returns:
            Dict يحتوي على التحليل والرؤى
        """
        try:
            node_id = context.get("node_id")
            if not node_id:
                return {
                    "error": "node_id مطلوب في السياق",
                    "synthesis_timestamp": datetime.now().isoformat()
                }
            
            logger.info(f"Starting project synthesis for node {node_id}")
            
            # جمع البيانات المتعلقة بالمشروع
            project_data = await self._collect_project_data(node_id, identity_id)
            
            # تحليل البيانات باستخدام النواة الإدراكية
            analysis = await self.cognitive_core.synthesize_insights(
                goal="تحليل حالة المشروع",
                data=project_data,
                context=f"تحليل العقدة {node_id}"
            )
            
            # إضافة معلومات إضافية
            result = {
                "node_id": node_id,
                "identity_id": identity_id,
                "synthesis_timestamp": datetime.now().isoformat(),
                **analysis
            }
            
            # استخدام الأدوات إذا لزم الأمر
            await self._use_tools_if_needed(identity_id, result)
            
            logger.info(f"Project synthesis completed for node {node_id}")
            return result
            
        except Exception as e:
            logger.error(f"Error in project synthesis: {e}")
            return {
                "node_id": context.get("node_id", "unknown"),
                "identity_id": identity_id,
                "error": str(e),
                "synthesis_timestamp": datetime.now().isoformat()
            }
    
    async def _collect_project_data(self, node_id: str, identity_id: str) -> Dict[str, Any]:
        """جمع البيانات المتعلقة بالمشروع"""
        project_data = {}
        
        try:
            # جمع المهام
            tasks = await self.data_access.get_all_tasks(identity_id)
            project_data["tasks"] = [task for task in tasks if self._is_related_to_node(task, node_id)]
            
            # جمع المعرفة
            knowledge = await self.data_access.search_knowledge_by_topic(identity_id, node_id)
            project_data["knowledge"] = knowledge
            
            # جمع المحادثات
            conversations = await self.data_access.get_conversations_by_topic(identity_id, node_id)
            project_data["conversations"] = conversations
            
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
    
    async def _use_tools_if_needed(self, identity_id: str, result: Dict[str, Any]):
        """استخدام الأدوات إذا لزم الأمر"""
        try:
            # إنشاء مستند ملخص إذا كان التحليل ناجح
            if "error" not in result and result.get("summary"):
                await self.use_tool(
                    "create_summary_document",
                    identity_id=identity_id,
                    title=f"تقرير حالة المشروع - {result.get('node_id', 'غير محدد')}",
                    content=result["summary"],
                    metadata={
                        "agent": self.name,
                        "node_id": result.get("node_id"),
                        "analysis_type": "project_synthesis"
                    }
                )
            
            # إرسال إشعار إذا كانت هناك توصيات مهمة
            if result.get("recommendations") and len(result["recommendations"]) > 0:
                await self.use_tool(
                    "send_notification",
                    identity_id=identity_id,
                    message=f"تم تحليل المشروع {result.get('node_id', 'غير محدد')} - {len(result['recommendations'])} توصية متاحة",
                    notification_type="info",
                    priority="medium"
                )
            
            # جدولة مهمة إذا كانت هناك توصيات تتطلب إجراء
            if result.get("recommendations"):
                for recommendation in result["recommendations"][:2]:  # أول توصيتين
                    if "مهمة" in recommendation or "جدولة" in recommendation:
                        await self.use_tool(
                            "schedule_task",
                            identity_id=identity_id,
                            task_content=f"تنفيذ التوصية: {recommendation}",
                            priority="medium"
                        )
                        break  # جدولة مهمة واحدة فقط
            
        except Exception as e:
            logger.error(f"Error using tools: {e}")

# دالة مساعدة لإنشاء الوكيل
def create_project_synthesis_agent(data_access: DataAccessLayer, 
                                 cognitive_core: CognitiveCore, 
                                 tooling_layer: ToolingLayer) -> ProjectSynthesisAgent:
    """إنشاء وكيل توليف المشاريع"""
    return ProjectSynthesisAgent(data_access, cognitive_core, tooling_layer)
