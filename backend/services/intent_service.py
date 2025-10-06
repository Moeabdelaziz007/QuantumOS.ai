"""
خدمة تمييز النية (Intent Recognition Service)
هذه الخدمة تحلل نية المستخدم من النص المدخل وتحدد الإجراء المطلوب
"""

import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import re

logger = logging.getLogger(__name__)

class IntentRecognitionService:
    def __init__(self):
        self.task_keywords = [
            'ذكرني', 'تذكير', 'مهمة', 'مهم', 'عمل', 'فعل', 'قم', 'افعل',
            'أريد', 'أحتاج', 'يجب', 'لازم', 'مطلوب', 'مهمة', 'task'
        ]
        
        self.question_keywords = [
            'ما', 'ماذا', 'كيف', 'متى', 'أين', 'لماذا', 'من', 'هل',
            'سؤال', 'اسأل', 'أخبرني', 'اشرح', 'وضح', 'ما هو', 'ما هي'
        ]
        
        self.completion_keywords = [
            'انتهى', 'اكتمل', 'تم', 'انجز', 'انجاز', 'انتهاء', 'اكمال',
            'done', 'completed', 'finished'
        ]

    def recognize_intent(self, user_input: str) -> Dict[str, Any]:
        """
        تحليل نية المستخدم من النص المدخل
        
        Args:
            user_input: النص المدخل من المستخدم
            
        Returns:
            Dict يحتوي على النية والتفاصيل
        """
        try:
            user_input_lower = user_input.lower().strip()
            
            # تحليل نية إنشاء مهمة
            if self._is_task_creation_intent(user_input_lower):
                return self._parse_task_creation(user_input)
            
            # تحليل نية إكمال مهمة
            elif self._is_task_completion_intent(user_input_lower):
                return self._parse_task_completion(user_input)
            
            # تحليل نية السؤال
            elif self._is_question_intent(user_input_lower):
                return self._parse_question(user_input)
            
            # نية افتراضية - سؤال عام
            else:
                return {
                    "intent": "ask_question",
                    "details": {
                        "content": user_input,
                        "confidence": 0.5
                    }
                }
                
        except Exception as e:
            logger.error(f"خطأ في تحليل النية: {e}")
            return {
                "intent": "ask_question",
                "details": {
                    "content": user_input,
                    "confidence": 0.3
                }
            }

    def _is_task_creation_intent(self, text: str) -> bool:
        """التحقق من نية إنشاء مهمة"""
        for keyword in self.task_keywords:
            if keyword in text:
                return True
        return False

    def _is_task_completion_intent(self, text: str) -> bool:
        """التحقق من نية إكمال مهمة"""
        for keyword in self.completion_keywords:
            if keyword in text:
                return True
        return False

    def _is_question_intent(self, text: str) -> bool:
        """التحقق من نية السؤال"""
        for keyword in self.question_keywords:
            if keyword in text:
                return True
        return False

    def _parse_task_creation(self, user_input: str) -> Dict[str, Any]:
        """تحليل إنشاء مهمة جديدة"""
        try:
            # استخراج التاريخ من النص
            due_date = self._extract_due_date(user_input)
            
            # استخراج الأولوية
            priority = self._extract_priority(user_input)
            
            # تنظيف النص من كلمات التذكير
            content = self._clean_task_content(user_input)
            
            return {
                "intent": "create_task",
                "details": {
                    "content": content,
                    "due_date": due_date,
                    "priority": priority,
                    "confidence": 0.8
                }
            }
        except Exception as e:
            logger.error(f"خطأ في تحليل إنشاء المهمة: {e}")
            return {
                "intent": "create_task",
                "details": {
                    "content": user_input,
                    "due_date": None,
                    "priority": "medium",
                    "confidence": 0.6
                }
            }

    def _parse_task_completion(self, user_input: str) -> Dict[str, Any]:
        """تحليل إكمال مهمة"""
        return {
            "intent": "complete_task",
            "details": {
                "content": user_input,
                "confidence": 0.7
            }
        }

    def _parse_question(self, user_input: str) -> Dict[str, Any]:
        """تحليل السؤال"""
        return {
            "intent": "ask_question",
            "details": {
                "content": user_input,
                "confidence": 0.9
            }
        }

    def _extract_due_date(self, text: str) -> Optional[str]:
        """استخراج تاريخ الاستحقاق من النص"""
        try:
            # أنماط التاريخ الشائعة
            patterns = {
                r'غد[اا]': lambda: (datetime.now() + timedelta(days=1)).isoformat(),
                r'بعد غد': lambda: (datetime.now() + timedelta(days=2)).isoformat(),
                r'اليوم': lambda: datetime.now().isoformat(),
                r'هذا الأسبوع': lambda: (datetime.now() + timedelta(days=7)).isoformat(),
                r'الأسبوع القادم': lambda: (datetime.now() + timedelta(days=7)).isoformat(),
                r'الشهر القادم': lambda: (datetime.now() + timedelta(days=30)).isoformat(),
            }
            
            for pattern, date_func in patterns.items():
                if re.search(pattern, text, re.IGNORECASE):
                    return date_func()
            
            return None
        except Exception as e:
            logger.error(f"خطأ في استخراج التاريخ: {e}")
            return None

    def _extract_priority(self, text: str) -> str:
        """استخراج الأولوية من النص"""
        priority_keywords = {
            'urgent': ['عاجل', 'فوري', 'سريع', 'مستعجل', 'urgent'],
            'high': ['مهم', 'عالي', 'أولوية', 'high', 'important'],
            'low': ['عادي', 'منخفض', 'low', 'normal'],
            'medium': ['متوسط', 'medium']
        }
        
        text_lower = text.lower()
        for priority, keywords in priority_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return priority
        
        return 'medium'

    def _clean_task_content(self, text: str) -> str:
        """تنظيف محتوى المهمة من كلمات التذكير"""
        # إزالة كلمات التذكير
        reminder_words = [
            'ذكرني', 'تذكير', 'مهمة', 'مهم', 'أريد', 'أحتاج',
            'يجب', 'لازم', 'مطلوب', 'قم', 'افعل', 'عمل'
        ]
        
        cleaned_text = text
        for word in reminder_words:
            cleaned_text = cleaned_text.replace(word, '').strip()
        
        # إزالة كلمات التاريخ
        date_words = [
            'غدا', 'بعد غد', 'اليوم', 'هذا الأسبوع', 'الأسبوع القادم'
        ]
        
        for word in date_words:
            cleaned_text = cleaned_text.replace(word, '').strip()
        
        return cleaned_text.strip()

# إنشاء مثيل عام للخدمة
intent_service = IntentRecognitionService()
