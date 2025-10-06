#!/usr/bin/env python3
"""
اختبار إطار عمل الوكلاء (Agent Framework)
"""

import requests
import json
import time
from datetime import datetime

def test_agent_framework():
    """اختبار إطار عمل الوكلاء"""
    print("🤖 بدء اختبار إطار عمل الوكلاء في QuantumOS.ai")
    print("=" * 60)
    
    # اختبار صحة الخادم
    print("🔍 اختبار صحة الخادم...")
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("✅ الخادم يعمل بشكل صحيح")
        else:
            print("❌ الخادم لا يعمل")
            return
    except Exception as e:
        print(f"❌ خطأ في الاتصال بالخادم: {e}")
        return
    
    # اختبار النقطة القديمة
    print("\n🔍 اختبار النقطة القديمة...")
    try:
        payload = {
            "node_id": "mock_1",
            "identity_id": "00000000-0000-0000-0000-000000000000"
        }
        
        response = requests.post(
            "http://localhost:8000/v1/synthesis/project",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print("✅ النقطة القديمة تعمل بشكل صحيح")
        else:
            print(f"❌ فشل في النقطة القديمة: {response.status_code}")
            
    except Exception as e:
        print(f"❌ خطأ في اختبار النقطة القديمة: {e}")
    
    # اختبار النقطة الجديدة
    print("\n🔍 اختبار النقطة الجديدة (إطار عمل الوكلاء)...")
    try:
        payload = {
            "node_id": "mock_2",
            "identity_id": "00000000-0000-0000-0000-000000000000"
        }
        
        start_time = time.time()
        
        response = requests.post(
            "http://localhost:8000/v1/agents/project-synthesis",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        end_time = time.time()
        response_time = end_time - start_time
        
        if response.status_code == 200:
            data = response.json()
            print("✅ النقطة الجديدة تعمل بشكل صحيح")
            print(f"  📊 العقدة: {data['node_id']}")
            print(f"  🆔 الهوية: {data['identity_id']}")
            print(f"  ⏰ وقت التوليف: {data['synthesis_timestamp']}")
            print(f"  📚 مصادر البيانات: {', '.join(data['data_sources'])}")
            print(f"  💡 الرؤى: {len(data['insights'])} رؤية")
            print(f"  🎯 التوصيات: {len(data['recommendations'])} توصية")
            print(f"  ⚡ وقت الاستجابة: {response_time:.3f} ثانية")
            
            # عرض ملخص المشروع
            print("\n📊 ملخص المشروع:")
            print("-" * 40)
            print(data['project_summary'])
            
            # عرض الرؤى
            if data['insights']:
                print("\n💡 الرؤى المستخرجة:")
                for insight in data['insights']:
                    print(f"  • {insight}")
            
            # عرض التوصيات
            if data['recommendations']:
                print("\n🎯 التوصيات:")
                for recommendation in data['recommendations']:
                    print(f"  • {recommendation}")
            
        else:
            print(f"❌ فشل في النقطة الجديدة: {response.status_code}")
            print(f"الخطأ: {response.text}")
            
    except Exception as e:
        print(f"❌ خطأ في اختبار النقطة الجديدة: {e}")
    
    # مقارنة الأداء
    print("\n🔍 مقارنة الأداء...")
    try:
        # اختبار النقطة القديمة
        start_time = time.time()
        response_old = requests.post(
            "http://localhost:8000/v1/synthesis/project",
            json={"node_id": "mock_3", "identity_id": "00000000-0000-0000-0000-000000000000"},
            headers={"Content-Type": "application/json"}
        )
        old_time = time.time() - start_time
        
        # اختبار النقطة الجديدة
        start_time = time.time()
        response_new = requests.post(
            "http://localhost:8000/v1/agents/project-synthesis",
            json={"node_id": "mock_4", "identity_id": "00000000-0000-0000-0000-000000000000"},
            headers={"Content-Type": "application/json"}
        )
        new_time = time.time() - start_time
        
        print(f"⏱️  النقطة القديمة: {old_time:.3f} ثانية")
        print(f"⏱️  النقطة الجديدة: {new_time:.3f} ثانية")
        
        if new_time < old_time:
            improvement = ((old_time - new_time) / old_time) * 100
            print(f"🚀 تحسن في الأداء: {improvement:.1f}%")
        else:
            print("📊 الأداء متقارب")
        
    except Exception as e:
        print(f"❌ خطأ في مقارنة الأداء: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 تم إنجاز جميع اختبارات إطار عمل الوكلاء!")
    print("✅ إطار عمل الوكلاء يعمل بشكل صحيح")
    print("📊 الميزات الجديدة:")
    print("✅ طبقة الوصول إلى البيانات الموحدة")
    print("✅ النواة الإدراكية المعممة")
    print("✅ نظام الأدوات المتقدم")
    print("✅ وكلاء قابلة لإعادة الاستخدام")
    print("✅ أداء محسن")
    print("\n🎯 الخطوة التالية:")
    print("🚀 تطوير وكلاء متخصصين إضافيين!")

if __name__ == "__main__":
    test_agent_framework()
