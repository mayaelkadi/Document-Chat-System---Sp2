# Admin Guide - Installation

This document describes how to install and deploy the Document Chat System using Docker.

---

## Prerequisites

- Docker and Docker Compose installed
- Git installed
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))
- OpenAI API key (optional, for better embeddings)

---

## Installation Methods

### Method 1: Docker Compose (Recommended)

This is the recommended method for most users.

#### Step 1: Clone the Repository

```bash
git clone https://gitlab.fit.cvut.cz/karsayli/sp2.git
cd sp2
```

#### Step 2: Create Environment File

```bash
cp backend/.env.example backend/.env
```

Edit `backend/.env` and add your API keys:
```bash
GOOGLE_API_KEY=your_google_api_key_here
OPENAI_API_KEY=your_openai_api_key_here  # Optional
```

#### Step 3: Start Services

```bash
docker-compose up -d --build
```

#### Step 4: Verify Installation

```bash
# Check container status
docker-compose ps

# Test health endpoint
curl http://localhost:8000/api/health
```

Access the application:
- **Frontend**: http://localhost
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

#### Step 5: View Logs

```bash
# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend
```

#### Stop Services

```bash
docker-compose down
```

---

### Method 2: Individual Docker Containers

For advanced users who want more control over deployment.

#### Backend Container

**Build the image:**
```bash
cd backend
docker build -t document-chatbot-backend:latest .
```

**Run the container:**
```bash
docker run -d \
  --name chatbot-backend \
  -p 8000:8000 \
  -e GOOGLE_API_KEY=your_key_here \
  -e OPENAI_API_KEY=your_key_here \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/uploads:/app/uploads \
  -v $(pwd)/chroma_db:/app/chroma_db \
  document-chatbot-backend:latest
```

**Important volumes:**
- `data/`: SQLite database (users, projects, documents, sessions)
- `uploads/`: Uploaded PDF/DOC/DOCX files
- `chroma_db/`: Vector embeddings

#### Frontend Container

**Build the image:**
```bash
cd frontend
docker build -t document-chatbot-frontend:latest .
```

**Run the container:**
```bash
docker run -d \
  --name chatbot-frontend \
  -p 80:80 \
  document-chatbot-frontend:latest
```

---

## First-Time Setup

### Database Initialization

On first startup, the backend automatically:
1. Creates `backend/data/` directory
2. Initializes SQLite database at `backend/data/app.db`
3. Creates database tables (users, projects, documents, sessions)
4. No manual setup required

**Check database creation:**
```bash
ls -lh backend/data/app.db
```

### First User Login

1. Navigate to http://localhost
2. Enter any username (no password required)
3. User account is created automatically
4. Session lasts 30 days

### Creating First Project

1. After login, click **"New Project"**
2. Enter project name and optional description
3. Upload one or more PDF/DOC/DOCX files
4. Wait for processing (progress shown in UI)
5. Start chatting with your documents

---

## Migration from Old System

If you have an existing installation without project support, you can migrate your data:

```bash
# After starting new version
docker-compose exec backend python -m app.migrations.migrate_existing_documents
```

This script:
1. Creates "Guest" user if no users exist
2. Creates "Default Project" for the Guest user
3. Migrates all existing documents to the Default Project
4. Updates ChromaDB metadata with project_id

**Verify migration:**
```bash
docker-compose exec backend python -c "
from app.models.database import SessionLocal
from app.models.tables import User, Project, Document
db = SessionLocal()
print(f'Users: {db.query(User).count()}')
print(f'Projects: {db.query(Project).count()}')
print(f'Documents: {db.query(Document).count()}')
"
```

---

## Docker Commands Reference

### Starting Services

```bash
# Start in background
docker-compose up -d

# Start with rebuild
docker-compose up -d --build

# Start with logs
docker-compose up
```

### Stopping Services

```bash
# Stop containers
docker-compose stop

# Stop and remove containers
docker-compose down

# Stop, remove containers and volumes
docker-compose down -v
```

### Viewing Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend

# Last 100 lines
docker-compose logs --tail=100

# Since specific time
docker-compose logs --since 2026-02-08T10:00:00
```

### Rebuilding

```bash
# Rebuild all services
docker-compose build

# Rebuild specific service
docker-compose build backend

# Rebuild without cache
docker-compose build --no-cache
```

### Container Management

```bash
# List running containers
docker-compose ps

# Execute command in container
docker-compose exec backend bash

# Restart specific service
docker-compose restart backend
```

---

## Troubleshooting Installation

### Port Conflicts

**Problem**: Port 8000 or 80 already in use

**Solution**:
```bash
# Check what's using the port (macOS/Linux)
lsof -i :8000
lsof -i :80

# Change port in docker-compose.yml
# For backend, change "8000:8000" to "8001:8000"
# For frontend, change "80:80" to "8080:80"
```

### Permission Errors

**Problem**: Cannot write to volumes

**Solution**:
```bash
# Fix permissions
sudo chown -R $USER:$USER backend/uploads backend/chroma_db backend/data

# Or run with sudo (not recommended)
sudo docker-compose up -d
```

### Container Won't Start

**Problem**: Backend container exits immediately

**Solution**:
```bash
# Check logs for errors
docker-compose logs backend

# Common issues:
# - Missing API key in .env
# - Port conflict
# - Invalid .env file format
```

### Build Failures

**Problem**: Docker build fails

**Solution**:
```bash
# Clear Docker cache
docker system prune -a

# Rebuild from scratch
docker-compose build --no-cache

# Check Docker disk space
docker system df
```

### Database Not Created

**Problem**: `backend/data/app.db` doesn't exist

**Solution**:
```bash
# Check if directory is created
ls -la backend/data/

# Check backend logs
docker-compose logs backend | grep -i database

# Manually create directory and restart
mkdir -p backend/data
docker-compose restart backend
```

---

## Uninstallation

### Complete Removal

```bash
# Stop and remove containers
docker-compose down

# Remove all data (WARNING: This deletes all documents and database)
rm -rf backend/data backend/uploads backend/chroma_db

# Remove Docker images
docker rmi $(docker images | grep 'document-chatbot' | awk '{print $3}')

# Remove the project directory
cd ..
rm -rf sp2
```

### Keep Data, Remove Containers Only

```bash
# Stop and remove containers
docker-compose down

# Data remains in:
# - backend/data/
# - backend/uploads/
# - backend/chroma_db/
```

---

## Production Deployment Considerations

When deploying to production:

1. **Use environment-specific .env files**
   - Separate files for dev/staging/production
   - Never commit .env files to git

2. **Persistent volumes**
   - Ensure data, uploads, and chroma_db are backed up
   - Use external storage or volume backups

3. **Secrets management**
   - Use Docker secrets or environment variable services
   - Rotate API keys regularly

4. **SSL/TLS**
   - Set up reverse proxy (Nginx, Traefik)
   - Configure SSL certificates (Let's Encrypt)

5. **Resource limits**
   - Set memory and CPU limits in docker-compose.yml
   - Monitor resource usage

6. **Logging**
   - Configure log rotation
   - Send logs to external service (ELK, Splunk)

7. **Monitoring**
   - Set up health checks
   - Configure alerts for downtime

8. **Firewall**
   - Restrict access to backend API
   - Only expose frontend port publicly

---

## Related Documentation

- [Admin Guide Overview](Overview.md)
- [Configuration Guide](Configuration.md)
- [Logging Guide](Logging.md)
