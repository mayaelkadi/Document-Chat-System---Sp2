# Admin Guide - Overview

This guide provides comprehensive instructions for system administrators to install, configure, and maintain the Document Chat System.

---

## System Requirements

### Hardware Requirements

**Minimum:**
- CPU: 2 cores
- RAM: 4 GB
- Storage: 10 GB free space
- Network: Internet connection for API access

**Recommended:**
- CPU: 4+ cores
- RAM: 8 GB or more
- Storage: 20 GB free space
- Network: Stable internet connection

### Software Requirements

- **Operating System**: Linux (Ubuntu 20.04+, Debian 11+, CentOS 8+), macOS, or Windows 10+
- **Docker**: Version 20.10 or higher
- **Docker Compose**: Version 1.29 or higher
- **Git**: For cloning the repository

---

## Quick Start

### Docker Compose (Recommended)

1. Clone the repository:
   ```bash
   git clone https://gitlab.fit.cvut.cz/karsayli/sp2.git
   cd sp2
   ```

2. Create environment file:
   ```bash
   cp backend/.env.example backend/.env
   ```

3. Configure API keys (edit `backend/.env`):
   ```bash
   GOOGLE_API_KEY=your-google-api-key-here
   OPENAI_API_KEY=your-openai-api-key-here  # Optional
   ```

4. Start services:
   ```bash
   docker-compose up -d
   ```

5. Verify installation:
   ```bash
   # Check container status
   docker-compose ps

   # Test health endpoint
   curl http://localhost:8000/api/health
   ```

Access the application:
- Frontend: http://localhost
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## User Management

### Authentication System

The application uses session-based authentication with username-only login (no passwords required). This is a simple demo authentication system.

**User Creation:**
- Users are automatically created on first login
- No password required (username-only)
- Sessions expire after 30 days
- Session ID stored in `X-Session-ID` header

**Session Management:**
```bash
# View active sessions in database
docker-compose exec backend python -c "
from app.models.database import SessionLocal
from app.models.tables import Session as DBSession
db = SessionLocal()
sessions = db.query(DBSession).all()
for s in sessions:
    print(f'{s.session_id}: User {s.user_id}, Expires {s.expires_at}')
"
```

**User Information:**
```bash
# List all users
docker-compose exec backend python -c "
from app.models.database import SessionLocal
from app.models.tables import User
db = SessionLocal()
users = db.query(User).all()
for u in users:
    print(f'ID: {u.id}, Username: {u.username}')
"
```

### Project Management

**List all projects:**
```bash
docker-compose exec backend python -c "
from app.models.database import SessionLocal
from app.models.tables import Project
db = SessionLocal()
projects = db.query(Project).all()
for p in projects:
    print(f'ID: {p.id}, Name: {p.name}, Owner: {p.created_by}')
"
```

---

## Backup and Restore

### Backup

**Important data to backup:**
1. **SQLite database**: `backend/data/app.db` (users, projects, documents, sessions)
2. **ChromaDB data**: `backend/chroma_db/` directory (vector embeddings)
3. **Uploaded documents**: `backend/uploads/` directory (PDF/DOC files)
4. **Configuration files**: `backend/.env`

**Backup script example:**
```bash
#!/bin/bash
BACKUP_DIR="/backup/document-chatbot-$(date +%Y%m%d)"
mkdir -p $BACKUP_DIR

# Backup SQLite database
cp -r backend/data $BACKUP_DIR/

# Backup ChromaDB
cp -r backend/chroma_db $BACKUP_DIR/

# Backup uploads
cp -r backend/uploads $BACKUP_DIR/

# Backup configuration
cp backend/.env $BACKUP_DIR/

# Create archive
tar -czf $BACKUP_DIR.tar.gz $BACKUP_DIR
rm -rf $BACKUP_DIR
```

### Restore

1. **Stop services:**
   ```bash
   docker-compose down
   ```

2. **Restore data:**
   ```bash
   # Extract backup
   tar -xzf backup.tar.gz

   # Restore SQLite database
   cp -r backup/data backend/

   # Restore ChromaDB
   cp -r backup/chroma_db backend/

   # Restore uploads
   cp -r backup/uploads backend/

   # Restore configuration
   cp backup/.env backend/
   ```

3. **Start services:**
   ```bash
   docker-compose up -d
   ```

### Migration from Old System

If upgrading from the old single-user system to the new project-based system:

```bash
# Run migration script
docker-compose exec backend python -m app.migrations.migrate_existing_documents

# This creates:
# - "Guest" user
# - "Default Project" containing all existing documents
# - Updates ChromaDB metadata with project_id
```

---

## System Maintenance

### Updating the Application

1. Pull latest changes:
   ```bash
   git pull origin main
   ```

2. Rebuild and restart:
   ```bash
   docker-compose down
   docker-compose build --no-cache
   docker-compose up -d
   ```

### Monitoring

**Check service status:**
```bash
docker-compose ps
```

**View logs:**
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

**Health checks:**
```bash
# Backend health
curl http://localhost:8000/api/health

# Frontend health
curl http://localhost/
```

### Disk Space Management

**Clean up unused Docker resources:**
```bash
docker system prune -a
```

**Clean up old uploads:**
```bash
# Remove files older than 30 days
find backend/uploads -type f -mtime +30 -delete
```

**SQLite database maintenance:**
```bash
# Check database size
ls -lh backend/data/app.db

# Vacuum database to reclaim space
docker-compose exec backend python -c "
from app.models.database import engine
with engine.connect() as conn:
    conn.execute('VACUUM')
print('Database vacuumed')
"

# Clean expired sessions
docker-compose exec backend python -c "
from app.models.database import SessionLocal
from app.models.tables import Session as DBSession
from datetime import datetime
db = SessionLocal()
expired = db.query(DBSession).filter(DBSession.expires_at < datetime.utcnow()).delete()
db.commit()
print(f'Deleted {expired} expired sessions')
"
```

---

## Troubleshooting

### Backend Issues

**Problem: API key errors**
- Verify `.env` file exists and contains valid `GOOGLE_API_KEY`
- Check: `docker-compose logs backend` for error messages

**Problem: Port already in use**
- Change port in `docker-compose.yml` or stop conflicting service
- Check: `lsof -i :8000` (macOS/Linux)

**Problem: Permission errors**
- Ensure Docker has permissions to access directories
- Fix: `sudo chown -R $USER:$USER backend/uploads backend/chroma_db backend/data`

**Problem: Container won't start**
- Check logs: `docker-compose logs backend`
- Verify Docker is running: `docker ps`

### Frontend Issues

**Problem: Cannot connect to backend**
- Verify backend is running and accessible
- Check CORS settings in backend
- Check backend URL in frontend configuration

**Problem: Build failures**
- Clear npm cache: `npm cache clean --force`
- Check Node.js version (requires 18+)

---

## Security Settings

### Production Security Checklist

- [ ] Use HTTPS (configure reverse proxy with SSL/TLS)
- [ ] Secure API keys (use secrets management)
- [ ] Restrict network access (firewall rules)
- [ ] Regular security updates
- [ ] Monitor logs for suspicious activity
- [ ] Implement rate limiting
- [ ] Regular backups

### API Key Security

**Best practices:**
- Never commit `.env` files to version control
- Use environment variables in production
- Rotate API keys regularly
- Use different keys for staging and production
- Monitor API key usage

---

## Related Documentation

- [Installation Guide](Installation.md)
- [Configuration Guide](Configuration.md)
- [Logging Guide](Logging.md)
