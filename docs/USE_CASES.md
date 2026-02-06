# Use Cases — Document Chatbot (RAG System)

---

## UC1 — Upload Document
**Actor:** User  
**Preconditions:** Application is running, supported file exists (PDF/DOC/DOCX).  
**Flow:**
1. User clicks **Upload Document**.
2. User selects a file.
3. Backend extracts text and splits it into chunks.
4. Backend generates and stores them in ChromaDB.
5. Frontend confirms upload success.

**Postcondition:** Document is indexed and ready for querying.

---

## UC2 — Ask Question About Document
**Actor:** User  
**Preconditions:** Document is uploaded and selected.  
**Flow:**
1. User writes a question in chat.
2. Backend searches relevant document chunks in ChromaDB.
3. Context is sent to Gemini AI.
4. AI generates an answer.
5. Frontend displays the response.

**Postcondition:** Answer appears in conversation history.

---

## UC3 — Page-specific Question
**Actor:** User  
**Preconditions:** Document is uploaded and indexed.  
**Flow:**
1. User asks a question referencing a page number.
2. Backend retrieves content from that page.
3. Gemini generates an answer based on page content.
4. Frontend displays response.

**Postcondition:** Answer is returned based on requested page.

---

## UC4 — View Uploaded Documents
**Actor:** User  
**Preconditions:** At least one document exists.  
**Flow:**
1. Frontend requests list of documents.
2. Backend returns available document metadata.
3. Frontend displays documents.

**Postcondition:** User can select a document to query.

---

## UC5 — Switch Active Document
**Actor:** User  
**Preconditions:** Multiple documents uploaded.  
**Flow:**
1. User selects another document.
2. Frontend updates active document.
3. User continues asking questions.
4. Backend answers using only selected document.

**Postcondition:** Conversation continues using the new document.
