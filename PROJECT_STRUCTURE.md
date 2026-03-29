# WebHulk - Modular Bug Bounty Automation Platform

## 📂 Project Structure

```
webhulk/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI application entry
│   │   ├── config.py               # Configuration management
│   │   ├── database.py             # Database setup (SQLite)
│   │   ├── models.py               # SQLAlchemy models
│   │   ├── schemas.py              # Pydantic schemas
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── projects.py         # Project management endpoints
│   │   │   ├── scans.py            # Scan control endpoints
│   │   │   ├── findings.py         # Results endpoints
│   │   │   └── exports.py          # Export endpoints
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── scanner.py          # Main scanner orchestrator
│   │   │   ├── executor.py         # Tool execution engine
│   │   │   └── logger.py           # Logging system
│   │   ├── scanners/
│   │   │   ├── __init__.py
│   │   │   ├── base.py             # Base scanner class
│   │   │   ├── xss.py              # XSS module
│   │   │   ├── sqli.py             # SQLi module (template)
│   │   │   └── ssrf.py             # SSRF module (template)
│   │   ├── tools/
│   │   │   ├── __init__.py
│   │   │   ├── recon.py            # Recon tools wrapper
│   │   │   ├── crawler.py          # Crawling tools wrapper
│   │   │   └── fuzzer.py           # Fuzzing tools wrapper
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── parsers.py          # Output parsers
│   │       ├── validators.py       # Input validators
│   │       └── exporters.py        # Export handlers
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── App.jsx
│   │   ├── index.jsx
│   │   ├── components/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── ProjectManager.jsx
│   │   │   ├── ScanControl.jsx
│   │   │   ├── FindingsView.jsx
│   │   │   ├── VulnDetail.jsx
│   │   │   ├── LiveLogs.jsx
│   │   │   └── ExportModal.jsx
│   │   ├── api/
│   │   │   └── client.js
│   │   └── styles/
│   │       └── tailwind.css
│   ├── package.json
│   ├── vite.config.js
│   └── Dockerfile
├── data/
│   ├── projects/
│   ├── results/
│   └── exports/
├── docker-compose.yml
├── .env.example
└── README.md
```

## 🔧 Technology Stack

**Backend:**
- FastAPI (Python 3.11+)
- SQLAlchemy + SQLite
- asyncio for parallel execution
- WebSocket for live logs

**Frontend:**
- React 18 + Vite
- Tailwind CSS
- Axios for API calls
- React Query for state management

**Tools:**
- All security tools run in Docker container
- Results stored in structured JSON + raw outputs

## 🚀 Features

1. **Multi-Project Support**
2. **Modular Scanner Architecture**
3. **Real-time Scan Logs**
4. **Resume Capability**
5. **Scan Profiles (Quick/Deep)**
6. **Custom Payloads**
7. **Multiple Export Formats**
8. **Plugin System for New Vulnerabilities**
