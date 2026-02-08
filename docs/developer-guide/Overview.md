# Developer Guide - Overview

Welcome to the developer documentation for the Document Chat System.

---

## Introduction

This system is a project-based document chat application using RAG (Retrieval-Augmented Generation) to provide intelligent question answering across multiple documents. Built with FastAPI, React, SQLite, and ChromaDB.

---

## Technology Stack

### Backend

- **Framework:** FastAPI 0.104+
- **Language:** Python 3.11+
- **Database:** SQLite with SQLAlchemy ORM
- **Vector Database:** ChromaDB 0.4.18+
- **AI/ML:**
  - Google Gemini 2.0 Flash (chat responses)
  - OpenAI or Sentence-Transformers (embeddings)
- **Document Processing:**
  - PyMuPDF (PDF extraction)
  - python-docx (Word documents)

### Frontend

- **Framework:** React 18
- **HTTP Client:** Axios
- **Styling:** Custom CSS (ChatGPT-inspired dark theme)
- **Build Tool:** Create React App

### Deployment

- **Containerization:** Docker & Docker Compose
- **Web Server:** Nginx (for frontend)
- **ASGI Server:** Uvicorn

---

## Project Structure

```
sp2/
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
│   │   ├── App.css                    # Global styles
│   │   └── components/
│   │       ├── Login.js               # Login page
│   │       ├── Login.css
│   │       ├── ProjectList.js         # Project selection
│   │       ├── ProjectList.css
│   │       ├── ProjectWorkspace.js    # Chat interface
│   │       ├── ProjectWorkspace.css
│   │       ├── PDFViewer.js           # PDF viewer modal
│   │       └── PDFViewer.css
│   ├── public/
│   ├── package.json
│   ├── Dockerfile
│   └── nginx.conf
├── docs/                              # Documentation
│   ├── Home.md
│   ├── admin-guide/
│   ├── developer-guide/
│   └── user-manual/
├── docker-compose.yml
└── README.md
```

---

## Development Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker (optional, but recommended)
- Git

### Local Development (Without Docker)

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env and add API keys

# Run development server
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm start
```

### Docker Development

```bash
# Build and start
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

---

## Key Concepts

### Authentication

- **Session-based authentication** using SQLite-stored sessions
- Username-only login (no passwords)
- Sessions expire after 30 days
- Session ID passed via `X-Session-ID` header

### Project-based Organization

- Users create **projects** containing multiple documents
- Each project has its own document collection
- RAG searches are scoped to a single project
- Projects have metadata: name, description, created_by

### RAG Pipeline

1. User asks question in project context
2. Query is embedded (OpenAI or sentence-transformers)
3. ChromaDB searches vectors filtered by `project_id` metadata
4. Top relevant chunks retrieved from documents
5. Context + query sent to Google Gemini 2.0 Flash
6. Response generated with source attribution
7. Frontend displays answer with clickable source badges

### Document Processing

1. File uploaded (PDF/DOC/DOCX)
2. Text extracted using PyMuPDF or python-docx
3. Text split into chunks with overlap
4. Each chunk embedded as vector
5. Vectors stored in ChromaDB with metadata (document_id, project_id, page_number)
6. Document metadata saved in SQLite

---

## API Endpoints

### Authentication

- `POST /api/auth/login` - Login with username
- `POST /api/auth/logout` - Destroy session
- `GET /api/auth/me` - Get current user info

### Projects

- `GET /api/projects/` - List user's projects
- `POST /api/projects/` - Create project (with bulk upload)
- `GET /api/projects/{id}` - Get project details

### Chat

- `POST /api/chat/` - Send message (RAG search)
- `GET /api/chat/conversation/{id}` - Get conversation history

### Documents

- `GET /api/documents/{id}/file` - Serve document file
- `GET /api/documents/list` - List all documents

Full API documentation: http://localhost:8000/docs (when running)

---

## Database Schema

### Users Table

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    created_at DATETIME NOT NULL
);
```

### Projects Table

```sql
CREATE TABLE projects (
    id INTEGER PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    created_by INTEGER NOT NULL REFERENCES users(id),
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL
);
```

### Documents Table

```sql
CREATE TABLE documents (
    id INTEGER PRIMARY KEY,
    document_id VARCHAR(36) UNIQUE NOT NULL,
    project_id INTEGER NOT NULL REFERENCES projects(id),
    filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_type VARCHAR(10) NOT NULL,
    chunk_count INTEGER DEFAULT 0,
    status VARCHAR(20) NOT NULL,
    upload_date DATETIME NOT NULL
);
```

### Sessions Table

```sql
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY,
    session_id VARCHAR(36) UNIQUE NOT NULL,
    user_id INTEGER NOT NULL REFERENCES users(id),
    created_at DATETIME NOT NULL,
    expires_at DATETIME NOT NULL
);
```

---

## Testing

### Backend Tests

```bash
cd backend
pytest
```

### Frontend Tests

```bash
cd frontend
npm test
```

### Manual Testing

1. Start the application
2. Login with a username
3. Create a project and upload documents
4. Ask questions and verify responses
5. Check source attribution
6. View PDFs using source badges

---

## Debugging

### Backend Debugging

**Enable DEBUG logging:**
```env
LOG_LEVEL=DEBUG
```

**View database:**
```bash
docker-compose exec backend python -c "
from app.models.database import SessionLocal
from app.models.tables import User, Project, Document
db = SessionLocal()
print('Users:', db.query(User).count())
print('Projects:', db.query(Project).count())
print('Documents:', db.query(Document).count())
"
```

**Inspect ChromaDB:**
```bash
docker-compose exec backend python -c "
from app.services.document_processor import DocumentProcessor
processor = DocumentProcessor()
collection = processor.collection
print('Total embeddings:', collection.count())
"
```

### Frontend Debugging

- Open Browser DevTools (F12)
- Check Console for errors
- Check Network tab for API requests
- Use React DevTools extension

---

## Contributing

### Code Style

- Backend: Follow PEP 8 (Python)
- Frontend: Use ESLint with Airbnb config
- See [Conventions](Conventions.md) for detailed guidelines

### Pull Request Process

1. Create a feature branch
2. Make changes and test locally
3. Update documentation if needed
4. Submit pull request to `main` branch
5. Wait for code review

---

## Related Documentation

- [Architecture](Architecture.md)
- [Conventions](Conventions.md)
- [Admin Guide](../admin-guide/Overview.md)
