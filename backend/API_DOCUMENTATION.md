# QuantumOS.ai API Documentation - Sprint 2

## نظرة عامة
تم تطوير API جديد لدعم المحادثات الذكية والسياق في QuantumOS.ai. هذا التحديث يضيف قدرات ذكية للنظام.

## نقاط النهاية الجديدة

### 1. إدارة المحادثات

#### إنشاء محادثة جديدة
```http
POST /v1/conversations
```

**المعاملات:**
```json
{
  "identity_id": "UUID",
  "title": "string (اختياري)"
}
```

**الاستجابة:**
```json
{
  "id": "UUID",
  "identity_id": "UUID", 
  "title": "string",
  "created_at": "datetime"
}
```

#### استرجاع تاريخ المحادثة
```http
GET /v1/conversations/{conversation_id}
```

**الاستجابة:**
```json
{
  "conversation_id": "UUID",
  "messages": [
    {
      "id": "UUID",
      "conversation_id": "UUID",
      "role": "user|assistant|system",
      "content": "string",
      "created_at": "datetime"
    }
  ],
  "total_count": "integer"
}
```

#### إضافة رسالة إلى المحادثة
```http
POST /v1/conversations/{conversation_id}/messages
```

**المعاملات:**
```json
{
  "role": "user|assistant|system",
  "content": "string",
  "metadata": "object (اختياري)"
}
```

**الاستجابة:**
```json
{
  "id": "UUID",
  "conversation_id": "UUID",
  "role": "string",
  "content": "string",
  "created_at": "datetime"
}
```

### 2. البحث المحسن مع السياق

#### البحث في المعرفة مع السياق
```http
POST /v1/knowledge/query
```

**المعاملات:**
```json
{
  "identity_id": "UUID",
  "query_text": "string",
  "conversation_id": "UUID (اختياري)",
  "limit": "integer (اختياري، افتراضي: 5)",
  "threshold": "float (اختياري، افتراضي: 0.7)"
}
```

**الاستجابة:**
```json
{
  "results": [
    {
      "id": "UUID",
      "content": "string",
      "similarity": "float",
      "metadata": "object"
    }
  ],
  "query_text": "string",
  "total_results": "integer"
}
```

## أمثلة على الاستخدام

### سيناريو 1: محادثة بسيطة
```bash
# 1. إنشاء هوية
curl -X POST "http://localhost:8000/v1/identity/create" \
     -H "Content-Type: application/json" \
     -d '{"llmId": "gpt-4", "dataStorageAddress": "https://storage.quantumos.ai/user123"}'

# 2. إنشاء محادثة
curl -X POST "http://localhost:8000/v1/conversations" \
     -H "Content-Type: application/json" \
     -d '{"identity_id": "USER_ID", "title": "محادثة تقنية"}'

# 3. إضافة رسالة المستخدم
curl -X POST "http://localhost:8000/v1/conversations/CONV_ID/messages" \
     -H "Content-Type: application/json" \
     -d '{"role": "user", "content": "مرحباً، أريد أن أتعلم عن الذكاء الاصطناعي"}'

# 4. البحث مع السياق
curl -X POST "http://localhost:8000/v1/knowledge/query" \
     -H "Content-Type: application/json" \
     -d '{
       "identity_id": "USER_ID",
       "query_text": "ما هي أفضل الطرق للبدء؟",
       "conversation_id": "CONV_ID"
     }'
```

### سيناريو 2: أسئلة المتابعة
```bash
# بعد إضافة رسالة المستخدم، يمكن طرح أسئلة المتابعة:

# سؤال المتابعة
curl -X POST "http://localhost:8000/v1/knowledge/query" \
     -H "Content-Type: application/json" \
     -d '{
       "identity_id": "USER_ID", 
       "query_text": "وماذا عن النقطة الثانية؟",
       "conversation_id": "CONV_ID"
     }'
```

## الميزات الذكية

### 1. السياق التلقائي
- النظام يجمع آخر 5 رسائل من المحادثة
- يدمج السياق مع السؤال الحالي
- يحسن دقة البحث باستخدام السياق

### 2. إدارة الذاكرة
- حفظ كل سؤال وجواب كرسائل مرتبطة
- ربط الرسائل بجلسات المحادثة
- استرجاع السياق عند الحاجة

### 3. معالجة الأخطاء
- معالجة محسنة للأخطاء
- رسائل خطأ واضحة باللغة العربية
- استجابة بديلة عند عدم توفر قاعدة البيانات

## رموز الحالة

- `200`: نجح الطلب
- `404`: لم يتم العثور على المورد
- `500`: خطأ في الخادم

## ملاحظات مهمة

1. **معرف المحادثة اختياري**: يمكن استخدام البحث بدون سياق
2. **السياق محدود**: يتم استخدام آخر 5 رسائل فقط
3. **الأداء**: البحث مع السياق قد يكون أبطأ قليلاً
4. **التوافق**: جميع نقاط النهاية القديمة تعمل كما هي

## التطوير المستقبلي

### Sprint 3: الواجهة الهولوغرافية
- دمج React Three Fiber
- عرض المحادثات في فضاء ثلاثي الأبعاد
- تجربة مكانية للمعرفة

### Sprint 4: الوكلاء المساعدين
- وكلاء فرعيين ذكيين
- أتمتة المهام
- تنفيذ الأوامر

---

**تاريخ التحديث**: Sprint 2 - تعزيز النواة الذكية  
**الإصدار**: 1.0.0  
**الحالة**: جاهز للإنتاج
