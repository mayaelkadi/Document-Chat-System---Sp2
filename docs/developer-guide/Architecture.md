# Developer Guide - Architecture

This document describes the system architecture, components, and data flow of the Document Chat System.

---

## System Overview

The Document Chat System is a three-tier web application consisting of:
1. **Frontend** - React single-page application
2. **Backend API** - FastAPI REST API
3. **Data Layer** - SQLite database and ChromaDB vector store

```
┌─────────────────────────────────────────────────────────────┐
│                    Client (Browser)                         │
│                   React Application                          │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ HTTP/REST
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   Backend API Layer                          │
│                   FastAPI Application                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Routers (auth, projects, chat, documents, imports)  │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Services (RAG, DocumentProcessor, ImportService)    │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Models (Database, Tables, Schemas)                  │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
┌──────────────────────────┐  ┌────────────────────────┐
│   Data Storage Layer     │  │   External Services    │
│  ┌────────────────────┐  │  │  ┌──────────────────┐ │
│  │  SQLite Database   │  │  │  │  Google Gemini   │ │
│  │  - users           │  │  │  │  2.0 Flash API   │ │
│  │  - projects        │  │  │  └──────────────────┘ │
│  │  - documents       │  │  │  ┌──────────────────┐ │
│  │  - sessions        │  │  │  │  OpenAI API      │ │
│  └────────────────────┘  │  │  │  (optional)      │ │
│  ┌────────────────────┐  │  │  └──────────────────┘ │
│  │  ChromaDB          │  │  └────────────────────────┘
│  │  - embeddings      │  │
│  │  - metadata        │  │
│  └────────────────────┘  │
│  ┌────────────────────┐  │
│  │  File Storage      │  │
│  │  - uploads/        │  │
│  └────────────────────┘  │
└──────────────────────────┘
```

---

## Frontend Architecture

### Component Hierarchy

```
App (main routing)
├── Login
├── ProjectList
│   └── NewProjectModal
└── ProjectWorkspace
    ├── DocumentSidebar
    ├── ChatInterface
    └── PDFViewer (modal)
```

### State Management

- **Local state** using React hooks (useState, useEffect)
- **Session storage** for session ID
- **No global state management** (Redux, Context) - simple enough without it

### Data Flow

1. User interactions trigger event handlers
2. Event handlers call API endpoints via Axios
3. Responses update local component state
4. React re-renders components with new state

### Key Components

**Login.js:**
- Handles username-only authentication
- Stores session ID in localStorage
- Redirects to project list on success

**ProjectList.js:**
- Displays user's projects
- Handles project creation with bulk upload
- Navigates to project workspace on selection

**ProjectWorkspace.js:**
- Three-panel layout: sidebar, chat, PDF viewer
- Manages chat state and conversation history
- Handles document viewing

**PDFViewer.js:**
- Modal overlay for PDF viewing
- Supports page navigation via URL hash
- ESC key and click-outside to close

---

## Backend Architecture

### Layered Architecture

```
┌─────────────────────────────────────────┐
│          Routers (API Endpoints)        │
│  - auth.py: Authentication              │
│  - projects.py: Project CRUD            │
│  - chat.py: RAG chat                    │
│  - documents.py: File serving           │
│  - imports.py: External imports         │
└─────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│          Services (Business Logic)      │
│  - rag_service.py: RAG pipeline         │
│  - document_processor.py: PDF/embeddings│
│  - import_service.py: Import orchestration│
└─────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│          Models (Data Access)           │
│  - database.py: SQLAlchemy config       │
│  - tables.py: ORM models                │
│  - schemas.py: Pydantic validation      │
└─────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│          Data Persistence               │
│  - SQLite: Relational data              │
│  - ChromaDB: Vector embeddings          │
│  - File system: Uploaded documents      │
└─────────────────────────────────────────┘
```

### Request Flow

**1. Authentication Request:**
```
POST /api/auth/login
  ↓
auth.router.login()
  ↓
Query/Create User in SQLite
  ↓
Create Session (30-day expiry)
  ↓
Return session_id to client
```

**2. Project Creation with Documents:**
```
POST /api/projects/
  ↓
projects.router.create_project()
  ↓
Validate user session
  ↓
Create project in SQLite
  ↓
For each uploaded file:
  ↓
  document_processor.process_document()
    ↓
    Extract text (PyMuPDF/python-docx)
    ↓
    Split into chunks
    ↓
    Generate embeddings (OpenAI/sentence-transformers)
    ↓
    Store in ChromaDB with project_id metadata
    ↓
    Save document record in SQLite
  ↓
Return project details
```

**3. Chat Request (RAG):**
```
POST /api/chat/
  ↓
chat.router.chat()
  ↓
Validate session
  ↓
rag_service.query()
  ↓
  Embed user query
  ↓
  Search ChromaDB filtered by project_id
  ↓
  Retrieve top K relevant chunks
  ↓
  Build context from chunks
  ↓
  Send to Google Gemini API
  ↓
  Parse response and extract sources
  ↓
Return answer + source attribution
```

---

## Data Models

### SQLAlchemy Models

**User:**
```python
class User(Base):
    id: int (PK)
    username: str (unique)
    created_at: datetime
    # Relationships
    projects: List[Project]
    sessions: List[Session]
```

**Project:**
```python
class Project(Base):
    id: int (PK)
    name: str
    description: str (optional)
    created_by: int (FK → users.id)
    created_at: datetime
    updated_at: datetime
    # Relationships
    creator: User
    documents: List[Document]
```

**Document:**
```python
class Document(Base):
    id: int (PK)
    document_id: str (UUID, unique)
    project_id: int (FK → projects.id)
    filename: str
    file_path: str
    file_type: str
    chunk_count: int
    status: str (pending/processing/completed/failed)
    upload_date: datetime
    # Relationships
    project: Project
```

**Session:**
```python
class Session(Base):
    id: int (PK)
    session_id: str (UUID, unique)
    user_id: int (FK → users.id)
    created_at: datetime
    expires_at: datetime
    # Relationships
    user: User
```

### Pydantic Schemas

**Request schemas:**
- `LoginRequest` - username
- `ChatRequest` - message, project_id, conversation_id
- `ProjectCreate` - name, description

**Response schemas:**
- `LoginResponse` - session_id, username, user_id
- `ChatResponse` - response, sources, source_documents
- `ProjectDetail` - project info + document list

---

## RAG Pipeline Architecture

### Pipeline Stages

```
User Query
    ↓
┌────────────────────────┐
│  1. Query Embedding    │
│  OpenAI or             │
│  sentence-transformers │
└────────────────────────┘
    ↓
┌────────────────────────┐
│  2. Vector Search      │
│  ChromaDB filtered by  │
│  project_id            │
└────────────────────────┘
    ↓
┌────────────────────────┐
│  3. Chunk Retrieval    │
│  Top K relevant chunks │
│  (K=5 default)         │
└────────────────────────┘
    ↓
┌────────────────────────┐
│  4. Context Building   │
│  Combine chunks with   │
│  metadata              │
└────────────────────────┘
    ↓
┌────────────────────────┐
│  5. LLM Query          │
│  Google Gemini 2.0     │
│  Flash API             │
└────────────────────────┘
    ↓
┌────────────────────────┐
│  6. Response Parsing   │
│  Extract answer +      │
│  source attribution    │
└────────────────────────┘
    ↓
Return to Client
```

### Document Processing Pipeline

```
File Upload (PDF/DOC/DOCX)
    ↓
┌────────────────────────┐
│  1. Text Extraction    │
│  PyMuPDF for PDF       │
│  python-docx for DOCX  │
└────────────────────────┘
    ↓
┌────────────────────────┐
│  2. Text Chunking      │
│  Recursive splitting   │
│  with overlap          │
└────────────────────────┘
    ↓
┌────────────────────────┐
│  3. Embedding          │
│  Generate vectors for  │
│  each chunk            │
└────────────────────────┘
    ↓
┌────────────────────────┐
│  4. Storage            │
│  ChromaDB: vectors     │
│  SQLite: metadata      │
│  Disk: original file   │
└────────────────────────┘
    ↓
Document Ready for RAG
```

---

## Security Architecture

### Authentication Flow

```
1. User enters username
   ↓
2. Backend creates/retrieves User record
   ↓
3. Backend creates Session with UUID
   ↓
4. Session stored in SQLite with expiration (30 days)
   ↓
5. session_id returned to client
   ↓
6. Client stores in localStorage
   ↓
7. All subsequent requests include X-Session-ID header
   ↓
8. Backend validates session on each request
   ↓
9. If expired → 401 Unauthorized
   ↓
10. If valid → Process request
```

### CORS Configuration

```python
# main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### File Upload Security

- File type validation (PDF, DOC, DOCX only)
- UUID prefixes to prevent filename conflicts
- Stored in separate `uploads/` directory
- Files served with appropriate Content-Type headers

---

## Data Storage Architecture

### SQLite Database

**Location:** `backend/data/app.db`

**Tables:**
- users
- projects
- project_members (for future multi-user projects)
- documents
- sessions

**Indexes:**
- users.username (unique)
- sessions.session_id (unique)
- documents.document_id (unique)
- Foreign key indexes automatically created

### ChromaDB Vector Store

**Location:** `backend/chroma_db/`

**Collections:**
- `documents` - Main collection for all document embeddings

**Metadata per embedding:**
```python
{
    "document_id": "uuid",
    "project_id": 123,
    "filename": "paper.pdf",
    "chunk_index": 0,
    "page_number": 5,
    "upload_date": "2026-02-08T10:00:00"
}
```

**Filtering:**
```python
collection.query(
    query_embeddings=[query_vector],
    where={"project_id": {"$eq": project_id}},
    n_results=5
)
```

### File Storage

**Location:** `backend/uploads/`

**Naming convention:**
```
{document_id}_{original_filename}
```

Example: `a1b2c3d4-e5f6-7890-abcd-ef1234567890_research_paper.pdf`

---

## API Design

### RESTful Principles

- **Resources:** users, projects, documents, chat messages
- **HTTP Methods:** GET, POST, PUT, DELETE
- **Status Codes:** 200 OK, 201 Created, 400 Bad Request, 401 Unauthorized, 404 Not Found, 500 Internal Server Error
- **Content-Type:** application/json (except file uploads/downloads)

### Authentication

- **Method:** Session-based with custom header
- **Header:** `X-Session-ID: {uuid}`
- **No Bearer tokens or OAuth** (simple demo authentication)

### Response Format

**Success:**
```json
{
    "data": {...},
    "message": "Success"
}
```

**Error:**
```json
{
    "detail": "Error message"
}
```

---

## Performance Considerations

### Caching

- **In-memory conversation storage** (cleared on restart)
- **ChromaDB internal caching** of vectors
- **No Redis or external cache** (not needed for current scale)

### Optimization Strategies

1. **Document Processing:**
   - Async processing for large documents
   - Chunking with optimized sizes (1000 chars default)
   - Batch embedding generation

2. **Vector Search:**
   - Limited results (K=5 default)
   - Project-scoped filtering reduces search space
   - ChromaDB optimized for similarity search

3. **Database Queries:**
   - Indexed foreign keys
   - Lazy loading of relationships
   - Connection pooling via SQLAlchemy

---

## Scalability Considerations

### Current Limitations

- Single SQLite database (not distributed)
- In-memory conversation history
- Single ChromaDB instance
- No load balancing

### Future Improvements

For larger scale:
- PostgreSQL instead of SQLite
- Redis for session storage
- Distributed vector database (Milvus, Pinecone)
- Message queue for document processing (Celery, RabbitMQ)
- Horizontal scaling with load balancer
- CDN for static assets

---

## Related Documentation

- [Developer Guide Overview](Overview.md)
- [Conventions](Conventions.md)
- [API Documentation](http://localhost:8000/docs)
