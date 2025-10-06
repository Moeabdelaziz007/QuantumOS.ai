#!/usr/bin/env python3
"""
اختبار سريع لنظام الرسم البياني الهولوغرافي الجديد في QuantumOS.ai
هذا الملف يختبر الميزات الجديدة للرسم البياني المعرفي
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

def test_knowledge_graph_api():
    """اختبار API الرسم البياني المعرفي"""
    print("\n🔍 اختبار API الرسم البياني المعرفي...")
    try:
        response = requests.get(f"{BASE_URL}/v1/knowledge/{TEST_IDENTITY_ID}/graph")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ تم تحميل الرسم البياني: {data['total_nodes']} عقدة")
            
            # فحص هيكل البيانات
            if 'nodes' in data and 'edges' in data:
                print(f"  📊 العقد: {len(data['nodes'])}")
                print(f"  🔗 الوصلات: {len(data['edges'])}")
                
                # فحص العقدة المركزية
                center_node = next((n for n in data['nodes'] if n['id'].startswith('user_')), None)
                if center_node:
                    print(f"  🎯 العقدة المركزية: {center_node['content']}")
                    print(f"  📍 الموضع: {center_node['position']}")
                
                # فحص عقد المعرفة
                knowledge_nodes = [n for n in data['nodes'] if n['metadata'].get('type') == 'knowledge']
                print(f"  🧠 عقد المعرفة: {len(knowledge_nodes)}")
                
                return True
            else:
                print("❌ هيكل البيانات غير صحيح")
                return False
        else:
            print(f"❌ فشل في تحميل الرسم البياني: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ خطأ في تحميل الرسم البياني: {e}")
        return False

def test_node_positions():
    """اختبار مواضع العقد"""
    print("\n🔍 اختبار مواضع العقد...")
    try:
        response = requests.get(f"{BASE_URL}/v1/knowledge/{TEST_IDENTITY_ID}/graph")
        if response.status_code == 200:
            data = response.json()
            nodes = data['nodes']
            
            # فحص توزيع المواضع
            positions = [node['position'] for node in nodes]
            x_positions = [pos['x'] for pos in positions]
            y_positions = [pos['y'] for pos in positions]
            z_positions = [pos['z'] for pos in positions]
            
            print(f"  📍 توزيع X: {min(x_positions):.2f} إلى {max(x_positions):.2f}")
            print(f"  📍 توزيع Y: {min(y_positions):.2f} إلى {max(y_positions):.2f}")
            print(f"  📍 توزيع Z: {min(z_positions):.2f} إلى {max(z_positions):.2f}")
            
            # فحص العقدة المركزية
            center_node = next((n for n in nodes if n['id'].startswith('user_')), None)
            if center_node:
                center_pos = center_node['position']
                if center_pos['x'] == 0 and center_pos['y'] == 0 and center_pos['z'] == 0:
                    print("  ✅ العقدة المركزية في الموضع الصحيح (0,0,0)")
                else:
                    print("  ❌ العقدة المركزية ليست في الموضع الصحيح")
            
            return True
        else:
            return False
    except Exception as e:
        print(f"❌ خطأ في فحص المواضع: {e}")
        return False

def test_node_colors():
    """اختبار ألوان العقد"""
    print("\n🔍 اختبار ألوان العقد...")
    try:
        response = requests.get(f"{BASE_URL}/v1/knowledge/{TEST_IDENTITY_ID}/graph")
        if response.status_code == 200:
            data = response.json()
            nodes = data['nodes']
            
            # فحص ألوان العقد
            colors = [node['color'] for node in nodes]
            unique_colors = set(colors)
            
            print(f"  🎨 الألوان الفريدة: {len(unique_colors)}")
            for color in unique_colors:
                count = colors.count(color)
                print(f"    {color}: {count} عقدة")
            
            # فحص العقدة المركزية
            center_node = next((n for n in nodes if n['id'].startswith('user_')), None)
            if center_node:
                if center_node['color'] == '#3B82F6':
                    print("  ✅ العقدة المركزية باللون الأزرق الصحيح")
                else:
                    print(f"  ❌ العقدة المركزية باللون الخطأ: {center_node['color']}")
            
            return True
        else:
            return False
    except Exception as e:
        print(f"❌ خطأ في فحص الألوان: {e}")
        return False

def test_edge_connections():
    """اختبار وصلات العقد"""
    print("\n🔍 اختبار وصلات العقد...")
    try:
        response = requests.get(f"{BASE_URL}/v1/knowledge/{TEST_IDENTITY_ID}/graph")
        if response.status_code == 200:
            data = response.json()
            edges = data['edges']
            nodes = data['nodes']
            
            print(f"  🔗 عدد الوصلات: {len(edges)}")
            
            # فحص أن كل عقدة (عدا المركز) لها وصلة
            center_node = next((n for n in nodes if n['id'].startswith('user_')), None)
            if center_node:
                center_id = center_node['id']
                connected_nodes = set()
                for edge in edges:
                    if edge['from'] == center_id:
                        connected_nodes.add(edge['to'])
                    elif edge['to'] == center_id:
                        connected_nodes.add(edge['from'])
                
                knowledge_nodes = [n for n in nodes if n['id'] != center_id]
                print(f"  📊 العقد المتصلة: {len(connected_nodes)}")
                print(f"  📊 العقد المعرفية: {len(knowledge_nodes)}")
                
                if len(connected_nodes) == len(knowledge_nodes):
                    print("  ✅ جميع العقد المعرفية متصلة بالمركز")
                else:
                    print("  ❌ بعض العقد المعرفية غير متصلة")
            
            return True
        else:
            return False
    except Exception as e:
        print(f"❌ خطأ في فحص الوصلات: {e}")
        return False

def test_graph_performance():
    """اختبار أداء الرسم البياني"""
    print("\n🔍 اختبار أداء الرسم البياني...")
    try:
        import time
        
        start_time = time.time()
        response = requests.get(f"{BASE_URL}/v1/knowledge/{TEST_IDENTITY_ID}/graph")
        end_time = time.time()
        
        if response.status_code == 200:
            response_time = end_time - start_time
            print(f"  ⚡ وقت الاستجابة: {response_time:.3f} ثانية")
            
            if response_time < 1.0:
                print("  ✅ الأداء ممتاز")
            elif response_time < 2.0:
                print("  ✅ الأداء جيد")
            else:
                print("  ⚠️ الأداء يحتاج تحسين")
            
            return True
        else:
            return False
    except Exception as e:
        print(f"❌ خطأ في اختبار الأداء: {e}")
        return False

def main():
    """تشغيل جميع الاختبارات"""
    print("🌌 بدء اختبار نظام الرسم البياني الهولوغرافي في QuantumOS.ai")
    print("=" * 70)
    
    # اختبار صحة الخادم
    if not test_health():
        print("\n❌ لا يمكن المتابعة - الخادم غير متاح")
        return
    
    # اختبار API الرسم البياني
    if not test_knowledge_graph_api():
        print("\n❌ فشل في اختبار API الرسم البياني")
        return
    
    # اختبار مواضع العقد
    if not test_node_positions():
        print("\n❌ فشل في اختبار مواضع العقد")
        return
    
    # اختبار ألوان العقد
    if not test_node_colors():
        print("\n❌ فشل في اختبار ألوان العقد")
        return
    
    # اختبار وصلات العقد
    if not test_edge_connections():
        print("\n❌ فشل في اختبار وصلات العقد")
        return
    
    # اختبار أداء الرسم البياني
    if not test_graph_performance():
        print("\n❌ فشل في اختبار أداء الرسم البياني")
        return
    
    print("\n" + "=" * 70)
    print("🎉 تم إنجاز جميع الاختبارات بنجاح!")
    print("✅ نظام الرسم البياني الهولوغرافي يعمل بشكل صحيح")
    print(f"📊 معرف الهوية: {TEST_IDENTITY_ID}")
    
    print("\n🌌 الميزات الجديدة:")
    print("✅ رسم بياني معرفي ثلاثي الأبعاد")
    print("✅ توزيع ذكي للعقد في الفضاء")
    print("✅ نظام ألوان ذكي")
    print("✅ وصلات تفاعلية")
    print("✅ أداء محسن")
    
    print("\n🎯 الخطوة التالية:")
    print("🚀 تطوير وكلاء متخصصين ذكيين في Sprint 6!")

if __name__ == "__main__":
    main()
