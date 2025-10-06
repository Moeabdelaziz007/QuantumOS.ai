# QuantumOS.ai Backend - Sprint 2: تعزيز النواة الذكية 🧠

## نظرة عامة
تم تطوير البنية الخلفية لـ QuantumOS.ai لدعم المحادثات المستمرة والسياق الذكي. هذا التحديث يحول النظام من "تفاعلي" إلى "استباقي وذكي" من خلال إضافة الذاكرة والسياق للمحادثات.

## الميزات الجديدة في Sprint 2

### 1. إدارة المحادثات (Conversation Management)
- **إنشاء محادثات جديدة**: `POST /v1/conversations`
- **استرجاع تاريخ المحادثة**: `GET /v1/conversations/{conversation_id}`
- **إضافة رسائل**: `POST /v1/conversations/{conversation_id}/messages`

### 2. البحث الذكي مع السياق
- **البحث المحسن**: `POST /v1/knowledge/query` مع دعم `conversation_id`
- **استخدام السياق**: النظام يستخدم آخر 5 رسائل من المحادثة لتحسين البحث
- **أسئلة المتابعة**: يمكن للمستخدم طرح أسئلة مثل "وماذا عن النقطة الثانية؟"

### 3. قاعدة البيانات المحسنة
تم إضافة جداول جديدة:
- `conversations`: تخزين معلومات المحادثات
- `messages`: تخزين الرسائل مع السياق الزمني

## نقاط النهاية الجديدة

### إنشاء محادثة جديدة
```http
POST /v1/conversations
Content-Type: application/json

{
  "identity_id": "123e4567-e89b-12d3-a456-426614174000",
  "title": "مناقشة حول الذكاء الاصطناعي"
}
```

### استرجاع تاريخ المحادثة
```http
GET /v1/conversations/{conversation_id}
```

### إضافة رسالة إلى المحادثة
```http
POST /v1/conversations/{conversation_id}/messages
Content-Type: application/json

{
  "role": "user",
  "content": "مرحباً، كيف حالك؟",
  "metadata": {}
}
```

### البحث مع السياق
```http
POST /v1/knowledge/query
Content-Type: application/json

{
  "identity_id": "123e4567-e89b-12d3-a456-426614174000",
  "query_text": "ما هي اهتماماتي المهنية؟",
  "conversation_id": "123e4567-e89b-12d3-a456-426614174001",
  "limit": 5,
  "threshold": 0.7
}
```

## التحسينات التقنية

### 1. منطق السياق الذكي
- النظام يجمع آخر 5 رسائل من المحادثة
- يدمج السياق مع السؤال الحالي
- يحسن دقة البحث باستخدام السياق

### 2. إدارة الذاكرة
- حفظ كل سؤال وجواب كرسائل مرتبطة
- ربط الرسائل بجلسات المحادثة
- استرجاع السياق عند الحاجة

### 3. تحسين الأداء
- فهرسة محسنة للبحث السريع
- تخزين مؤقت للسياق
- معالجة أخطاء محسنة

## مثال على الاستخدام

### سيناريو: محادثة ذكية
1. **إنشاء محادثة جديدة**:
   ```bash
   curl -X POST "http://localhost:8000/v1/conversations" \
        -H "Content-Type: application/json" \
        -d '{"identity_id": "user-123", "title": "مناقشة تقنية"}'
   ```

2. **إضافة رسالة المستخدم**:
   ```bash
   curl -X POST "http://localhost:8000/v1/conversations/conv-123/messages" \
        -H "Content-Type: application/json" \
        -d '{"role": "user", "content": "أريد أن أتعلم عن الذكاء الاصطناعي"}'
   ```

3. **البحث مع السياق**:
   ```bash
   curl -X POST "http://localhost:8000/v1/knowledge/query" \
        -H "Content-Type: application/json" \
        -d '{
          "identity_id": "user-123",
          "query_text": "ما هي أفضل الطرق للبدء؟",
          "conversation_id": "conv-123"
        }'
   ```

## التطوير المستقبلي

### Sprint 3: الواجهة الهولوغرافية
- دمج React Three Fiber
- عرض المحادثات في فضاء ثلاثي الأبعاد
- تجربة مكانية للمعرفة

### Sprint 4: الوكلاء المساعدين
- وكلاء فرعيين ذكيين
- أتمتة المهام
- تنفيذ الأوامر

## التشغيل

```bash
# تثبيت المتطلبات
pip install -r requirements.txt

# تشغيل الخادم
python main.py
```

## الاختبار

```bash
# اختبار نقاط النهاية
curl -X GET "http://localhost:8000/health"

# اختبار إنشاء هوية
curl -X POST "http://localhost:8000/v1/identity/create" \
     -H "Content-Type: application/json" \
     -d '{"llmId": "gpt-4", "dataStorageAddress": "https://storage.quantumos.ai/user123"}'
```

---

**المرحلة التالية**: تطوير الواجهة الأمامية لدعم المحادثات الذكية والتفاعل مع النظام المحسن.

**الهدف**: تحويل QuantumOS.ai من نظام "تفاعلي" إلى نظام "استباقي وذكي" يفهم السياق وينفذ المهام بذكاء.