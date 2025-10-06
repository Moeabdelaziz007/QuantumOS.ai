#!/usr/bin/env python3
"""
اختبار سريع لنظام المحادثات الجديد في QuantumOS.ai
هذا الملف يختبر الميزات الجديدة للمحادثات والسياق
"""

import requests
import json
import uuid
from datetime import datetime

# إعدادات الاختبار
BASE_URL = "http://localhost:8000"
TEST_IDENTITY_ID = str(uuid.uuid4())

def test_health():
    """اختبار صحة الخادم"""
    print("🔍 اختبار صحة الخادم...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ الخادم يعمل بشكل صحيح")
            return True
        else:
            print(f"❌ الخادم لا يعمل: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ خطأ في الاتصال: {e}")
        return False

def test_create_identity():
    """اختبار إنشاء هوية جديدة"""
    print("\n🔍 اختبار إنشاء هوية جديدة...")
    try:
        data = {
            "llmId": "gpt-4",
            "dataStorageAddress": f"https://storage.quantumos.ai/{TEST_IDENTITY_ID}"
        }
        response = requests.post(f"{BASE_URL}/v1/identity/create", json=data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ تم إنشاء الهوية: {result['userId']}")
            return result['userId']
        else:
            print(f"❌ فشل في إنشاء الهوية: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ خطأ في إنشاء الهوية: {e}")
        return None

def test_create_conversation(identity_id):
    """اختبار إنشاء محادثة جديدة"""
    print("\n🔍 اختبار إنشاء محادثة جديدة...")
    try:
        data = {
            "identity_id": identity_id,
            "title": "محادثة اختبار"
        }
        response = requests.post(f"{BASE_URL}/v1/conversations", json=data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ تم إنشاء المحادثة: {result['id']}")
            return result['id']
        else:
            print(f"❌ فشل في إنشاء المحادثة: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ خطأ في إنشاء المحادثة: {e}")
        return None

def test_add_message(conversation_id):
    """اختبار إضافة رسالة"""
    print("\n🔍 اختبار إضافة رسالة...")
    try:
        data = {
            "role": "user",
            "content": "مرحباً، أريد أن أتعلم عن الذكاء الاصطناعي",
            "metadata": {"source": "test"}
        }
        response = requests.post(f"{BASE_URL}/v1/conversations/{conversation_id}/messages", json=data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ تم إضافة الرسالة: {result['id']}")
            return True
        else:
            print(f"❌ فشل في إضافة الرسالة: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ خطأ في إضافة الرسالة: {e}")
        return False

def test_get_conversation_history(conversation_id):
    """اختبار استرجاع تاريخ المحادثة"""
    print("\n🔍 اختبار استرجاع تاريخ المحادثة...")
    try:
        response = requests.get(f"{BASE_URL}/v1/conversations/{conversation_id}")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ تم استرجاع {result['total_count']} رسالة")
            for msg in result['messages']:
                print(f"  - {msg['role']}: {msg['content'][:50]}...")
            return True
        else:
            print(f"❌ فشل في استرجاع التاريخ: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ خطأ في استرجاع التاريخ: {e}")
        return False

def test_contextual_query(identity_id, conversation_id):
    """اختبار البحث مع السياق"""
    print("\n🔍 اختبار البحث مع السياق...")
    try:
        data = {
            "identity_id": identity_id,
            "query_text": "ما هي أفضل الطرق للبدء؟",
            "conversation_id": conversation_id,
            "limit": 3
        }
        response = requests.post(f"{BASE_URL}/v1/knowledge/query", json=data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ تم العثور على {result['total_results']} نتيجة")
            for i, res in enumerate(result['results']):
                print(f"  {i+1}. {res['content'][:100]}...")
            return True
        else:
            print(f"❌ فشل في البحث: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ خطأ في البحث: {e}")
        return False

def main():
    """تشغيل جميع الاختبارات"""
    print("🚀 بدء اختبار نظام المحادثات الجديد في QuantumOS.ai")
    print("=" * 60)
    
    # اختبار صحة الخادم
    if not test_health():
        print("\n❌ لا يمكن المتابعة - الخادم غير متاح")
        return
    
    # اختبار إنشاء هوية
    identity_id = test_create_identity()
    if not identity_id:
        print("\n❌ لا يمكن المتابعة - فشل في إنشاء الهوية")
        return
    
    # اختبار إنشاء محادثة
    conversation_id = test_create_conversation(identity_id)
    if not conversation_id:
        print("\n❌ لا يمكن المتابعة - فشل في إنشاء المحادثة")
        return
    
    # اختبار إضافة رسالة
    if not test_add_message(conversation_id):
        print("\n❌ فشل في إضافة الرسالة")
        return
    
    # اختبار استرجاع التاريخ
    if not test_get_conversation_history(conversation_id):
        print("\n❌ فشل في استرجاع التاريخ")
        return
    
    # اختبار البحث مع السياق
    if not test_contextual_query(identity_id, conversation_id):
        print("\n❌ فشل في البحث مع السياق")
        return
    
    print("\n" + "=" * 60)
    print("🎉 تم إنجاز جميع الاختبارات بنجاح!")
    print("✅ نظام المحادثات الذكية يعمل بشكل صحيح")
    print(f"📊 معرف الهوية: {identity_id}")
    print(f"💬 معرف المحادثة: {conversation_id}")

if __name__ == "__main__":
    main()
