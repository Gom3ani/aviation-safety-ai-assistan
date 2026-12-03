# حالة المشروع عند تجهيز الحزمة

## تم تضمينه والتحقق منه
- قاعدة Chroma من ملف backup الذي رفعه المستخدم.
- SQLite `integrity_check = ok` عند الفحص.
- Collection: `aviation_safety_bge_m3_v1`.
- Database dimension metadata = 1024.
- جدول embeddings في SQLite يحتوي 1,014 سجلًا.
- كود API، RAG pipeline، Streamlit frontend، Notebook، واختبارات.

## يحتاج تشغيلًا على جهاز المستخدم
- تثبيت المكتبات في بيئة Python المحلية.
- التأكد من أن BGE-M3 موجود في Hugging Face cache أو تنزيله أول مرة.
- تشغيل Ollama مع `qwen2.5:1.5b` وإتاحة الاتصال من WSL.
- تنفيذ اختبار semantic retrieval وLLM على جهاز المستخدم؛ لم يمكن تشغيل Chroma/SentenceTransformers في بيئة بناء الحزمة هنا لأن تثبيت الحزم الخارجية غير متاح في بيئة التنفيذ.
- تسجيل screenshots والفيديو بعد التشغيل الفعلي.

## قيد معروف
Qwen2.5 1.5B نجح سابقًا في إرجاع استجابة عند `num_gpu=0`، لكن جودة العربية ليست مضمونة. تم ضبط prompt صريح للعربية وإظهار المصادر بشكل منفصل اعتمادًا على metadata الحقيقية.
