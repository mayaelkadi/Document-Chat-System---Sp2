# Developer Guide - Conventions

This document outlines coding conventions, style guides, and best practices for the Document Chat System.

---

## General Principles

1. **Keep it simple** - Avoid over-engineering
2. **Be consistent** - Follow established patterns
3. **Write readable code** - Code is read more than written
4. **Document when needed** - Explain why, not what
5. **Test your changes** - Ensure functionality before committing

---

## Python Conventions (Backend)

### Style Guide

Follow **PEP 8** - Python Enhancement Proposal 8

**Key points:**
- Indentation: 4 spaces (no tabs)
- Line length: 88 characters (Black formatter default)
- Imports: Grouped and sorted (stdlib, third-party, local)
- Naming: snake_case for functions/variables, PascalCase for classes

### Code Formatting

Use **Black** formatter:
```bash
black app/
```

Use **isort** for import sorting:
```bash
isort app/
```

### Linting

Use **flake8** for linting:
```bash
flake8 app/ --max-line-length=88 --extend-ignore=E203
```

### Type Hints

Use type hints for function signatures:

```python
def process_document(
    file_path: Path,
    filename: str,
    document_id: str = None,
    project_id: int = None
) -> str:
    """Process a document and return document_id."""
    pass
```

### Docstrings

Use **Google-style** docstrings:

```python
def create_session(user_id: int, duration_days: int = 30) -> Session:
    """Create a new user session.

    Args:
        user_id: The ID of the user
        duration_days: Number of days until expiration (default: 30)

    Returns:
        Session object with generated session_id and expiration

    Raises:
        ValueError: If duration_days is less than 1
    """
    pass
```

### File Organization

**Router files (auth.py, projects.py, etc.):**
```python
"""
Router description - one line summary
"""
# Imports
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

# Local imports
from ..models.database import get_db
from ..models.tables import User, Project
from ..models.schemas import LoginRequest, LoginResponse

# Router setup
router = APIRouter(prefix="/api/auth", tags=["auth"])

# Endpoint functions
@router.post("/login")
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """Endpoint implementation."""
    pass
```

### Database Queries

Use SQLAlchemy ORM, not raw SQL:

**Good:**
```python
user = db.query(User).filter(User.username == username).first()
```

**Avoid:**
```python
db.execute("SELECT * FROM users WHERE username = ?", username)
```

### Error Handling

Use FastAPI's HTTPException:

```python
from fastapi import HTTPException, status

if not user:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="User not found"
    )
```

### Async vs Sync

- **Routers:** Use `async def` for endpoints
- **Database operations:** Sync (SQLAlchemy doesn't require async)
- **External API calls:** Use `async` with `aiohttp` or `httpx`

```python
@router.post("/login")
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    # Sync database operations are fine
    user = db.query(User).filter(User.username == request.username).first()
    return {"user_id": user.id}
```

---

## JavaScript/React Conventions (Frontend)

### Style Guide

Follow **Airbnb JavaScript Style Guide** (with some flexibility)

**Key points:**
- Indentation: 2 spaces
- Quotes: Single quotes for strings
- Semicolons: Use them
- Arrow functions: Preferred for callbacks

### Code Formatting

Use **Prettier** with ESLint:
```bash
npm run lint
npm run format
```

### Component Structure

**Functional components with hooks:**

```javascript
import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './ComponentName.css';

function ComponentName({ prop1, prop2 }) {
  const [state, setState] = useState(initialValue);

  useEffect(() => {
    // Side effects
    return () => {
      // Cleanup
    };
  }, [dependencies]);

  const handleEvent = () => {
    // Event handler
  };

  return (
    <div className="component-name">
      {/* JSX */}
    </div>
  );
}

export default ComponentName;
```

### File Organization

**Component files:**
- `ComponentName.js` - Component logic
- `ComponentName.css` - Component styles
- One component per file

**File naming:**
- Components: PascalCase (`ProjectList.js`)
- Utilities: camelCase (`apiClient.js`)
- CSS: Match component name (`ProjectList.css`)

### State Management

Use **React hooks** for state:

```javascript
// Local state
const [projects, setProjects] = useState([]);

// Side effects
useEffect(() => {
  fetchProjects();
}, []);

// Event handlers
const handleCreateProject = async (formData) => {
  try {
    const response = await axios.post('/api/projects/', formData);
    setProjects([...projects, response.data]);
  } catch (error) {
    console.error('Failed to create project:', error);
  }
};
```

### API Calls

Centralize base URL:

```javascript
const API_BASE_URL = 'http://127.0.0.1:8000';

// In component
const response = await axios.get(`${API_BASE_URL}/api/projects/`, {
  headers: {
    'X-Session-ID': sessionId
  }
});
```

### Error Handling

```javascript
try {
  const response = await axios.post('/api/chat/', payload);
  setMessages([...messages, response.data]);
} catch (error) {
  console.error('Chat error:', error);
  if (error.response?.status === 401) {
    // Handle authentication error
    navigate('/login');
  } else {
    setError('Failed to send message. Please try again.');
  }
}
```

### CSS Naming

Use **BEM-like** naming convention:

```css
/* Component */
.project-list { }

/* Component element */
.project-list__header { }
.project-list__item { }

/* Component modifier */
.project-list--loading { }
.project-list__item--selected { }
```

### Comments

Add comments for complex logic only:

```javascript
// Calculate document processing progress
const progress = Math.round((processedDocs / totalDocs) * 100);

// Don't comment obvious code:
// Bad: Set state to true
setState(true);
```

---

## Git Conventions

### Branch Naming

```
main            - Production-ready code
develop         - Development branch
feature/xxx     - New features
bugfix/xxx      - Bug fixes
hotfix/xxx      - Urgent production fixes
```

### Commit Messages

Use **conventional commits** format:

```
<type>: <description>

[optional body]

[optional footer]
```

**Types:**
- `feat` - New feature
- `fix` - Bug fix
- `docs` - Documentation changes
- `style` - Code style changes (formatting)
- `refactor` - Code refactoring
- `test` - Adding tests
- `chore` - Maintenance tasks

**Examples:**
```
feat: add bulk document upload to project creation

fix: resolve PDF viewer white screen issue

docs: update API documentation for new endpoints

refactor: extract RAG logic into separate service
```

### Pull Requests

**Title format:**
```
[Type] Brief description
```

**Description template:**
```markdown
## Description
Brief description of changes

## Changes Made
- Bullet point 1
- Bullet point 2

## Testing
How to test these changes

## Screenshots (if applicable)
```

---

## Database Conventions

### Table Names

- Plural, lowercase, snake_case
- Examples: `users`, `projects`, `documents`, `sessions`

### Column Names

- Lowercase, snake_case
- Examples: `user_id`, `created_at`, `file_path`

### Foreign Keys

- Format: `{table}_id`
- Examples: `user_id`, `project_id`, `document_id`

### Timestamps

Always include:
- `created_at` - When record was created
- `updated_at` - When record was last modified (if applicable)

### Indexes

Add indexes for:
- Primary keys (automatic)
- Foreign keys (automatic in SQLAlchemy)
- Frequently queried columns (username, session_id, document_id)
- Unique constraints (username, session_id, document_id)

---

## API Conventions

### Endpoint Naming

Use **RESTful** conventions:

```
GET    /api/projects/         - List all projects
POST   /api/projects/         - Create project
GET    /api/projects/{id}     - Get project details
PUT    /api/projects/{id}     - Update project (not implemented)
DELETE /api/projects/{id}     - Delete project (not implemented)
```

### Request/Response Format

**Request (JSON):**
```json
{
  "field_name": "value",
  "nested_object": {
    "key": "value"
  }
}
```

**Response (Success):**
```json
{
  "id": 1,
  "name": "Project Name",
  "created_at": "2026-02-08T10:00:00"
}
```

**Response (Error):**
```json
{
  "detail": "Error message describing what went wrong"
}
```

### HTTP Status Codes

Use appropriate status codes:
- `200 OK` - Successful GET/PUT/DELETE
- `201 Created` - Successful POST
- `400 Bad Request` - Invalid input
- `401 Unauthorized` - Authentication required
- `403 Forbidden` - Not allowed
- `404 Not Found` - Resource doesn't exist
- `500 Internal Server Error` - Server error

---

## Testing Conventions

### Test File Naming

```
backend/tests/
  test_auth.py
  test_projects.py
  test_chat.py

frontend/src/
  ComponentName.test.js
```

### Test Structure

**Backend (pytest):**
```python
def test_login_success():
    """Test successful login with valid username."""
    response = client.post("/api/auth/login", json={"username": "testuser"})
    assert response.status_code == 200
    assert "session_id" in response.json()

def test_login_empty_username():
    """Test login fails with empty username."""
    response = client.post("/api/auth/login", json={"username": ""})
    assert response.status_code == 400
```

**Frontend (Jest):**
```javascript
describe('ProjectList', () => {
  test('renders project list', () => {
    render(<ProjectList />);
    expect(screen.getByText('Projects')).toBeInTheDocument();
  });

  test('handles project creation', async () => {
    // Test implementation
  });
});
```

---

## Documentation Conventions

### Code Documentation

- **Python:** Google-style docstrings
- **JavaScript:** JSDoc comments (when needed)
- **Focus on why, not what**

### README Files

- Clear project description
- Installation instructions
- Usage examples
- Contribution guidelines

### API Documentation

- Use FastAPI's automatic OpenAPI docs
- Add descriptions to endpoints
- Document request/response schemas

### User Documentation

- Step-by-step instructions
- Screenshots for complex features
- Troubleshooting section
- FAQ section

---

## Security Best Practices

### API Keys

```python
# Good: Load from environment
api_key = os.getenv("GOOGLE_API_KEY")

# Bad: Hardcoded
api_key = "AIzaSy..."  # Never do this!
```

### Input Validation

```python
# Use Pydantic for validation
class LoginRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=100)
```

### SQL Injection Prevention

```python
# Good: Use ORM
user = db.query(User).filter(User.username == username).first()

# Bad: String formatting
query = f"SELECT * FROM users WHERE username = '{username}'"  # Vulnerable!
```

### XSS Prevention

React automatically escapes JSX, but be careful with:
```javascript
// Dangerous - avoid
<div dangerouslySetInnerHTML={{__html: userInput}} />

// Safe - use normal JSX
<div>{userInput}</div>
```

---

## Performance Best Practices

### Database

- Use indexes on frequently queried columns
- Limit query results when possible
- Use lazy loading for relationships
- Batch insert operations

### Frontend

- Lazy load components when possible
- Debounce search inputs
- Optimize image sizes
- Minimize re-renders (React.memo when needed)

### API

- Implement pagination for large lists
- Use appropriate HTTP caching headers
- Compress responses (gzip)
- Rate limiting (if needed)

---

## Related Documentation

- [Developer Guide Overview](Overview.md)
- [Architecture](Architecture.md)
- [Admin Guide](../admin-guide/Overview.md)
