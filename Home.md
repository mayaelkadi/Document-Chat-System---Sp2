# Home

*Document Chat System - Project Documentation*

---

## Document Chat System with RAG

This wiki contains the official documentation of the project developed as part of the SP2 course.

The system connects users through **session-based authentication** and provides a **project-based document organization** system using **AI-driven RAG (Retrieval-Augmented Generation)** for multi-document search and question answering. Users can upload multiple PDF/DOC/DOCX files, organize them into projects, and interact with documents using natural language queries powered by Google Gemini 2.0 Flash.

---

## Documentation Structure

This documentation is organized according to different user roles and responsibilities.

---

## Administration

Documentation intended for system administrators and operators.

It covers installation, configuration, deployment, and maintenance of the system.

- [Admin Guide](ADMIN_GUIDE.md)
- [Installation & Deployment](DEPLOYMENT.md)
- [Configuration](CONFIGURATION.md)
- [Environment Setup](ENVIRONMENT.md)
- [Logging](LOGGING.md)
- [CI/CD Setup](CI_CD_SETUP.md)

---

## Users

Documentation intended for end users of the system.

- [User Manual](USER_MANUAL.md)
- [Quick Start Guide](#quick-start)

---

## Developers

Documentation intended for developers who want to understand, maintain, or extend the system.

- [Developer Guide (README)](README.md)
- [System Architecture](#system-architecture)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)

---

## Project Notes

Additional project documentation and references.

- [Use Cases](docs/USE_CASES.md)
- [Features](#features)
- [Technology Stack](#technology-stack)

---

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

### Installation

1. Clone the repository:
```bash
git clone https://gitlab.fit.cvut.cz/karsayli/sp2.git
cd sp2
```

2. Create `.env` file:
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

---

## System Architecture

### Technology Stack

**Backend:**
- FastAPI (Python web framework)
- SQLAlchemy (ORM for SQLite database)
- ChromaDB (vector database for embeddings)
- Google Gemini 2.0 Flash (AI responses)
- PyMuPDF (PDF processing)
- OpenAI/Sentence-Transformers (embeddings)

**Frontend:**
- React 18
- Axios (HTTP client)
- Dark theme UI (ChatGPT-style)

**Database:**
- SQLite (users, projects, documents, sessions)
- ChromaDB (vector embeddings with project metadata)

**Deployment:**
- Docker & Docker Compose
- Nginx (frontend web server)

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend (React)                     │
│  ┌──────────┐  ┌──────────────┐  ┌────────────────────┐   │
│  │  Login   │  │ Project List │  │ Project Workspace  │   │
│  └──────────┘  └──────────────┘  └────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Backend API (FastAPI)                     │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Routers: auth, projects, chat, documents, imports   │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Services: RAG, DocumentProcessor, ImportService     │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
┌──────────────────────────┐  ┌────────────────────────┐
│   SQLite Database        │  │   ChromaDB             │
│  - users                 │  │  - embeddings          │
│  - projects              │  │  - metadata            │
│  - documents             │  │    (project_id)        │
│  - sessions              │  │                        │
└──────────────────────────┘  └────────────────────────┘
```

### RAG Pipeline

1. User asks question in project context
2. Query is embedded using OpenAI or sentence-transformers
3. ChromaDB searches vectors filtered by `project_id`
4. Top relevant chunks retrieved from all documents in project
5. Context + query sent to Google Gemini 2.0 Flash
6. Response generated with source attribution (filename, page numbers)
7. Frontend displays answer with clickable source badges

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
│   │   └── components/
│   │       ├── Login.js               # Login page
│   │       ├── ProjectList.js         # Project selection
│   │       ├── ProjectWorkspace.js    # Chat interface
│   │       └── PDFViewer.js           # PDF viewer modal
│   ├── package.json
│   ├── Dockerfile
│   └── nginx.conf
├── docs/
│   ├── USE_CASES.md
│   └── screenshots/
├── docker-compose.yml
├── README.md
├── USER_MANUAL.md
├── ADMIN_GUIDE.md
├── CONFIGURATION.md
├── DEPLOYMENT.md
├── ENVIRONMENT.md
├── LOGGING.md
├── CI_CD_SETUP.md
└── Home.md                            # This file (Wiki homepage)
```

---

## Features

### Core Functionality
- **Multi-user authentication** - Simple session-based authentication (username only)
- **Project-based organization** - Create projects containing multiple documents
- **Bulk document upload** - Upload multiple PDF/DOC/DOCX files at once
- **Multi-document RAG** - Search across all documents in a project automatically
- **Source attribution** - Responses include document name and page numbers
- **PDF viewer** - Inline PDF viewing with page navigation
- **Conversation history** - Maintains chat history (session-based, in-memory)

### Technical Features
- **SQLite database** - Persistent storage for users, projects, documents, sessions
- **ChromaDB** - Vector embeddings with project-scoped filtering
- **Google Gemini 2.0 Flash** - AI-powered responses
- **Session management** - 30-day session expiration
- **Migration support** - Script to migrate from old system
- **Docker deployment** - Full containerized deployment with docker-compose

---

## API Documentation

### Authentication
- `POST /api/auth/login` - Login with username
- `POST /api/auth/logout` - Destroy session
- `GET /api/auth/me` - Get current user info

### Projects
- `GET /api/projects/` - List user's projects
- `POST /api/projects/` - Create project (supports bulk upload)
- `GET /api/projects/{id}` - Get project details

### Chat
- `POST /api/chat/` - Send message (searches all docs in project)
- `GET /api/chat/conversation/{id}` - Get conversation history

### Documents
- `GET /api/documents/{id}/file` - Serve document file
- `GET /api/documents/list` - List all documents

For detailed API documentation, start the backend and visit: http://localhost:8000/docs

---

## Support

For issues, questions, or contributions:
1. Check the [User Manual](USER_MANUAL.md) for usage instructions
2. Review [Admin Guide](ADMIN_GUIDE.md) for system administration
3. Consult [Developer Guide (README)](README.md) for technical details
4. Check GitLab issues: https://gitlab.fit.cvut.cz/karsayli/sp2/-/issues

---

## Version Information

**Current Version:** v3.0.0

**Release Notes:**
- Project-based multi-user document chat system
- Session-based authentication
- Bulk document upload
- Multi-document RAG search
- SQLite database integration
- PDF viewer with source attribution
- Updated documentation

**Previous Versions:**
- v2.0 - Second iteration
- v1.0.0 - Initial release

---

**Repository:** https://gitlab.fit.cvut.cz/karsayli/sp2

**Created by:** Aylin Kars

**Course:** SP2

**Last Updated:** 2026-02-08
