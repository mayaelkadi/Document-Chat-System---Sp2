# User Manual — Document Chatbot (RAG)

## 1. Purpose
This application lets users upload a document (PDF/DOC/DOCX) and ask questions about it. The system retrieves relevant parts of the document and generates answers based on those parts.

## 2. How to Run the Application

1) Ensure Docker + Docker Compose are installed.
2) From repository root:
docker-compose up -d --build

## 3. Main Features

- Upload documents in PDF, DOC, and DOCX format
- Automatic text extraction and document processing
- Semantic search using vector embeddings stored in ChromaDB
- Chat interface for asking questions about uploaded documents
- AI-generated answers using Google Gemini 2.0 Flash
- Page-specific questions (e.g., "What is on page 5?")
- Multi-document support (each conversation is linked to a selected document)
- English-only responses for consistent output
- Docker-based deployment support

## 4. Step-by-step Usage

### 4.1 Upload a Document

To use the chatbot, the user must first upload a document that will be processed and indexed.

Steps:
1. Open the frontend in the browser (http://localhost:3000).
2. Click the **Upload Document** button.
3. Select a supported file type:
   - PDF
   - DOC
   - DOCX
4. Wait until the system finishes processing the file.
5. After successful upload, the document becomes available for chat queries.

If the upload fails, the system displays an error message and the user can retry uploading the file.

---

### 4.2 Ask Questions About the Document

After a document is uploaded, the user can ask questions using the chat interface.

Steps:
1. Type a question into the chat input field.
2. Press the **Send** button (or press Enter).
3. The system performs semantic search in the document database.
4. Relevant parts of the document are retrieved automatically.
5. The chatbot generates an AI answer based on the retrieved content.
6. The response is displayed in the chat window.

Example questions:
- "Summarize the document"
- "What are the main topics?"
- "Explain the conclusion"
- "Create 10 questions about this document"
- "What is written on page 5?"

## Screens (User Interface)

### Upload Screen
![Upload screen](docs/screenshots/upload.png)

### Document Uploaded / Selected
![Uploaded document](docs/screenshots/upload_success.png)

### Example Answer Output
![Example answer](docs/screenshots/example_answer.png)
