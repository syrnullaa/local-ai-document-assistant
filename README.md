# Local AI Document Assistant

A local AI-powered assistant for working with documents and text-based information. The application allows users to upload documents, analyze their contents, find relevant information, and receive concise answers to questions using locally hosted language models.

The project is built with Python, Ollama, ChromaDB, and Streamlit. Its main advantage is that user documents are processed locally without sending them to external cloud-based AI services.

## Features

- Upload documents in PDF, DOCX, TXT, and Markdown formats.
- Automatically extract text from uploaded files.
- Split documents into smaller text segments (chunking).
- Create a local vector knowledge base.
- Perform semantic searches across document contents.
- Generate natural language responses using a local LLM.
- Customize system prompts and model context.
- Work with multiple documents simultaneously.
- Store indexes and processed data locally.

## Project Architecture

The application is built using the RAG (Retrieval-Augmented Generation) architecture.

### Main Workflow

1. The user uploads a document through the web interface.
2. The system extracts text from the file.
3. The extracted text is split into individual chunks.
4. Text embeddings are generated using an embedding model.
5. The chunks are stored in a local ChromaDB database.
6. When a question is submitted, a semantic search is performed.
7. The retrieved information is passed to a local language model through the Ollama API.
8. The model generates an answer based on the retrieved context.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Ollama | Running local language models |
| Qwen 2.5 | Answer generation |
| Nomic Embed Text | Generating text embeddings |
| ChromaDB | Local vector database |
| Streamlit | User interface |
| PyPDF | PDF document processing |
| python-docx | DOCX document processing |
| Requests | Communication with the Ollama API |

## Project Structure

```text
local-ai-document-assistant/
│
├── app.py                  # User interface
├── assistant.py            # Core AI assistant logic
├── requirements.txt        # Project dependencies
├── README.md               # Documentation
│
└── data/
    └── chroma/             # Local vector database
```

## Installation and Setup

### 1. Install Ollama

Download Ollama from the official website:

https://ollama.com/

### 2. Download the Models

```bash
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
```

### 3. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/local-ai-document-assistant.git

cd local-ai-document-assistant
```

### 4. Create a Virtual Environment

```bash
python -m venv venv
```

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
streamlit run app.py
```

After launching, the application will be available through a local Streamlit web interface.

## Security and Privacy

The project is designed to process user information locally.

- Documents are stored on the local computer.
- The vector database is stored locally.
- Requests to the language model are handled through the local Ollama API.
- Sending documents to third-party cloud-based AI services is not part of the application.

For complete isolation, additional network access restrictions should be configured, and the settings of the software being used should be reviewed.

## Current Limitations

- Text extraction is supported for PDFs containing a text layer. OCR for scanned documents has not yet been implemented.
- Answer quality depends on the selected language model.
- Processing large documents requires additional computing resources.
- User authentication and access control are not currently implemented.

## Future Improvements

- [ ] Add OCR support for scanned PDF documents.
- [ ] Implement AI conversation history.
- [ ] Add document comparison functionality.
- [ ] Export analysis results to DOCX and PDF.
- [ ] Improve the application interface.
- [ ] Support additional local language models.
- [ ] Optimize
