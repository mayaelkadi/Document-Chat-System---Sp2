# Admin Guide - Logging

This document describes logging configuration, log locations, and troubleshooting using logs.

---

## Log Locations

### Backend Logs

**Docker Deployment:**
- **Location:** Docker container stdout/stderr
- **View:** `docker-compose logs backend`
- **Persistent logs:** Not stored on disk by default

**Uvicorn Access Logs:**
- Logs all HTTP requests automatically
- Format: Standard HTTP access log format
- Location: stdout/stderr

### Frontend Logs

**Production (Nginx):**
- **Access logs:** Inside container at `/var/log/nginx/access.log`
- **Error logs:** Inside container at `/var/log/nginx/error.log`
- **View:** `docker-compose logs frontend`

**Development:**
- Browser console and terminal output
- View in Browser DevTools Console

---

## Logging Configuration

### Backend Log Levels

Set `LOG_LEVEL` in `backend/.env`:

```env
LOG_LEVEL=INFO
```

**Available levels:**
- `DEBUG` - Detailed information for debugging
- `INFO` - General informational messages (default)
- `WARNING` - Warning messages for non-critical issues
- `ERROR` - Error messages
- `CRITICAL` - Critical errors

**Recommendations:**
- Development: `DEBUG`
- Staging: `INFO`
- Production: `WARNING` or `ERROR`

---

## Viewing Logs

### Docker Compose Commands

**View all logs:**
```bash
docker-compose logs -f
```

**View specific service:**
```bash
# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend
```

**View last N lines:**
```bash
docker-compose logs --tail=100 backend
```

**View logs since specific time:**
```bash
docker-compose logs --since 2026-02-08T10:00:00 backend
```

**View logs without following:**
```bash
docker-compose logs backend | less
```

---

## Log Patterns

### Successful Requests

```
INFO:     "GET /api/health HTTP/1.1" 200 OK
INFO:     "POST /api/auth/login HTTP/1.1" 200 OK
INFO:     "GET /api/projects/ HTTP/1.1" 200 OK
INFO:     "POST /api/chat/ HTTP/1.1" 200 OK
```

### Authentication Events

```
INFO:     User login: username='john'
INFO:     Session created: session_id='abc123', expires_at='2026-03-10'
INFO:     Session validated: user_id=5
WARNING:  Invalid session: session_id='xyz789'
ERROR:    Session expired: session_id='def456'
```

### Project Operations

```
INFO:     Project created: id=10, name='Research Papers', owner=5
INFO:     Document uploaded: project_id=10, filename='paper.pdf'
INFO:     Processing document: document_id='uuid123', project_id=10
INFO:     Document indexed: document_id='uuid123', chunks=42
ERROR:    Project not found: project_id=99
ERROR:    Access denied: user_id=3, project_id=10
```

### Errors

```
ERROR:    API key validation failed
ERROR:    Document processing failed: FileNotFoundError
ERROR:    Connection to Gemini API failed
ERROR:    Database error: IntegrityError
ERROR:    Session validation failed
```

### Warnings

```
WARNING:  OpenAI API unavailable, using sentence-transformers
WARNING:  Large document detected, processing may take longer
WARNING:  Session expired, authentication required
WARNING:  Project has no documents
```

---

## Searching Logs

### Using Grep

**Search for errors:**
```bash
docker-compose logs backend | grep -i error
```

**Search for specific keyword:**
```bash
docker-compose logs backend | grep -i "api key"
```

**Search authentication issues:**
```bash
docker-compose logs backend | grep -i "session\|login\|auth"
```

**Search project operations:**
```bash
docker-compose logs backend | grep -i "project"
```

**Search document processing:**
```bash
docker-compose logs backend | grep -i "document\|upload\|processing"
```

**Search database operations:**
```bash
docker-compose logs backend | grep -i "database\|sqlalchemy"
```

### Follow Logs with Filter

```bash
# Follow logs and filter for errors
docker-compose logs -f backend | grep ERROR

# Follow and highlight matches
docker-compose logs -f backend | grep --color -i "error\|warning"
```

---

## Log Rotation

### Docker Log Rotation

Configure in `docker-compose.yml`:

```yaml
services:
  backend:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
  frontend:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

This keeps last 3 files of 10MB each.

### Manual Docker Run

```bash
docker run --log-opt max-size=10m --log-opt max-file=3 ...
```

---

## Troubleshooting with Logs

### Backend Won't Start

```bash
# Check backend logs for startup errors
docker-compose logs backend

# Common issues to look for:
# - "API key missing" - Check .env file
# - "Port already in use" - Check port conflicts
# - "Permission denied" - Check file permissions
# - "Module not found" - Missing dependencies
```

### Authentication Issues

```bash
# Check for session-related errors
docker-compose logs backend | grep -i "session\|auth"

# Look for:
# - "Invalid or expired session"
# - "Session not found"
# - "Authentication required"
```

### Document Upload Failures

```bash
# Check document processing logs
docker-compose logs backend | grep -i "document\|upload"

# Look for:
# - "FileNotFoundError"
# - "Processing failed"
# - "Unsupported file type"
```

### Database Errors

```bash
# Check database operations
docker-compose logs backend | grep -i "database\|sqlite"

# Look for:
# - "IntegrityError"
# - "OperationalError"
# - "Database locked"
```

### API Connection Issues

```bash
# Check API-related errors
docker-compose logs backend | grep -i "api\|gemini\|openai"

# Look for:
# - "API key validation failed"
# - "Connection to Gemini API failed"
# - "OpenAI API unavailable"
```

---

## Log Retention

### Recommended Retention

- **Development:** 7 days
- **Staging:** 30 days
- **Production:** 90 days (or per compliance requirements)

### Disk Space Management

**Monitor log size:**
```bash
# Check Docker log size
docker system df

# Check individual container logs
docker inspect --format='{{.LogPath}}' <container-name>
ls -lh $(docker inspect --format='{{.LogPath}}' <container-name>)
```

**Clean old logs:**
```bash
# Clean Docker system (removes stopped containers, unused images, etc.)
docker system prune

# More aggressive cleanup
docker system prune -a
```

---

## Security Considerations

### Sensitive Information

**Never log:**
- API keys
- Passwords
- Full session IDs (only partial IDs for debugging)
- Personal user data
- Full document content

**Current implementation:**
- API keys are not logged
- Session IDs may be logged for debugging (consider security)
- User queries may be logged (consider privacy)
- Document content is not logged in full
- Database queries not logged in production

### Authentication Logging

- **Login events:** Username logged (no password)
- **Session creation:** Session ID and expiration logged
- **Session validation:** User ID logged
- **Failed authentication:** Log reason but not sensitive details

### Log Access Control

```bash
# Restrict log file permissions
chmod 640 *.log

# Use secure log storage
# Implement log access auditing
# Encrypt logs in transit and at rest (if required)
```

---

## Exporting Logs

### Save Logs to File

```bash
# Export all logs
docker-compose logs > logs-$(date +%Y%m%d).txt

# Export backend logs only
docker-compose logs backend > backend-logs-$(date +%Y%m%d).txt

# Export with timestamps
docker-compose logs -t backend > backend-logs-$(date +%Y%m%d).txt
```

### Continuous Log Export

```bash
# Stream logs to file
docker-compose logs -f backend >> backend-logs.txt
```

---

## Advanced Logging

### Structured Logging

For production, consider implementing structured logging (JSON format) for easier parsing and analysis.

### External Logging Services

Options for centralized logging:
- **ELK Stack** (Elasticsearch, Logstash, Kibana)
- **Splunk**
- **CloudWatch** (AWS)
- **Azure Monitor** (Azure)
- **Google Cloud Logging** (GCP)
- **Datadog**
- **New Relic**

### Docker Logging Drivers

Configure alternative logging drivers in `docker-compose.yml`:

```yaml
services:
  backend:
    logging:
      driver: "syslog"
      options:
        syslog-address: "tcp://logs.example.com:514"
```

Available drivers:
- `json-file` (default)
- `syslog`
- `journald`
- `gelf`
- `fluentd`
- `awslogs`
- `splunk`

---

## Related Documentation

- [Admin Guide Overview](Overview.md)
- [Installation Guide](Installation.md)
- [Configuration Guide](Configuration.md)
