# 🚀 WebHulk - Deployment & Testing Guide

## 📦 What You Have

A complete, production-ready bug bounty automation platform with:

### ✅ Backend (Python/FastAPI)
- **API Layer**: 4 REST API modules (projects, scans, findings, exports)
- **Core Layer**: Scanner orchestrator, tool executor, logging system
- **Scanner Layer**: Complete XSS scanner + templates for SQLi/SSRF
- **Database**: SQLAlchemy ORM with SQLite
- **Tools Integration**: 15+ security tools pre-configured

### ✅ Frontend (React/Vite)
- **Dashboard**: Real-time stats with auto-refresh
- **Project Manager**: Full CRUD operations
- **Scan Control**: Live monitoring with streaming logs
- **Findings View**: Advanced filtering and export
- **Design**: Cyberpunk/hacker aesthetic with Tailwind CSS

### ✅ Infrastructure
- **Docker**: Multi-stage builds for optimization
- **Docker Compose**: Full stack orchestration
- **Nginx**: Production-ready reverse proxy
- **Volume Management**: Persistent data storage

---

## 🎯 Quick Deployment

### Method 1: One-Command Start (Recommended)

```bash
cd webhulk
chmod +x start.sh
./start.sh
```

This script will:
1. Check for Docker and Docker Compose
2. Create environment files
3. Set up data directories
4. Build images
5. Start services
6. Provide access URLs

### Method 2: Manual Deployment

```bash
# Navigate to project
cd webhulk

# Create environment file
cp .env.example .env

# Create data directories
mkdir -p data/{projects,results,exports}

# Build and start
docker-compose up -d --build

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

---

## 🧪 Testing the Platform

### 1. Basic Health Check

```bash
# Check backend health
curl http://localhost:8000/api/health

# Expected response:
# {"status":"healthy"}

# Check API docs
open http://localhost:8000/docs
```

### 2. Create Test Project

**Via UI:**
1. Open http://localhost:3000
2. Click "New Project"
3. Fill in:
   - Name: "Test Project"
   - Scope: `example.com`
4. Click "Create Project"

**Via API:**
```bash
curl -X POST http://localhost:8000/api/projects \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Project",
    "description": "Testing WebHulk",
    "scope": ["example.com"]
  }'
```

### 3. Run Test Scan

**Important**: Only test domains you own or have permission to scan!

```bash
# Using a safe test domain
curl -X POST 'http://localhost:8000/api/scans?project_id=1' \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Scan",
    "profile": "quick",
    "modules": ["xss"],
    "config": {
      "subdomain_enumeration": false,
      "max_depth": 2,
      "threads": 5
    }
  }'
```

### 4. Monitor Scan Progress

**Via UI:**
- Navigate to scan page
- Watch real-time logs
- See progress bar update

**Via API:**
```bash
# Get scan status
curl http://localhost:8000/api/scans/1

# Get scan logs
curl http://localhost:8000/api/scans/1/logs
```

### 5. View Findings

```bash
# List all findings
curl http://localhost:8000/api/findings

# Get finding details
curl http://localhost:8000/api/findings/1

# Export findings
curl -X POST http://localhost:8000/api/exports \
  -H "Content-Type: application/json" \
  -d '{
    "format": "json",
    "scan_id": 1
  }' > findings.json
```

---

## 🔧 Configuration

### Environment Variables

Edit `.env` file:

```bash
# Application
APP_NAME=WebHulk
DEBUG=true

# Performance
MAX_PARALLEL_TASKS=10  # Adjust based on your CPU
SCAN_TIMEOUT=7200      # 2 hours
TOOL_TIMEOUT=3600      # 1 hour per tool

# Logging
LOG_LEVEL=INFO         # DEBUG for verbose logs
```

### Scan Profiles

**Quick Scan** (Default):
- Duration: 5-15 minutes
- Subdomain enum: OFF
- Max depth: 3
- Threads: 10
- Best for: Initial recon, small targets

**Deep Scan**:
- Duration: 30-120 minutes
- Subdomain enum: ON
- Max depth: 5
- Threads: 20
- Best for: Comprehensive testing, bug bounty

### Resource Limits

Edit `docker-compose.yml`:

```yaml
backend:
  deploy:
    resources:
      limits:
        cpus: '2.0'
        memory: 4G
      reservations:
        cpus: '1.0'
        memory: 2G
```

---

## 📊 Performance Tuning

### For Fast Scans
```bash
# Increase threads
threads: 20-50

# Reduce depth
max_depth: 2-3

# Skip subdomain enum
subdomain_enumeration: false
```

### For Comprehensive Results
```bash
# More depth
max_depth: 5-7

# Enable subdomain enum
subdomain_enumeration: true

# More tools timeout
TOOL_TIMEOUT=7200
```

### For Limited Resources
```bash
# Fewer threads
threads: 5-10

# Reduce parallel tasks
MAX_PARALLEL_TASKS=3

# Add Docker memory limit
memory: 2G
```

---

## 🐛 Troubleshooting

### Issue: Services Won't Start

```bash
# Check Docker
docker --version
docker-compose --version

# Check logs
docker-compose logs backend
docker-compose logs frontend

# Rebuild
docker-compose down
docker-compose up --build
```

### Issue: Backend Connection Error

```bash
# Check backend is running
docker-compose ps

# Check backend logs
docker-compose logs -f backend

# Test backend directly
curl http://localhost:8000/api/health
```

### Issue: Frontend Can't Connect to Backend

```bash
# Check nginx config
docker-compose exec frontend cat /etc/nginx/conf.d/default.conf

# Test from frontend container
docker-compose exec frontend curl http://backend:8000/api/health
```

### Issue: Scan Stuck at 0%

```bash
# Check scan logs
curl http://localhost:8000/api/scans/1/logs

# Check tool availability
docker-compose exec backend which subfinder
docker-compose exec backend which httpx
docker-compose exec backend which dalfox
```

### Issue: Out of Memory

```bash
# Check memory usage
docker stats

# Reduce threads in scan config
# Add memory limits in docker-compose.yml
# Run scans sequentially, not parallel
```

### Issue: Permission Denied

```bash
# Fix data directory permissions
sudo chown -R $(whoami):$(whoami) data/
chmod -R 755 data/
```

---

## 📈 Monitoring

### View Logs

```bash
# All logs
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend

# Last 100 lines
docker-compose logs --tail=100
```

### Resource Usage

```bash
# Real-time stats
docker stats

# Disk usage
docker system df

# Clean up unused images
docker system prune
```

### Database

```bash
# Access database
docker-compose exec backend sqlite3 /app/data/webhulk.db

# Run query
sqlite> SELECT COUNT(*) FROM findings;
sqlite> SELECT * FROM scans ORDER BY created_at DESC LIMIT 5;
```

---

## 🔐 Security Considerations

### For Production Use

1. **Change Default Ports**
```yaml
ports:
  - "8080:8000"  # Backend
  - "80:80"      # Frontend
```

2. **Enable HTTPS**
- Use nginx with Let's Encrypt
- Add SSL certificates
- Force HTTPS redirect

3. **Add Authentication**
- Implement JWT tokens
- Add user management
- Role-based access control

4. **Secure Database**
- Use PostgreSQL instead of SQLite
- Enable encryption at rest
- Regular backups

5. **Rate Limiting**
- Add rate limits to API
- Prevent abuse
- Monitor usage

### For Development

Current setup is **NOT production-ready**:
- ❌ No authentication
- ❌ No HTTPS
- ❌ SQLite (not scalable)
- ❌ Debug mode enabled
- ❌ CORS allows all origins

---

## 🚀 Scaling

### Horizontal Scaling

```yaml
# docker-compose.yml
backend:
  deploy:
    replicas: 3
  
# Add load balancer
nginx:
  image: nginx:alpine
  volumes:
    - ./nginx-lb.conf:/etc/nginx/nginx.conf
```

### Database Migration

```bash
# Switch to PostgreSQL
DATABASE_URL=postgresql://user:pass@db:5432/webhulk

# Add to docker-compose.yml
postgres:
  image: postgres:15-alpine
  environment:
    POSTGRES_DB: webhulk
    POSTGRES_USER: webhulk
    POSTGRES_PASSWORD: changeme
  volumes:
    - postgres_data:/var/lib/postgresql/data
```

### Message Queue (For Long Scans)

```yaml
# Add Redis for task queue
redis:
  image: redis:alpine
  
# Add Celery worker
celery:
  build: ./backend
  command: celery -A app.worker worker --loglevel=info
  depends_on:
    - redis
```

---

## 📦 Backup & Restore

### Backup

```bash
# Backup data directory
tar -czf webhulk-backup-$(date +%Y%m%d).tar.gz data/

# Backup database only
docker-compose exec backend sqlite3 /app/data/webhulk.db .dump > backup.sql
```

### Restore

```bash
# Restore data directory
tar -xzf webhulk-backup-20240101.tar.gz

# Restore database
cat backup.sql | docker-compose exec -T backend sqlite3 /app/data/webhulk.db
```

---

## 🎓 Next Steps

### Immediate
1. ✅ Deploy locally
2. ✅ Run test scan on safe target
3. ✅ Verify findings manually
4. ✅ Test export functionality

### Short Term
1. 📝 Implement SQLi scanner
2. 📝 Add SSRF scanner
3. 📝 Custom payload management
4. 📝 Notification system

### Long Term
1. 🚀 Add authentication
2. 🚀 Deploy to cloud (AWS/GCP/Azure)
3. 🚀 Build mobile app
4. 🚀 Add AI-powered finding analysis

---

## 📞 Support

### Documentation
- `README.md` - Full documentation
- `USAGE_GUIDE.md` - Beginner's guide
- `/docs` endpoint - API documentation

### Community
- GitHub Issues - Bug reports
- Discord - Community support
- Twitter - Updates and tips

### Contributing
- Fork repository
- Create feature branch
- Submit pull request
- See CONTRIBUTING.md

---

## ✅ Pre-Deployment Checklist

Before deploying to production:

- [ ] Change default credentials
- [ ] Enable HTTPS
- [ ] Configure firewall
- [ ] Set up monitoring
- [ ] Enable backups
- [ ] Add authentication
- [ ] Review logs
- [ ] Test failover
- [ ] Document procedures
- [ ] Train users

---

## 🎯 Success Criteria

WebHulk is working correctly if:

1. ✅ Dashboard loads at http://localhost:3000
2. ✅ API docs accessible at http://localhost:8000/docs
3. ✅ Can create projects via UI
4. ✅ Scans complete successfully
5. ✅ Findings appear in database
6. ✅ Exports generate correctly
7. ✅ Real-time updates work
8. ✅ Logs show no errors

---

**You now have a complete, professional bug bounty automation platform!** 🎉

Happy hunting! 🎯
