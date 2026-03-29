# 🎯 WebHulk - Modular Bug Bounty Automation Platform

<div align="center">

![WebHulk Banner](https://img.shields.io/badge/WebHulk-Bug%20Bounty%20Arsenal-green?style=for-the-badge)
![Version](https://img.shields.io/badge/version-1.0.0-blue?style=for-the-badge)
![License](https://img.shields.io/badge/license-MIT-purple?style=for-the-badge)

**Professional-grade vulnerability hunting automation for beginners and experts**

[Features](#-features) • [Quick Start](#-quick-start) • [Documentation](#-documentation) • [Architecture](#-architecture)

</div>

---

## 🎯 Overview

WebHulk is a comprehensive bug bounty automation platform designed to help security researchers discover vulnerabilities efficiently. Built with a modular architecture, it currently focuses on XSS (Cross-Site Scripting) detection with plans to expand to SQLi, SSRF, and other vulnerability types.

### Why WebHulk?

- 🚀 **Automated Pipeline**: Complete recon → crawling → fuzzing → reporting
- 🎨 **Beautiful UI**: Modern, cyberpunk-inspired dashboard with real-time updates
- 🐳 **Docker-Based**: Works seamlessly on Windows, macOS, and Linux
- 🔌 **Modular Design**: Easy to add new vulnerability scanners
- 📊 **Professional Reports**: Export to Markdown, JSON, CSV, or HTTP requests
- 🎯 **Beginner Friendly**: Perfect for those hunting their first bug

---

## ✨ Features

### Core Capabilities

- **Multi-Project Management**: Organize scans by target/program
- **Automated Reconnaissance**:
  - Subdomain enumeration (subfinder)
  - Live host detection (httpx)
  - URL collection (waybackurls, gau)
- **Intelligent Crawling**:
  - Multiple crawlers (katana, hakrawler, gospider)
  - JavaScript parsing
  - Deep link discovery
- **Smart Deduplication**:
  - URL normalization (uro)
  - Pattern-based filtering (gf)
  - Unique endpoint detection
- **XSS Detection**:
  - Reflected, DOM-based, and Stored XSS
  - Custom payload support
  - dalfox integration
- **Real-Time Monitoring**:
  - Live scan progress
  - Streaming logs
  - Finding notifications
- **Advanced Exports**:
  - Bug bounty reports (Markdown)
  - Structured data (JSON, CSV)
  - Tool integration (HTTP requests for Burp/Caido)

### Scan Profiles

- **Quick Scan**: Fast, essential checks (5-15 min)
- **Deep Scan**: Comprehensive crawl with subdomain enum (30-120 min)
- **Custom**: Full control over scan parameters

---

## 🚀 Quick Start

### Prerequisites

- Docker 20.10+
- Docker Compose 2.0+
- 4GB+ RAM recommended
- 10GB+ disk space

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/webhulk.git
cd webhulk

# Copy environment file
cp .env.example .env

# Build and start services
docker-compose up -d --build

# Check status
docker-compose ps
```

### Access

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### First Scan

1. Navigate to http://localhost:3000
2. Click **"New Project"**
3. Add your target scope (e.g., `example.com`)
4. Click **"New Scan"**
5. Configure scan settings
6. Click **"Launch Scan"**
7. Monitor progress in real-time!

---

## 📚 Documentation

### Project Structure

```
webhulk/
├── backend/              # Python FastAPI backend
│   ├── app/
│   │   ├── api/         # REST API endpoints
│   │   ├── core/        # Scanner orchestration
│   │   ├── scanners/    # Vulnerability modules
│   │   ├── models.py    # Database models
│   │   └── schemas.py   # API schemas
│   └── Dockerfile
├── frontend/            # React frontend
│   ├── src/
│   │   ├── components/  # UI components
│   │   └── api/        # API client
│   └── Dockerfile
├── data/               # Persistent storage
│   ├── projects/       # Project data
│   ├── results/        # Scan results
│   └── exports/        # Exported reports
└── docker-compose.yml
```

### Integrated Tools

| Category | Tools | Purpose |
|----------|-------|---------|
| **Subdomain Discovery** | subfinder | Passive subdomain enumeration |
| **Live Detection** | httpx | HTTP probe and verification |
| **URL Collection** | gau, waybackurls | Archive mining |
| **Crawling** | katana, hakrawler, gospider | Active spidering |
| **Filtering** | gf, uro, anew | Smart deduplication |
| **XSS Scanning** | dalfox | Vulnerability detection |
| **Additional** | nuclei, ffuf | Template scanning, fuzzing |

### API Endpoints

#### Projects
```bash
# List all projects
GET /api/projects

# Create new project
POST /api/projects
{
  "name": "Acme Corp",
  "description": "Bug bounty program",
  "scope": ["example.com", "*.example.com"]
}

# Get project details
GET /api/projects/{id}

# Delete project
DELETE /api/projects/{id}
```

#### Scans
```bash
# Start a scan
POST /api/scans?project_id={id}
{
  "name": "Initial Scan",
  "profile": "quick",
  "modules": ["xss"],
  "config": {
    "subdomain_enumeration": false,
    "max_depth": 3,
    "threads": 10
  }
}

# Get scan status
GET /api/scans/{id}

# Pause/Resume scan
POST /api/scans/{id}/pause
POST /api/scans/{id}/resume

# Get scan logs
GET /api/scans/{id}/logs
```

#### Findings
```bash
# List findings
GET /api/findings?project_id={id}&severity=high

# Get finding details
GET /api/findings/{id}

# Update finding
PUT /api/findings/{id}
{
  "severity": "critical",
  "verified": true,
  "notes": "Confirmed with PoC"
}

# Mark false positive
PUT /api/findings/{id}
{
  "false_positive": true
}
```

#### Exports
```bash
# Export findings
POST /api/exports
{
  "format": "markdown",
  "project_id": 1,
  "include_false_positives": false,
  "severity_filter": ["critical", "high"]
}
```

---

## 🏗️ Architecture

### Backend Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     FastAPI Application                 │
├─────────────────────────────────────────────────────────┤
│  API Layer (REST endpoints)                            │
├─────────────────────────────────────────────────────────┤
│  Core Layer                                             │
│  ├─ ScanOrchestrator   (Manages scan lifecycle)        │
│  ├─ ToolExecutor       (Runs security tools)           │
│  └─ Logger             (Structured logging)             │
├─────────────────────────────────────────────────────────┤
│  Scanner Layer (Modular vulnerability detection)        │
│  ├─ BaseScanner        (Abstract base class)           │
│  ├─ XSSScanner         (Complete XSS pipeline)         │
│  ├─ SQLiScanner        (Coming soon)                   │
│  └─ SSRFScanner        (Coming soon)                   │
├─────────────────────────────────────────────────────────┤
│  Data Layer                                             │
│  └─ SQLAlchemy ORM + SQLite                           │
└─────────────────────────────────────────────────────────┘
```

### Scan Pipeline

```
1. RECON
   ├─ Subdomain enumeration (optional)
   └─ Live host detection

2. URL COLLECTION
   ├─ Archive sources (waybackurls, gau)
   └─ Active crawling (katana, hakrawler, gospider)

3. PROCESSING
   ├─ Deduplication (uro, anew)
   └─ Parameter filtering (gf patterns)

4. FUZZING
   └─ Vulnerability testing (dalfox)

5. REPORTING
   ├─ Store findings in database
   └─ Generate exports
```

### Database Schema

```sql
-- Projects table
projects (id, name, description, scope, created_at, updated_at)

-- Scans table
scans (
  id, project_id, name, profile, status, 
  current_stage, progress_percentage,
  total_urls, total_findings,
  started_at, completed_at
)

-- Findings table
findings (
  id, project_id, scan_id,
  vulnerability_type, severity,
  url, parameter, payload, evidence,
  confidence, verified, false_positive
)

-- Scan logs table
scan_logs (id, scan_id, timestamp, level, stage, message)
```

---

## 🔧 Configuration

### Environment Variables

```bash
# Application
APP_NAME=WebHulk
DEBUG=true

# Server
HOST=0.0.0.0
PORT=8000

# Scan Settings
MAX_PARALLEL_TASKS=10
SCAN_TIMEOUT=7200
TOOL_TIMEOUT=3600

# Logging
LOG_LEVEL=INFO
```

### Scan Profiles

Edit scan configuration in the UI or via API:

```json
{
  "subdomain_enumeration": true,
  "active_scan": true,
  "max_depth": 5,
  "max_urls": null,
  "threads": 20,
  "custom_payloads": [
    "<script>alert(1)</script>",
    "\"><svg/onload=alert(1)>"
  ]
}
```

---

## 🛠️ Development

### Adding a New Scanner Module

1. Create scanner class in `backend/app/scanners/`:

```python
from app.scanners.base import BaseScanner

class SQLiScanner(BaseScanner):
    async def run(self, scope: List[str]) -> Dict[str, Any]:
        # Implement scan pipeline
        pass
    
    async def parse_results(self) -> List[Dict[str, Any]]:
        # Parse tool output into findings
        pass
```

2. Register in orchestrator (`backend/app/core/scanner.py`):

```python
if "sqli" in self.scan.modules:
    scanners.append(("sqli", SQLiScanner(self.executor, self.config)))
```

3. Update frontend module list in `ScanControl.jsx`

### Running Tests

```bash
# Backend tests
cd backend
python -m pytest

# Frontend tests
cd frontend
npm test
```

### Development Mode

```bash
# Backend only (with hot reload)
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend only (with hot reload)
cd frontend
npm install
npm run dev
```

---

## 📊 Performance

### Benchmarks

| Scan Profile | Targets | Duration | URLs Found | Memory Usage |
|--------------|---------|----------|------------|--------------|
| Quick | 1 domain | 5-15 min | ~500-2k | ~500MB |
| Quick | 5 domains | 15-30 min | ~2k-5k | ~1GB |
| Deep | 1 domain | 30-60 min | ~5k-20k | ~2GB |
| Deep | 5 domains | 1-2 hours | ~20k-50k | ~4GB |

### Optimization Tips

- Use Quick profile for reconnaissance
- Run Deep scans overnight
- Adjust thread count based on your bandwidth
- Use custom payloads for targeted testing

---

## 🤝 Contributing

We welcome contributions! Areas we need help:

- [ ] SQLi scanner implementation
- [ ] SSRF scanner implementation
- [ ] Open redirect detection
- [ ] LFI/RFI scanning
- [ ] Custom wordlists management
- [ ] Authentication support
- [ ] Notification system (Discord, Slack)
- [ ] Advanced filtering logic

### Contribution Guidelines

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## 📜 License

This project is licensed under the MIT License - see LICENSE file for details.

---

## ⚠️ Disclaimer

**WebHulk is designed for authorized security testing only.**

- Only scan targets you have permission to test
- Respect bug bounty program scope
- Follow responsible disclosure practices
- Be aware of rate limiting and API quotas
- Use ethically and legally

The developers are not responsible for misuse or damage caused by this tool.

---

## 🙏 Acknowledgments

Built with these amazing open-source tools:

- [subfinder](https://github.com/projectdiscovery/subfinder) - Subdomain discovery
- [httpx](https://github.com/projectdiscovery/httpx) - HTTP toolkit
- [katana](https://github.com/projectdiscovery/katana) - Web crawler
- [dalfox](https://github.com/hahwul/dalfox) - XSS scanner
- [gau](https://github.com/lc/gau) - URL fetcher
- [uro](https://github.com/s0md3v/uro) - URL deduplicator

---

## 📞 Support

- 🐛 [Report Bug](https://github.com/yourusername/webhulk/issues)
- 💡 [Request Feature](https://github.com/yourusername/webhulk/issues)
- 📖 [Documentation](https://github.com/yourusername/webhulk/wiki)
- 💬 [Discord Community](https://discord.gg/webhulk)

---

<div align="center">

**Happy Hunting! 🎯**

Made with ❤️ by security researchers, for security researchers

[⬆ Back to Top](#-webhulk---modular-bug-bounty-automation-platform)

</div>
