# Document Chatbot

A complete RAG (Retrieval-Augmented Generation) system with a chatbot interface. Users can upload documents (PDF, DOC, DOCX) and interact with them through a conversational interface powered by Google Gemini 2.0 Flash.

**Created by: Aylin Kars**

## Quick Start

1. **Clone and configure:**
   ```bash
   git clone https://gitlab.fit.cvut.cz/karsayli/sp2.git
   cd sp2
   cp backend/.env.example backend/.env
   # Edit backend/.env and add your GOOGLE_API_KEY
   ```

2. **Start with Docker Compose:**
   ```bash
   docker-compose up -d --build
   ```

3. **Access:**
   - Frontend: http://localhost
   - Backend API: http://localhost:8000

## Features

- 📄 **Document Upload**: Support for PDF, DOC, and DOCX files
- 🔍 **Vector Search**: ChromaDB for efficient semantic search
- 🤖 **Smart Chatbot**: Ask questions and get answers based on your documents
- ⚡ **FastAPI Backend**: High-performance async API
- ⚛️ **React Frontend**: Modern, responsive UI
- 📄 **Page-specific Queries**: Ask about specific pages (e.g., "what is on page 5")
- 💬 **ChatGPT-like Interface**: Natural conversation support
- 🧠 **Gemini 2.0 Flash**: Powered by Google's Gemini AI for intelligent responses
- 🔄 **Smart Query Processing**: Automatic query preprocessing for better document retrieval
- 📚 **Multi-document Support**: Process and query multiple documents
- 🌐 **English-only Responses**: All responses are in English for consistency
- 🎯 **Document Filtering**: Each conversation is tied to a specific document

## Project Structure

```
.
├── backend/           # FastAPI backend
│   ├── app/
│   │   ├── main.py
│   │   ├── models/
│   │   ├── routers/
│   │   └── services/
│   └── requirements.txt
├── frontend/          # React frontend
│   ├── src/
│   ├── public/
│   └── package.json
└── README.md
```

## Setup Instructions

### Prerequisites

- **Docker**: Version 20.10 or higher ([Install Docker](https://docs.docker.com/get-docker/))
- **Docker Compose**: Version 1.29 or higher (included with Docker Desktop)
- **Git**: For cloning the repository

### Step 1: Clone the Repository

```bash
git clone https://gitlab.fit.cvut.cz/karsayli/sp2.git
cd sp2
```

### Step 2: Configure Environment

```bash
cp backend/.env.example backend/.env
```

Edit `backend/.env` and add your API keys:
```bash
GOOGLE_API_KEY=your-google-api-key-here
OPENAI_API_KEY=your-openai-api-key-here  # Optional, for embeddings
```

**API Keys:**
- **GOOGLE_API_KEY** (Required): Required for Gemini 2.0 Flash chat responses. Get it from [Google AI Studio](https://makersuite.google.com/app/apikey)
- **OPENAI_API_KEY** (Optional): For better embeddings. If not set, sentence-transformers will be used as fallback.

### Step 3: Build and Start Services

```bash
docker-compose up -d --build
```

This starts both the backend and frontend containers. The first build may take a few minutes.

### Step 4: Verify

```bash
# Check container status
docker-compose ps

# Check logs
docker-compose logs -f

# Test health endpoint
curl http://localhost:8000/api/health
```

**Access:**
- Frontend: http://localhost
- Backend API: http://localhost:8000

### Managing Services

```bash
# Stop all services
docker-compose down

# Restart services
docker-compose restart

# Rebuild after code changes
docker-compose up -d --build

# View logs for a specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

## Usage

1. **Start Services**: Run `docker-compose up -d` (see Setup Instructions above)
2. **Open the App**: Navigate to http://localhost in your browser
3. **Upload a Document**: Click the "Upload Document" button and select a PDF, DOC, or DOCX file
4. **Wait for Processing**: The document will be processed and indexed (this may take a moment)
5. **Start Chatting**: Type questions about your document in the chat interface
6. **Get Answers**: The system will retrieve relevant information from your document and generate intelligent responses using Gemini AI

### Example Queries

- "What does the PDF say?"
- "Summarize the document"
- "What is on page 5?"
- "Create 10 questions about this document"
- "What are the main topics?"

## API Endpoints

### Documents
- `POST /api/documents/upload` - Upload and process a document
- `GET /api/documents/list` - List processed documents

### Chat
- `POST /api/chat/` - Send a chat message
- `GET /api/chat/conversation/{conversation_id}` - Get conversation history

## Technologies Used

### Backend
- **FastAPI**: Modern, fast web framework
- **ChromaDB**: Vector database for embeddings
- **PyMuPDF (fitz)**: High-quality PDF text extraction
- **python-docx**: DOCX text extraction
- **Google Gemini 2.0 Flash**: AI chat generation (primary)
- **OpenAI API** (optional): For embeddings and chat generation fallback
- **sentence-transformers** (fallback): Local embeddings model

### Frontend
- **React**: UI library
- **Axios**: HTTP client
- **CSS3**: Modern styling

## Notes

- Documents are processed and stored in a local ChromaDB instance (`backend/chroma_db/`)
- Conversations are stored in memory (not persisted across server restarts)
- Uploaded files are temporarily stored in `backend/uploads/` directory
- The system uses smart query preprocessing to better understand user questions
- All responses are in English only
- Each conversation is tied to a specific document for accurate answers

## Troubleshooting

### Docker Issues
- Ensure Docker and Docker Compose are installed and running: `docker info`
- Check container status: `docker-compose ps`
- View logs for errors: `docker-compose logs -f`
- Rebuild containers from scratch: `docker-compose down && docker-compose up -d --build`

### Backend Issues
- Check backend logs: `docker-compose logs -f backend`
- Verify port 8000 is not in use by another process
- Verify file permissions for uploads directory

### Frontend Issues
- Check frontend logs: `docker-compose logs -f frontend`
- Verify port 80 is not in use by another process

### Embedding Issues
- If OpenAI API is not available, sentence-transformers will be used automatically
- First run may take longer as models are downloaded
- Ensure `.env` file exists in `backend/` directory with `GOOGLE_API_KEY`

### Chat Issues
- Make sure Gemini API key is set in `.env` file
- Check backend logs: `docker-compose logs -f backend`
- All responses will be in English regardless of question language

## License

MIT License - Created by Aylin Kars
