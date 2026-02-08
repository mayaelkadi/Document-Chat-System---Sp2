# User Manual - Overview

Welcome to the Document Chat System user guide.

---

## What is the Document Chat System?

The Document Chat System is an AI-powered application that allows you to:
- Organize documents into projects
- Upload multiple PDF/DOC/DOCX files at once
- Ask questions about your documents in natural language
- Get AI-generated answers with source references
- View PDF documents inline with clickable page references

The system uses RAG (Retrieval-Augmented Generation) to search across all documents in a project and provide accurate answers with source attribution.

---

## Who Should Use This System?

### HR Representatives
- Upload job descriptions and company policies
- Share opportunities with students
- Track document organization by project

[View HR Guide](HR.md)

### Students
- Browse available opportunities
- Ask questions about requirements
- View document details and sources

[View Student Guide](Student.md)

---

## Getting Started

### System Requirements

**Browser:**
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

**Internet Connection:**
- Required for AI responses and document processing

### Accessing the System

1. Open your web browser
2. Navigate to: **http://localhost** (or your deployment URL)
3. You will see the login screen

---

## Login

### First Time Login

1. Enter any **username** (no password required)
2. Click **"Sign In"**
3. Your account is created automatically
4. Session lasts 30 days

**Note:** This is a simple demo authentication. The same username will always access the same projects.

### Returning Users

If you return within 30 days:
- Enter your username
- Click "Sign In"
- Access your existing projects

If your session expired (after 30 days):
- Login again with the same username
- Your projects and documents remain intact

---

## Main Features

### Project Management

**Create Projects:**
- Organize related documents together
- Upload multiple files when creating a project
- Add descriptions for context

**View Projects:**
- See all your projects in a list
- View document count for each project
- See last updated date

### Document Upload

**Supported Formats:**
- PDF (`.pdf`)
- Microsoft Word (`.doc`, `.docx`)

**Bulk Upload:**
- Upload multiple files at once when creating a project
- Drag and drop or click to select files
- Remove unwanted files before upload

**Processing:**
- System extracts text automatically
- Creates searchable embeddings
- Shows progress in UI

### Chat Interface

**Ask Questions:**
- Type natural language questions
- Press Enter or click send button
- Get AI-generated answers based on document content

**View Sources:**
- Each answer includes source references
- Format: "filename.pdf (p. 5, 7)"
- Click source badges to view specific pages

### PDF Viewer

**View Documents:**
- Double-click document in sidebar
- Click source badge in chat response
- PDF opens in modal overlay

**Navigate:**
- Opens at specific page (when clicked from source)
- Scroll to browse document
- Close with ESC key, click outside, or X button

---

## Navigation

### Project List View

After login, you see:
- List of your projects
- "New Project" button
- Logout button (top-right)

### Project Workspace

When you open a project:
- **Left Sidebar:** Document list
- **Center:** Chat interface
- **Top-Left:** "Back to Projects" button

---

## Tips for Best Results

### Organizing Projects

- **Group related documents** - Put similar documents in the same project
- **Use descriptive names** - Clear project names help you find things later
- **Add descriptions** - Explain what the project contains

### Asking Questions

**Good Questions:**
- "What are the requirements for this position?"
- "Summarize the key responsibilities"
- "What qualifications are needed?"
- "Compare the salary ranges across these documents"

**Less Effective:**
- "Tell me everything" (too broad)
- "Yes" or "No" (too vague)
- Very short questions without context

### Using Source References

- **Click source badges** to verify information
- **Check page numbers** to cite in your work
- **Review multiple sources** if answer spans documents

---

## Common Tasks

### Create a New Project

1. Click "New Project" button
2. Enter project name (required)
3. Add description (optional)
4. Upload files:
   - Click "Choose Files" or drag and drop
   - Select multiple files at once
   - Remove unwanted files with X button
5. Click "Create Project"
6. Wait for processing (progress shown)

### Ask a Question

1. Open a project
2. Type your question in the input box at bottom
3. Press Enter or click send button
4. View the AI response with sources
5. Click source badges to see referenced pages

### View a Document

**Method 1 - From Sidebar:**
1. Find document in left sidebar
2. Double-click the document
3. PDF viewer opens

**Method 2 - From Sources:**
1. See source badge in chat response
2. Click the badge
3. PDF opens at specific page

**Close Viewer:**
- Press ESC key
- Click outside the viewer
- Click X button in top-right corner

### Return to Project List

1. Click "Back to Projects" button (top-left)
2. You'll see all your projects
3. Select another project or logout

### Logout

1. Go to project list view
2. Click "Logout" button (top-right)
3. Returns to login screen
4. Session is destroyed

---

## Understanding Features

### Multi-Document Search

When you ask a question:
- System searches **all documents** in the project automatically
- No need to select individual documents
- Finds relevant information from any document
- Combines context from multiple sources
- Prioritizes most relevant chunks

### Source Attribution

Every answer shows where information came from:
- **Document filename** - Which file the information is from
- **Page numbers** - Specific pages referenced
- **Click to view** - Jump directly to that page in the PDF

### Conversation History

- Each project maintains separate conversation history
- History persists during your session
- Lost when backend restarts (in-memory storage)
- Start fresh conversations by refreshing page

---

## Limitations

### System Limitations

- **Authentication:** Simple username-only (no password security)
- **File Types:** Only PDF, DOC, DOCX supported
- **Processing Time:** Large documents take longer to process
- **Conversation History:** Lost on server restart
- **Language:** All responses are in English

### File Upload Limitations

- Supported formats: PDF, DOC, DOCX only
- Corrupted files may fail to process
- Very large files may timeout

---

## Troubleshooting

### Upload Fails

**Problem:** File won't upload

**Solutions:**
- Check file format (PDF/DOC/DOCX only)
- Ensure file is not corrupted
- Try smaller file size
- Check backend logs for errors

### No Response from Chat

**Problem:** Chat doesn't respond

**Solutions:**
- Check internet connection
- Verify backend is running
- Refresh the page
- Check browser console for errors

### PDF Won't Display

**Problem:** Blank screen in PDF viewer

**Solutions:**
- Refresh the page
- Try a different browser
- Check if file was processed correctly
- Verify document exists in database

### Session Expired

**Problem:** "Invalid or expired session" error

**Solutions:**
- Login again (sessions last 30 days)
- Clear browser cache
- Check backend is running

### Slow Performance

**Problem:** System is slow

**Causes:**
- Large documents being processed
- Multiple simultaneous uploads
- Complex queries across many documents

**Solutions:**
- Wait for current processing to complete
- Upload smaller batches of files
- Use more specific questions

---

## Privacy and Data

### Data Storage

- All data stored locally on the server
- No cloud storage

### Third-Party Services

Data sent to external services:
- **Google Gemini API** - For AI responses
- **OpenAI API** - For embeddings (if configured)

### Data Retention

- Sessions expire after 30 days
- Documents remain until manually removed
- Conversation history lost on server restart

---

## Getting Help

### Support Resources

1. Check this user manual
2. Review troubleshooting section
3. Check browser console for errors
4. Review backend logs (administrators)

### Reporting Issues

If you encounter problems:
- Note the exact error message
- Note what you were trying to do
- Check if the issue is reproducible
- Contact your system administrator

---

## Keyboard Shortcuts

- **Enter:** Send message (in chat input)
- **Shift+Enter:** New line (in chat input)
- **ESC:** Close PDF viewer

---

## Role-Specific Guides

For detailed guides specific to your role:

- **HR Representatives:** [View HR Guide](HR.md)
- **Students:** [View Student Guide](Student.md)

---

**System Version:** v3.0.0

**Last Updated:** 2026-02-08
