# Document Chat System

A multi-user document chatbot powered by RAG (Retrieval-Augmented Generation). Users can create projects, upload multiple PDFs, and interact with them through a conversational interface.

## Features

**Core Functionality**
- Multi-user authentication (simple username-based)
- Project-based document organization
- Bulk PDF/DOC/DOCX upload
- Intelligent RAG across all documents in a project
- Source attribution with page numbers
- ChatGPT-style dark theme interface

**Technical Stack**
- Backend: FastAPI, ChromaDB, SQLAlchemy, Google Gemini 2.0
- Frontend: React, Axios
- Storage: SQLite database, ChromaDB vector store
- Deployment: Docker Compose

## Quick Start

### Prerequisites

- Docker and Docker Compose installed
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))
- OpenAI API key (optional, for better embeddings)

### Setup

1. Clone the repository:
```bash
git clone https://gitlab.fit.cvut.cz/karsayli/sp2.git
cd sp2
```

2. Create `.env` file in the root directory:
```bash
GOOGLE_API_KEY=your_google_api_key_here
OPENAI_API_KEY=your_openai_api_key_here  # Optional
```

3. Start the application:
```bash
docker-compose up -d --build
```

4. Access the application:
- Frontend: http://localhost
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### First Time Use

1. Navigate to http://localhost
2. Enter any username to login (no password required)
3. Click "New Project" to create a project
4. Upload multiple PDFs when creating the project
5. Wait for processing (progress shown in UI)
6. Start asking questions about your documents

## Usage

### Managing Projects

**Create Project:**
- Click "New Project" button
- Enter project name and description
- Upload multiple PDF/DOC/DOCX files
- Files are processed and indexed automatically

**Chat with Documents:**
- Select a project from the list
- Ask questions in natural language
- System searches all documents in the project
- Responses include source references with page numbers
- Click source badges to view PDF at specific pages

**View Documents:**
- Double-click any document in the sidebar to view
- Click source badges in chat to jump to relevant pages
- Press ESC or click outside to close viewer

### Migration

If you have existing documents from the old system:

```bash
docker-compose exec backend python -m app.migrations.migrate_existing_documents
```

This creates a "Guest" user and "Default Project" with your existing documents.

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI application
│   │   ├── models/
│   │   │   ├── database.py            # SQLAlchemy config
│   │   │   ├── tables.py              # Database models
│   │   │   └── schemas.py             # Pydantic schemas
│   │   ├── routers/
│   │   │   ├── auth.py                # Authentication endpoints
│   │   │   ├── projects.py            # Project CRUD
│   │   │   ├── documents.py           # Document serving
│   │   │   ├── chat.py                # Chat endpoints
│   │   │   └── imports.py             # External imports
│   │   ├── services/
│   │   │   ├── document_processor.py  # PDF processing & embeddings
│   │   │   ├── rag_service.py         # RAG logic
│   │   │   └── import_service.py      # Import orchestration
│   │   └── migrations/
│   │       └── migrate_existing_documents.py
│   ├── data/                          # SQLite database
│   ├── uploads/                       # Uploaded files
│   ├── chroma_db/                     # Vector database
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.js                     # Main routing
│   │   └── components/
│   │       ├── Login.js               # Login page
│   │       ├── ProjectList.js         # Project selection
│   │       ├── ProjectWorkspace.js    # Chat interface
│   │       └── PDFViewer.js           # PDF viewer modal
│   ├── package.json
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml
└── README.md
```

## API Endpoints

### Authentication
- `POST /api/auth/login` - Login with username
- `POST /api/auth/logout` - Destroy session
- `GET /api/auth/me` - Get current user info

### Projects
- `GET /api/projects/` - List user's projects
- `POST /api/projects/` - Create project (supports bulk upload)
- `GET /api/projects/{id}` - Get project details
- `PUT /api/projects/{id}` - Update project
- `DELETE /api/projects/{id}` - Delete project

### Chat
- `POST /api/chat/` - Send message (searches all docs in project)
- `GET /api/chat/conversation/{id}` - Get conversation history

### Documents
- `GET /api/documents/{id}/file` - Serve document file
- `GET /api/documents/list` - List all documents

## Docker Commands

**Start services:**
```bash
docker-compose up -d
```

**Stop services:**
```bash
docker-compose down
```

**View logs:**
```bash
docker-compose logs -f
docker-compose logs -f backend  # Backend only
docker-compose logs -f frontend # Frontend only
```

**Rebuild after code changes:**
```bash
docker-compose up -d --build
```

**Reset everything:**
```bash
docker-compose down -v
rm -rf backend/data backend/uploads backend/chroma_db
docker-compose up -d --build
```

**Access backend shell:**
```bash
docker-compose exec backend bash
```

## Configuration

### Environment Variables

**Required:**
- `GOOGLE_API_KEY` - Google Gemini API key for chat responses

**Optional:**
- `OPENAI_API_KEY` - OpenAI API key for better embeddings (falls back to sentence-transformers)

### Database

- **SQLite**: User accounts, projects, documents, sessions
- **ChromaDB**: Vector embeddings for semantic search

Data persists in mounted volumes:
- `backend/data/app.db` - SQLite database
- `backend/chroma_db/` - Vector store
- `backend/uploads/` - Uploaded files

## Architecture

### Authentication
Simple session-based authentication with 30-day expiration. No passwords required (demo setup).

### Document Processing
1. Upload: Files saved with UUID prefix to avoid conflicts
2. Extraction: PyMuPDF for PDFs, python-docx for Word documents
3. Chunking: Smart recursive splitting with overlap
4. Embedding: OpenAI or sentence-transformers
5. Storage: ChromaDB with project_id metadata

### RAG Pipeline
1. User asks question in project context
2. Query preprocessed and embedded
3. Vector search across all documents in project
4. Top chunks retrieved and filtered by relevance
5. Context + query sent to Gemini 2.0 Flash
6. Response generated with source attribution

## Troubleshooting

**Containers won't start:**
```bash
docker-compose ps              # Check status
docker-compose logs -f         # View logs
docker info                    # Verify Docker is running
```

**Port conflicts:**
```bash
# Backend (8000)
lsof -i :8000
# Frontend (80)
lsof -i :80
```

**Database issues:**
```bash
# Reset database
docker-compose down
rm -rf backend/data
docker-compose up -d
```

**Permission errors:**
```bash
sudo chown -R $USER:$USER backend/uploads backend/chroma_db backend/data
```

**PDF viewer not working:**
- Ensure backend is serving with `Content-Disposition: inline`
- Check browser console for CORS errors
- Verify document exists in database

**Session expired:**
- Sessions last 30 days
- Login again to create new session
- Check backend logs for database errors

## Development

**Run without Docker:**

Backend:
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:
```bash
cd frontend
npm install
npm start
```
