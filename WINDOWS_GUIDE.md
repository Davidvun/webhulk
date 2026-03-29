# 🪟 WebHulk - Windows Quick Start Guide

## ⚡ Quick Fix for Docker Build Error

If you encountered the Python 3.11 error, here are 3 ways to fix it:

### Option 1: Manual Fix (Recommended)

Open `backend/Dockerfile` and replace lines 7-18 with:

```dockerfile
# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    git \
    wget \
    curl \
    unzip \
    chromium \
    build-essential \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*
```

Then remove the first line of `docker-compose.yml` (the `version: '3.8'` line).

### Option 2: Use PowerShell Script

```powershell
# Navigate to webhulk directory
cd webhulk

# Run this command to fix docker-compose.yml
(Get-Content docker-compose.yml) | Select-Object -Skip 1 | Set-Content docker-compose.yml

# Then rebuild
docker-compose up --build
```

### Option 3: Download Fixed Version

I've created a fixed version. Re-download the updated archive.

---

## 🚀 Complete Setup Instructions for Windows

### Prerequisites

1. **Docker Desktop for Windows**
   - Download: https://www.docker.com/products/docker-desktop/
   - Install and restart your computer
   - Enable WSL 2 backend (recommended)

2. **WSL 2** (Recommended)
   ```powershell
   # Run as Administrator
   wsl --install
   ```

### Installation Steps

1. **Extract WebHulk**
   ```powershell
   # Using PowerShell
   tar -xzf webhulk-fixed.tar.gz
   cd webhulk
   ```

2. **Create Data Directories**
   ```powershell
   mkdir data\projects, data\results, data\exports -Force
   ```

3. **Create .env File**
   ```powershell
   Copy-Item .env.example .env
   ```

4. **Build and Start**
   ```powershell
   docker-compose up -d --build
   ```

5. **Check Status**
   ```powershell
   docker-compose ps
   ```

6. **Access WebHulk**
   - Frontend: http://localhost:3000
   - Backend: http://localhost:8000
   - API Docs: http://localhost:8000/docs

---

## 🐛 Common Windows Issues

### Issue 1: "docker-compose: command not found"

**Solution:**
```powershell
# Use docker compose (space, not hyphen) in newer versions
docker compose up -d --build
```

### Issue 2: Port Already in Use

**Solution:**
```powershell
# Check what's using port 3000
netstat -ano | findstr :3000

# Kill the process (replace PID)
taskkill /PID <PID> /F

# Or change ports in docker-compose.yml
ports:
  - "3001:3000"  # Frontend
  - "8001:8000"  # Backend
```

### Issue 3: Slow Build on Windows

**Causes:**
- Antivirus scanning
- WSL 1 instead of WSL 2
- Not enough Docker resources

**Solutions:**
```powershell
# 1. Exclude Docker from antivirus

# 2. Check WSL version
wsl -l -v

# 3. Increase Docker resources:
# Docker Desktop → Settings → Resources
# RAM: 4GB minimum, 8GB recommended
# CPU: 2 cores minimum, 4 recommended
```

### Issue 4: Permission Denied

**Solution:**
```powershell
# Run PowerShell as Administrator
# OR
# Add your user to docker-users group
net localgroup docker-users "YourUsername" /add
```

### Issue 5: Line Ending Issues (CRLF vs LF)

**Solution:**
```powershell
# Configure Git to not convert line endings
git config --global core.autocrlf input

# Or manually fix files
(Get-Content .\start.sh -Raw) -replace "`r`n", "`n" | Set-Content .\start.sh -NoNewline
```

---

## 📊 Performance Tips for Windows

### Optimize Docker Desktop

1. **Resources** (Settings → Resources):
   - Memory: 4-8 GB
   - CPUs: 2-4 cores
   - Disk: 20GB minimum

2. **WSL 2 Integration**:
   - Use WSL 2 backend (faster)
   - Enable integration with Ubuntu

3. **File Sharing**:
   - Keep project in WSL filesystem for better performance
   - Avoid Windows filesystem (C:\Users\...) if possible

### Best Practice File Location

```bash
# Inside WSL (FAST)
/home/username/webhulk

# Windows filesystem (SLOWER)
/mnt/c/Users/HP/Documents/webhulk
```

To use WSL:
```powershell
# Open WSL
wsl

# Navigate to home
cd ~

# Extract there
tar -xzf /mnt/c/Users/HP/Downloads/webhulk-fixed.tar.gz

# Run from WSL
cd webhulk
./start.sh
```

---

## 🎯 Quick Commands Reference

### Starting Services
```powershell
# Build and start
docker-compose up -d --build

# Start existing containers
docker-compose up -d

# Start with logs visible
docker-compose up
```

### Stopping Services
```powershell
# Stop services
docker-compose down

# Stop and remove volumes (DELETES DATA!)
docker-compose down -v
```

### Viewing Logs
```powershell
# All logs
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend

# Last 50 lines
docker-compose logs --tail=50
```

### Rebuilding
```powershell
# Rebuild after changes
docker-compose up -d --build

# Force rebuild (ignore cache)
docker-compose build --no-cache
docker-compose up -d
```

### Cleaning Up
```powershell
# Remove unused Docker data
docker system prune -a

# Check disk usage
docker system df
```

---

## 🔍 Debugging

### Check Container Status
```powershell
docker-compose ps
```

Expected output:
```
NAME                  STATUS              PORTS
webhulk-backend-1     Up 2 minutes       0.0.0.0:8000->8000/tcp
webhulk-frontend-1    Up 2 minutes       0.0.0.0:3000->80/tcp
```

### Test Backend
```powershell
# Health check
curl http://localhost:8000/api/health

# Or in PowerShell
Invoke-WebRequest http://localhost:8000/api/health
```

### Test Frontend
```powershell
# Should open in browser
start http://localhost:3000
```

### Access Container Shell
```powershell
# Backend
docker-compose exec backend bash

# Frontend
docker-compose exec frontend sh
```

### View Inside Container
```powershell
# Check if tools are installed
docker-compose exec backend which subfinder
docker-compose exec backend subfinder -version

# Check Python version
docker-compose exec backend python3 --version
```

---

## 📝 Build Time Expectations

First build (downloading everything):
- Backend: 15-30 minutes (downloads Go tools)
- Frontend: 2-5 minutes (npm install)
- Total: ~20-35 minutes

Subsequent builds (with cache):
- Backend: 1-2 minutes
- Frontend: 1 minute
- Total: ~2-3 minutes

**Tip:** Let the first build complete fully. The backend downloads many security tools.

---

## ✅ Verification Checklist

After starting, verify:

```powershell
# 1. Check containers are running
docker-compose ps

# 2. Test backend
curl http://localhost:8000/api/health

# 3. Test frontend
start http://localhost:3000

# 4. Check logs for errors
docker-compose logs --tail=50

# 5. Test creating a project via UI
# Open http://localhost:3000 and create a test project
```

---

## 🎓 First Scan Tutorial

1. **Open Frontend**: http://localhost:3000

2. **Create Project**:
   - Click "New Project"
   - Name: "Test Scan"
   - Scope: `testphp.vulnweb.com` (safe test site)
   - Click "Create"

3. **Start Scan**:
   - Click "New Scan"
   - Profile: "Quick"
   - Modules: Keep "XSS" checked
   - Click "Launch Scan"

4. **Monitor**:
   - Watch real-time progress
   - Check logs streaming
   - Wait for completion (5-15 min)

5. **View Results**:
   - Go to "Findings" page
   - See discovered vulnerabilities
   - Click details to verify

---

## 🆘 Getting Help

If you're still stuck:

1. **Check logs**: `docker-compose logs -f`
2. **Share error**: Copy full error message
3. **System info**: 
   - Docker version: `docker --version`
   - Docker Compose version: `docker-compose --version`
   - Windows version: `winver`

---

## 🎯 Success Criteria

WebHulk is working when:
- ✅ `docker-compose ps` shows both containers "Up"
- ✅ http://localhost:3000 loads the UI
- ✅ http://localhost:8000/docs shows API documentation
- ✅ You can create a project
- ✅ Scans complete without errors

**Happy Hunting on Windows! 🎯**
