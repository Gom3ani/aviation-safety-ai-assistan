# تقرير التحقق من حزمة التسليم

## فحوصات تمت في بيئة بناء الحزمة

| الفحص | النتيجة |
|---|---|
| SQLite `PRAGMA integrity_check` | `ok` |
| Collection name | `aviation_safety_bge_m3_v1` |
| Records in Chroma SQLite | 1,014 |
| Stored vector dimension metadata | 1,024 |
| Python compile check (`compileall`) | Passed |
| API tests | 3 passed |
| Notebook JSON structure | Valid, 14 cells |

## اختبارات API

- `GET /health` مع pipeline mock — Passed
- `POST /query` happy path مع مصدر واسم صفحة — Passed
- `POST /query` validation لطلب غير صالح ويرجع 422 — Passed

## ما لم يتمكن بيئة البناء من تنفيذه

لم تتوفر إمكانية تثبيت `chromadb` و`sentence-transformers` من PyPI في بيئة بناء الملفات بسبب عدم توفر اتصال الشبكة فيها؛ لذلك لم يتم تنفيذ استعلام semantic فعلي على Chroma داخل بيئة البناء هذه، ولم يتم إجراء اختبار Ollama من خلالها. قاعدة البيانات نفسها فُحصت باستخدام SQLite. يلزم تنفيذ التشغيل النهائي من `run_wsl.sh` على جهاز المستخدم.
