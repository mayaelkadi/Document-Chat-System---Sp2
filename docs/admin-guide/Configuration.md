# Admin Guide - Configuration

This document describes all configuration parameters and settings for the Document Chat System.

---

## Configuration Files

### Backend Configuration

**File:** `backend/.env`
**Location:** Root of backend directory
**Example:** `backend/.env.example`

Frontend is a static build and doesn't require runtime configuration.

---

## Environment Variables

### Required Variables

#### GOOGLE_API_KEY

Google Gemini API key for AI chat responses.

- **Type:** String
- **Required:** Yes
- **Example:** `GOOGLE_API_KEY=AIzaSyAbCdEf1234567890`

**How to obtain:**
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key to your `.env` file

**Security:** Never commit this key to version control.

---

### Optional Variables

#### OPENAI_API_KEY

OpenAI API key for enhanced embeddings.

- **Type:** String
- **Required:** No
- **Default:** Falls back to sentence-transformers (local)
- **Example:** `OPENAI_API_KEY=sk-abcdefghijklmnopqrstuvwxyz1234567890`

**How to obtain:**
1. Visit [OpenAI Platform](https://platform.openai.com/api-keys)
2. Create an account or sign in
3. Create a new API key
4. Copy the key to your `.env` file

**Note:** If not provided, the system uses sentence-transformers locally (slower but no API costs).

---

#### HOST

Server host address.

- **Type:** String
- **Default:** `0.0.0.0` (all interfaces)
- **Example:** `HOST=0.0.0.0`

Use `0.0.0.0` for Docker containers, `127.0.0.1` for local development only.

---

#### PORT

Server port number.

- **Type:** Integer
- **Default:** `8000`
- **Example:** `PORT=8000`

Ensure the port is not in use by another application.

---

#### LOG_LEVEL

Logging verbosity level.

- **Type:** String
- **Default:** `INFO`
- **Valid values:** `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`
- **Example:** `LOG_LEVEL=INFO`

Use `DEBUG` for development, `INFO` or higher for production.

---

#### SESSION_EXPIRY_DAYS

Number of days before user sessions expire.

- **Type:** Integer
- **Default:** `30`
- **Example:** `SESSION_EXPIRY_DAYS=30`

Users must login again after session expires.

---

#### DATABASE_URL

SQLite database file location.

- **Type:** String
- **Default:** `sqlite:///backend/data/app.db`
- **Example:** `DATABASE_URL=sqlite:///backend/data/app.db`

Database is automatically created on first run.

---

## Complete Configuration Example

### Development Environment

```env
# Required
GOOGLE_API_KEY=your-dev-key-here

# Optional
OPENAI_API_KEY=your-openai-key-here
HOST=127.0.0.1
PORT=8000
LOG_LEVEL=DEBUG
SESSION_EXPIRY_DAYS=7
DATABASE_URL=sqlite:///backend/data/app.db
```

### Production Environment

```env
# Required
GOOGLE_API_KEY=your-production-key-here

# Optional
OPENAI_API_KEY=your-production-openai-key-here
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=WARNING
SESSION_EXPIRY_DAYS=30
DATABASE_URL=sqlite:///backend/data/app.db
```

---

## Docker Configuration

### Docker Compose

**File:** `docker-compose.yml`

**Key sections:**

**Ports:**
- Backend: `8000:8000`
- Frontend: `80:80`

**Volumes:**
- `backend/data/`: SQLite database
- `backend/uploads/`: Uploaded documents
- `backend/chroma_db/`: Vector embeddings

**Environment:**
Environment variables are loaded from `backend/.env` file.

### Changing Ports

Edit `docker-compose.yml`:

```yaml
services:
  backend:
    ports:
      - "8001:8000"  # Change host port to 8001
  frontend:
    ports:
      - "8080:80"    # Change host port to 8080
```

---

## Frontend Configuration

### API Endpoint

The frontend API endpoint is configured in the React source code.

**File:** `frontend/src/App.js`

**Default configuration:**
```javascript
const API_BASE_URL = 'http://127.0.0.1:8000';
```

**To change:**
1. Edit `frontend/src/App.js`
2. Update `API_BASE_URL` constant
3. Rebuild the frontend: `npm run build`

**For production:**
- Use environment variables or build-time configuration
- Update API endpoint to match your backend URL
- Ensure CORS is configured in backend

---

## Configuration Validation

### Verify Backend Configuration

```bash
# Check if .env file exists
ls -la backend/.env

# Test if environment variables are loaded
docker-compose exec backend python -c "
import os
from dotenv import load_dotenv
load_dotenv()
print('GOOGLE_API_KEY:', 'Set' if os.getenv('GOOGLE_API_KEY') else 'Not set')
print('OPENAI_API_KEY:', 'Set' if os.getenv('OPENAI_API_KEY') else 'Not set')
"
```

### Verify Docker Configuration

```bash
# Validate docker-compose.yml
docker-compose config

# Check if services can start
docker-compose up --dry-run
```

---

## Troubleshooting Configuration

### API Key Not Found

**Problem:** Backend reports "API key missing"

**Solutions:**
- Verify `.env` file exists in `backend/` directory
- Check file name is exactly `.env` (not `.env.txt`)
- Ensure no extra spaces around `=` in configuration
- Check file permissions: `chmod 600 backend/.env`
- Restart services: `docker-compose restart backend`

### Port Already in Use

**Problem:** Cannot bind to port 8000 or 80

**Solutions:**
- Check what's using the port: `lsof -i :8000`
- Change port in `docker-compose.yml`
- Stop conflicting service
- Use different port number

### Configuration Not Loading

**Problem:** Changes to `.env` not taking effect

**Solutions:**
- Restart services: `docker-compose restart`
- Rebuild containers: `docker-compose up -d --build`
- Check .env file format (no spaces, proper syntax)
- Verify file is in correct location (`backend/.env`)

### Database Path Issues

**Problem:** Cannot create database file

**Solutions:**
- Ensure `backend/data/` directory exists
- Check directory permissions
- Manually create: `mkdir -p backend/data`
- Restart backend: `docker-compose restart backend`

---

## Security Best Practices

### API Keys

1. **Never commit `.env` files** to version control
2. **Use different API keys** for different environments
3. **Rotate API keys** regularly (every 90 days)
4. **Restrict API key permissions** (if supported by provider)
5. **Monitor API key usage** for unusual activity

### File Permissions

```bash
# Restrict .env file access
chmod 600 backend/.env

# Verify permissions
ls -l backend/.env
# Should show: -rw------- (owner read/write only)
```

### Secrets Management

For production deployments:

- Use Docker secrets
- Use Kubernetes secrets
- Use cloud provider secret managers (AWS Secrets Manager, Google Secret Manager)
- Never store secrets in docker-compose.yml
- Use environment variable injection at runtime

---

## Related Documentation

- [Admin Guide Overview](Overview.md)
- [Installation Guide](Installation.md)
- [Logging Guide](Logging.md)
