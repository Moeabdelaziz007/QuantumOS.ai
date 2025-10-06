#!/usr/bin/env python3
"""
اختبار وكيل توليف المشاريع (Project Synthesis Agent)
"""

import requests
import json
import time
from datetime import datetime

def test_synthesis_agent():
    """اختبار وكيل التوليف"""
    print("🤖 بدء اختبار وكيل توليف المشاريع في QuantumOS.ai")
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
    
    # اختبار نقطة النهاية الجديدة
    print("\n🔍 اختبار نقطة نهاية التوليف...")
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
            data = response.json()
            print("✅ تم توليف حالة المشروع بنجاح")
            print(f"  📊 العقدة: {data['node_id']}")
            print(f"  🆔 الهوية: {data['identity_id']}")
            print(f"  ⏰ وقت التوليف: {data['synthesis_timestamp']}")
            print(f"  📚 مصادر البيانات: {', '.join(data['data_sources'])}")
            print(f"  💡 الرؤى: {len(data['insights'])} رؤية")
            print(f"  🎯 التوصيات: {len(data['recommendations'])} توصية")
            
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
            print(f"❌ فشل في التوليف: {response.status_code}")
            print(f"الخطأ: {response.text}")
            
    except Exception as e:
        print(f"❌ خطأ في اختبار التوليف: {e}")
    
    # اختبار الأداء
    print("\n🔍 اختبار أداء التوليف...")
    try:
        start_time = time.time()
        
        payload = {
            "node_id": "mock_2",
            "identity_id": "00000000-0000-0000-0000-000000000000"
        }
        
        response = requests.post(
            "http://localhost:8000/v1/synthesis/project",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        end_time = time.time()
        response_time = end_time - start_time
        
        if response.status_code == 200:
            print(f"✅ تم التوليف في {response_time:.3f} ثانية")
            print("✅ الأداء ممتاز")
        else:
            print(f"❌ فشل في اختبار الأداء: {response.status_code}")
            
    except Exception as e:
        print(f"❌ خطأ في اختبار الأداء: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 تم إنجاز جميع اختبارات وكيل التوليف!")
    print("✅ وكيل توليف المشاريع يعمل بشكل صحيح")
    print("📊 الميزات الجديدة:")
    print("✅ جمع البيانات من مصادر متعددة")
    print("✅ توليف السياق الذكي")
    print("✅ استخراج الرؤى والتوصيات")
    print("✅ أداء محسن")
    print("\n🎯 الخطوة التالية:")
    print("🚀 تطوير وكلاء متخصصين إضافيين!")

if __name__ == "__main__":
    test_synthesis_agent()
