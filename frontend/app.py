from __future__ import annotations
import os
import requests
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(page_title="Aviation Safety AI", page_icon="✈️", layout="wide")
st.title("✈️ Aviation Safety AI Assistant")
st.caption("مساعد أكاديمي لسلامة الطيران — الإجابات تعتمد على مقاطع مسترجعة من قاعدة المعرفة وتعرض المصادر المتاحة.")

with st.sidebar:
    st.subheader("حالة النظام")
    try:
        h = requests.get(f"{API_BASE_URL}/health", timeout=4)
        h.raise_for_status()
        health = h.json()
        st.success("Backend متصل" if health.get("status") == "ok" else "Backend يعمل بوضع محدود")
        details = health.get("details") or {}
        kb = details.get("knowledge_base") or {}
        llm = details.get("llm") or {}
        if kb:
            st.write(f"Knowledge chunks: **{kb.get('count', '—')}**")
            st.write(f"Collection: `{kb.get('collection', '—')}`")
        if llm:
            st.write(f"Ollama: **{'متصل' if llm.get('available') else 'غير متصل'}**")
            st.write(f"Model: `{llm.get('model', '—')}`")
            if llm.get("available") and not llm.get("model_installed"):
                st.warning("الموديل غير ظاهر في Ollama tags. تأكد من اسمه.")
    except Exception as exc:
        st.error(f"تعذر الاتصال بالـ Backend: {exc}")
    st.divider()
    top_k = st.slider("عدد المصادر المسترجعة", min_value=1, max_value=8, value=5)
    st.caption("النظام لا يُعد بديلًا عن الإجراءات التشغيلية المعتمدة أو مراجعة مختص سلامة الطيران.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander(f"المصادر المسترجعة ({len(message['sources'])})"):
                for source in message["sources"]:
                    page = f" — Page {source['page']}" if source.get("page") is not None else ""
                    st.markdown(f"**[{source['label']}] {source.get('filename') or 'Unknown'}{page}**")
                    if source.get("category"):
                        st.caption(source["category"])
                    if source.get("excerpt"):
                        st.write(source["excerpt"])

question = st.chat_input("اكتب سؤالك عن Aviation Safety أو SMS أو ICAO...")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("بيتم البحث في قاعدة المعرفة وتحضير الإجابة..."):
            try:
                response = requests.post(
                    f"{API_BASE_URL}/query",
                    json={"question": question, "top_k": top_k},
                    timeout=360,
                )
                response.raise_for_status()
                payload = response.json()
                answer = payload.get("answer", "لم تصل إجابة.")
                st.markdown(answer)
                status = payload.get("generation_status")
                if status == "unavailable":
                    st.warning("تم استرجاع المصادر، لكن خدمة توليد الإجابة غير متاحة حاليًا.")
                sources = payload.get("sources", [])
                if sources:
                    with st.expander(f"المصادر المسترجعة ({len(sources)})", expanded=True):
                        for source in sources:
                            page = f" — Page {source['page']}" if source.get("page") is not None else ""
                            st.markdown(f"**[{source['label']}] {source.get('filename') or 'Unknown'}{page}**")
                            if source.get("category"):
                                st.caption(source["category"])
                            if source.get("excerpt"):
                                st.write(source["excerpt"])
                st.caption(f"Retrieval + generation time: {payload.get('elapsed_seconds', '—')} sec")
                st.session_state.messages.append({"role": "assistant", "content": answer, "sources": sources})
            except requests.HTTPError as exc:
                detail = exc.response.text[:1000] if exc.response is not None else str(exc)
                message = f"حصل خطأ من الـ Backend: {detail}"
                st.error(message)
                st.session_state.messages.append({"role": "assistant", "content": message})
            except requests.RequestException as exc:
                message = f"مش قادر أوصل للـ Backend: {exc}"
                st.error(message)
                st.session_state.messages.append({"role": "assistant", "content": message})
