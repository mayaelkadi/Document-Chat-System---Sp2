# Use Cases — Document Chat System (RAG)

---

## UC1 — User Login
**Actor:** User
**Preconditions:** Application is running.
**Flow:**
1. User navigates to login page.
2. User enters username (no password required).
3. Backend creates or retrieves user account.
4. Backend creates session (30-day expiration).
5. Frontend stores session ID and redirects to project list.

**Postcondition:** User is authenticated and can access their projects.

---

## UC2 — Create Project with Documents
**Actor:** User
**Preconditions:** User is logged in.
**Flow:**
1. User clicks **New Project** button.
2. User enters project name and optional description.
3. User uploads multiple PDF/DOC/DOCX files (bulk upload).
4. Backend creates project in database.
5. Backend processes each document:
   - Extracts text from PDF/DOC/DOCX
   - Splits text into chunks with overlap
   - Generates vector embeddings
   - Stores chunks in ChromaDB with project_id metadata
   - Saves document metadata in database
6. Frontend shows processing progress.
7. Frontend confirms project creation success.

**Postcondition:** Project exists with all documents indexed and ready for querying.

---

## UC3 — View Project List
**Actor:** User
**Preconditions:** User is logged in.
**Flow:**
1. User views project list page (default after login).
2. Frontend requests user's projects from backend.
3. Backend returns projects with metadata (name, description, document count, last updated).
4. Frontend displays project cards.

**Postcondition:** User can select a project to open or create a new one.

---

## UC4 — Open Project Workspace
**Actor:** User
**Preconditions:** User has at least one project.
**Flow:**
1. User clicks on a project card.
2. Frontend loads project workspace with three panels:
   - Left: Document list sidebar
   - Center: Chat interface
   - Overlay: PDF viewer modal (when opened)
3. Backend loads project details and document list.
4. Frontend displays documents in sidebar.

**Postcondition:** User can chat with documents or view them.

---

## UC5 — Ask Question About Documents
**Actor:** User
**Preconditions:** User has opened a project with documents.
**Flow:**
1. User types question in chat input box.
2. User presses Enter or clicks send button.
3. Backend receives question with project_id.
4. Backend searches all documents in project using ChromaDB:
   - Filters vectors by project_id metadata
   - Retrieves top relevant chunks from any document
   - Extracts source information (filename, page numbers)
5. Backend sends context + question to Google Gemini 2.0 Flash.
6. AI generates answer with source references.
7. Backend returns answer with source badges.
8. Frontend displays answer with clickable source badges (e.g., "paper.pdf (p. 5, 7)").

**Postcondition:** Answer appears in conversation with source attribution.

---

## UC6 — View PDF from Chat Response
**Actor:** User
**Preconditions:** Chat response contains source badges.
**Flow:**
1. User clicks source badge in chat response.
2. Frontend opens PDF viewer modal overlay.
3. Frontend requests PDF file from backend with page number.
4. Backend serves PDF with `Content-Disposition: inline` header.
5. PDF viewer displays document at specified page.
6. User reviews source content.
7. User closes viewer (ESC key, click outside, or X button).

**Postcondition:** PDF viewer closes, user returns to chat.

---

## UC7 — View Document from Sidebar
**Actor:** User
**Preconditions:** Project has documents.
**Flow:**
1. User views document list in left sidebar.
2. User double-clicks a document.
3. Frontend opens PDF viewer modal overlay.
4. Backend serves PDF file.
5. PDF viewer displays document at first page.
6. User reviews document.
7. User closes viewer.

**Postcondition:** PDF viewer closes, user returns to chat.

---

## UC8 — Multi-Document Search
**Actor:** User
**Preconditions:** Project has multiple documents.
**Flow:**
1. User asks question like "Compare the conclusions across all papers".
2. Backend searches ChromaDB filtered by project_id.
3. RAG system retrieves relevant chunks from multiple documents.
4. Gemini generates answer synthesizing information from all sources.
5. Frontend displays answer with multiple source badges.
6. User can click any source badge to view that specific document and page.

**Postcondition:** User receives answer combining information from multiple documents.

---

## UC9 — Session Management
**Actor:** User
**Preconditions:** User was previously logged in.
**Flow:**
1. User returns to application (within 30 days).
2. Frontend sends request with stored session ID.
3. Backend validates session (checks expiration).
4. If valid: User continues with existing session.
5. If expired: Backend returns 401, frontend redirects to login.

**Postcondition:** User session is validated or user must login again.

---

## UC10 — Logout
**Actor:** User
**Preconditions:** User is logged in.
**Flow:**
1. User clicks **Logout** button on project list page.
2. Frontend sends logout request with session ID.
3. Backend deletes session from database.
4. Frontend clears stored session ID.
5. Frontend redirects to login page.

**Postcondition:** User is logged out, session is destroyed.

---

## UC11 — Update Project
**Actor:** User
**Preconditions:** User owns or has access to a project.
**Flow:**
1. User edits project name or description.
2. Frontend sends update request.
3. Backend validates ownership.
4. Backend updates project in database.
5. Frontend confirms update.

**Postcondition:** Project metadata is updated.

---

## UC12 — Delete Project
**Actor:** User
**Preconditions:** User owns a project.
**Flow:**
1. User clicks delete project button.
2. Frontend shows confirmation dialog.
3. User confirms deletion.
4. Backend validates ownership.
5. Backend deletes:
   - All documents from database
   - All ChromaDB vectors for project
   - All uploaded files
   - Project record
6. Frontend removes project from list.

**Postcondition:** Project and all associated data are permanently deleted.

---

## UC13 — View Conversation History
**Actor:** User
**Preconditions:** User has asked questions in a project.
**Flow:**
1. User views project workspace.
2. Frontend displays all previous messages in current session.
3. User can scroll through conversation history.
4. User sees both questions and AI responses with sources.

**Postcondition:** User can review previous conversation.
**Note:** History is session-based, lost on backend restart.

---

## UC14 — Generate Questions from Documents
**Actor:** User
**Preconditions:** Project has documents.
**Flow:**
1. User asks "Create 10 questions about this content".
2. Backend searches all documents in project.
3. Gemini analyzes content and generates questions.
4. Frontend displays generated questions.
5. User can click a question to ask it immediately.

**Postcondition:** User receives suggested questions based on document content.
