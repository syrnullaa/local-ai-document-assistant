from pathlib import Path
import tempfile
import requests
import chromadb
from pypdf import PdfReader
from docx import Document

OLLAMA_URL = "http://localhost:11434"

class DocumentAssistant:
    def __init__(self):
        self.client = chromadb.PersistentClient(path="./data/chroma")
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )

    def _extract_text(self, filename, content):
        suffix = Path(filename).suffix.lower()
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(content)
            temp_path = Path(tmp.name)
        try:
            if suffix == ".pdf":
                reader = PdfReader(str(temp_path))
                return "\n".join(page.extract_text() or "" for page in reader.pages)
            if suffix == ".docx":
                doc = Document(str(temp_path))
                return "\n".join(p.text for p in doc.paragraphs)
            if suffix in (".txt", ".md"):
                return content.decode("utf-8", errors="replace")
            raise ValueError("Неподдерживаемый формат")
        finally:
            temp_path.unlink(missing_ok=True)

    @staticmethod
    def _chunks(text, size=1100, overlap=180):
        text = " ".join(text.split())
        if not text:
            return []
        chunks, start = [], 0
        while start < len(text):
            end = min(start + size, len(text))
            chunks.append(text[start:end])
            if end == len(text):
                break
            start = end - overlap
        return chunks

    def _embed(self, texts):
        response = requests.post(
            f"{OLLAMA_URL}/api/embed",
            json={"model": "nomic-embed-text", "input": texts},
            timeout=180
        )
        response.raise_for_status()
        return response.json()["embeddings"]

    def add_documents(self, uploads):
        results = []
        for upload in uploads:
            try:
                text = self._extract_text(upload.name, upload.getvalue())
                chunks = self._chunks(text)
                if not chunks:
                    results.append((upload.name, "Ошибка: не удалось извлечь текст."))
                    continue
                # Удаляем предыдущие фрагменты этого файла, чтобы не плодить дубликаты.
                existing = self.collection.get(where={"source": upload.name})
                if existing["ids"]:
                    self.collection.delete(ids=existing["ids"])
                embeddings = self._embed(chunks)
                ids = [f"{upload.name}:{i}" for i in range(len(chunks))]
                self.collection.add(
                    ids=ids,
                    documents=chunks,
                    embeddings=embeddings,
                    metadatas=[{"source": upload.name, "chunk": i} for i in range(len(chunks))]
                )
                results.append((upload.name, f"Готово: добавлено фрагментов — {len(chunks)}."))
            except Exception as exc:
                results.append((upload.name, f"Ошибка: {exc}"))
        return results

    def ask(self, question, model="qwen2.5:7b"):
        if self.collection.count() == 0:
            return "Пока нет проиндексированных документов. Загрузите документы через боковую панель."

        query_embedding = self._embed([question])[0]
        found = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(5, self.collection.count()),
            include=["documents", "metadatas"]
        )
        docs = found.get("documents", [[]])[0]
        metas = found.get("metadatas", [[]])[0]
        if not docs:
            return "Не удалось найти подходящую информацию в документах."

        context = "\n\n".join(
            f"[Источник: {meta.get('source', 'неизвестно')}]\n{doc}"
            for doc, meta in zip(docs, metas)
        )
        prompt = f"""Ты — локальный ИИ-ассистент по работе с документами.
Отвечай на русском языке, ясно и по существу.
Используй только информацию из контекста ниже.
Если ответа в контексте нет, прямо скажи, что в загруженных документах такой информации не найдено.
Не выдумывай факты. По возможности указывай название источника.

КОНТЕКСТ:
{context}

ВОПРОС:
{question}

ОТВЕТ:"""

        response = requests.post(
            f"{OLLAMA_URL}/api/chat",
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "options": {"temperature": 0.2}
            },
            timeout=300
        )
        response.raise_for_status()
        return response.json()["message"]["content"]
