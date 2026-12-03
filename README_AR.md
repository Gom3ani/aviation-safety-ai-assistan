# Aviation Safety AI Assistant — Ready-to-Run Delivery

مشروع مساعد أكاديمي متخصص في Aviation Safety / Safety Management System (SMS)، يعتمد على **RAG** من قاعدة Chroma المقدمة، ويعيد الإجابة مع المصادر المسترجعة واسم الملف ورقم الصفحة المتاحين في الـ metadata.

> **حدود مهمة:** هذه نسخة تعليمية/أكاديمية وليست نظامًا معتمدًا لاتخاذ قرارات تشغيلية أو سلامة طيران فعلية. لا تستبدل اللوائح أو الإجراءات المعتمدة أو المختصين.

## محتويات الحزمة

- قاعدة Chroma الفعلية من ملف backup داخل `data/processed/knowledge_rag` (تُحفظ محليًا ولا تُرفع للمستودع العام).
- Collection: `aviation_safety_bge_m3_v1`.
- 1,014 record، dimension = 1,024، embedding model = `BAAI/bge-m3`.
- FastAPI: `GET /health`, `POST /query`, Swagger على `/docs`.
- Streamlit Chat UI تعرض الإجابة ومقاطع المصادر المسترجعة.
- Ollama adapter افتراضيًا لـ `qwen2.5:1.5b` مع `num_gpu=0` في كل طلب توليد.
- Notebook لاختبار 10 أسئلة استرجاع + نموذج تقييم يدوي.
- Pytest: happy path، health، و422 validation.

## طريقة التشغيل الموصى بها (WSL + Ollama على Windows)

### A) تشغيل Ollama على Windows ليستطيع WSL الوصول إليه

1. أغلق Ollama GUI إن كان يعمل؛ لا تشغل أكثر من Ollama server واحد على المنفذ 11434.
2. افتح Windows PowerShell في مجلد المشروع وشغّل:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\START_OLLAMA_FOR_WSL.ps1
```

اترك النافذة مفتوحة. السكريبت يضبط الاستماع على `0.0.0.0:11434` لتمكين WSL من الاتصال. اسمح بالوصول عبر Windows Firewall على الشبكة الخاصة فقط عند الحاجة، ولا تعرض المنفذ للإنترنت.

إذا كان Ollama يعمل بالفعل عبر تطبيق Windows، يمكنك بدلًا من ذلك ضبط `OLLAMA_HOST=0.0.0.0:11434` قبل تشغيله يدويًا. تأكد أن الموديل موجود:

```powershell
& "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" list
```

الموديل الافتراضي: `qwen2.5:1.5b`. لا حاجة لتنزيل 3B.

### B) تشغيل الـ Backend والواجهة داخل WSL

افتح WSL Terminal داخل مجلد المشروع ونفّذ:

```bash
chmod +x run_wsl.sh
./run_wsl.sh
```

السكريبت يعيد استخدام بيئة `~/Aviation-Safety-SMS-AI/.venv` إذا كانت متاحة، وإلا ينشئ `.venv` محلية، ثم يثبت المتطلبات ويشغل الخدمتين.

بعد التشغيل افتح:

- **واجهة المحادثة:** http://localhost:8501
- **FastAPI Swagger:** http://localhost:8000/docs
- **Health:** http://localhost:8000/health

اضغط `Ctrl+C` في Terminal لإيقاف الخدمتين.

### C) إعداد Ollama URL يدويًا إذا لم يتم اكتشاف Windows Gateway

أنشئ نسخة من `.env.example` باسم `.env`، ثم ضع عنوان Windows gateway من WSL في `OLLAMA_URL` مثل العنوان الذي سبق اختباره في بيئتك:

```env
OLLAMA_URL=http://172.30.48.1:11434
OLLAMA_MODEL=qwen2.5:1.5b
```

لا تستخدم العنوان السابق إذا تغيّر الـ gateway. اكتشف العنوان عبر:

```bash
ip route show default
```

### بديل التشغيل على Windows فقط

لو تريد تشغيل كل شيء على Windows (والموديل متاح على Windows Ollama)، شغّل `RUN_WINDOWS.bat`. أول مرة ستحتاج تثبيت Python dependencies، وقد يحتاج BGE-M3 إلى تنزيل model weights إذا لم تكن مخزنة في Windows cache. لذلك يفضّل WSL في بيئتك الحالية.

## أوامر الاختبار

من Terminal مفعّل به نفس البيئة الافتراضية:

```bash
python -m pytest -q
```

ثم اختبر الاتصال:

```bash
curl http://127.0.0.1:8000/health
```

واختبر سؤالًا:

```bash
curl -X POST http://127.0.0.1:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What are the four components of an SMS?","top_k":5}'
```

## Notebook والتقييم

افتح `notebooks/rag_pipeline.ipynb` وشغّله من أول خلية لآخر خلية. ينفذ فحص SQLite ويفتح collection ويجرب 10 أسئلة. سجل التقييم اليدوي في `data/evaluation/evaluation_questions.csv`:

- Retrieval relevance: هل المقاطع المسترجعة تجيب عن السؤال؟
- Grounded answer: هل كل معلومة في الإجابة مدعومة بالمصدر والصفحة؟
- Failure cases: اكتب سبب الإخفاق أو نقص المصادر.

## بنية المشروع

```text
Aviation_Safety_AI_Assistant/
├── api/main.py
├── src/{config,embeddings,retriever,generator,rag_pipeline}.py
├── frontend/app.py
├── data/processed/knowledge_rag/     # قاعدة Chroma المحلية، read-only
├── data/evaluation/evaluation_questions.csv
├── notebooks/rag_pipeline.ipynb
├── tests/test_api.py
├── scripts/run_all.py
├── run_wsl.sh
├── RUN_WINDOWS.bat
├── START_OLLAMA_FOR_WSL.ps1
├── requirements.txt
└── .env.example
```

## ملاحظات تقنية مهمة

1. قاعدة المعرفة تفتح للقراءة والاسترجاع فقط. الكود لا ينفذ `add`, `upsert`, `delete`, أو `reset`.
2. الـ embeddings تُنشأ باستخدام BGE-M3 على CPU لتتطابق مع البعد 1024 في قاعدة المعرفة.
3. كل طلب توليد إلى Ollama يحتوي `num_gpu=0` لتجنب مسار CUDA.
4. إذا تعذر Ollama، لا يخترع التطبيق إجابة؛ يعرض حالة تعذر التوليد ويظل يبيّن المصادر المسترجعة.
5. النموذج صغير نسبيًا؛ افحص العربية والمصطلحات والاستشهادات يدويًا قبل العرض. لا تعتبر طلاقة النموذج دليلًا على صحة المعلومة.
6. لا ترفع `.env`, `.venv`, corpus الخام، أو `data/processed/knowledge_rag` إلى GitHub العام.
7. `.gitignore` يستثني قاعدة المعرفة تلقائيًا. احتفظ بنسخة آمنة منها خارج Git.

## API Contract

`POST /query` body:

```json
{"question":"What are the four components of an SMS?","top_k":5}
```

Response keys: `answer`, `sources[]` (label, filename, page, category, excerpt), `generation_status`, `retrieval_status`, `elapsed_seconds`.

## Submission checklist

- [ ] تشغيل الواجهة والـ API على نفس الجهاز.
- [ ] `/health` يرجع الحالة وتفاصيل قاعدة المعرفة وOllama.
- [ ] `/query` يرجع إجابة ومصادر مع صفحات حقيقية.
- [ ] `pytest -q` ينجح.
- [ ] تشغيل Notebook كاملًا وتسجيل 10 نتائج تقييم على الأقل.
- [ ] إضافة Screenshots حقيقية من التطبيق بعد تشغيله.
- [ ] تسجيل Demo قصير يوضح سؤالًا، الإجابة، والمصادر.
- [ ] README و`.env.example` و`requirements.txt` مرفقة.
- [ ] GitHub عام بدون DB أو `.env` أو `.venv`.
