import streamlit as st
from pathlib import Path
from assistant import DocumentAssistant

st.set_page_config(page_title="Локальный ИИ-ассистент", page_icon="📚", layout="wide")
st.title("📚 Локальный ИИ-ассистент")
st.caption("Обработка документов на вашем компьютере с помощью Ollama")

@st.cache_resource
def get_assistant():
    return DocumentAssistant()

assistant = get_assistant()

with st.sidebar:
    st.header("Настройки")
    model = st.text_input("Модель Ollama", value="qwen2.5:7b")
    st.caption("Модель должна быть предварительно загружена через Ollama.")
    st.divider()
    st.subheader("Добавить документы")
    uploads = st.file_uploader(
        "Выберите PDF, DOCX, TXT или MD",
        type=["pdf", "docx", "txt", "md"],
        accept_multiple_files=True
    )
    if st.button("Обработать документы", use_container_width=True):
        if not uploads:
            st.warning("Сначала выберите документы.")
        else:
            with st.spinner("Читаю документы и создаю локальный индекс..."):
                results = assistant.add_documents(uploads)
            for name, result in results:
                if result.startswith("Ошибка"):
                    st.error(f"{name}: {result}")
                else:
                    st.success(f"{name}: {result}")
    st.divider()
    st.caption("Индекс хранится локально в папке ./data/chroma.")

if "history" not in st.session_state:
    st.session_state.history = []

for item in st.session_state.history:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])

question = st.chat_input("Задайте вопрос по загруженным документам...")
if question:
    st.session_state.history.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Ищу информацию и формирую ответ..."):
            try:
                answer = assistant.ask(question, model=model)
            except Exception as exc:
                answer = f"Не удалось получить ответ: {exc}\n\nПроверьте, запущена ли Ollama и загружена ли модель."
            st.markdown(answer)
    st.session_state.history.append({"role": "assistant", "content": answer})
