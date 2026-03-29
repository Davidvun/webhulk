from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import settings
from app.database import init_db
from app.core.logger import logger
from app.api import projects, scans, findings, exports

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info("Initializing database...")
    init_db()
    logger.info("Database initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Modular Bug Bounty Automation Platform",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(projects.router)
app.include_router(scans.router)
app.include_router(findings.router)
app.include_router(exports.router)

@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.get("/api/stats")
async def get_stats(db = None):
    """Get dashboard statistics"""
    from app.database import get_db
    from app.models import Project, Scan, Finding, ScanStatus
    from app.schemas import DashboardStats
    
    db = next(get_db())
    
    try:
        total_projects = db.query(Project).count()
        total_scans = db.query(Scan).count()
        total_findings = db.query(Finding).filter(Finding.false_positive == False).count()
        active_scans = db.query(Scan).filter(Scan.status == ScanStatus.RUNNING).count()
        
        # Findings by severity
        findings = db.query(Finding).filter(Finding.false_positive == False).all()
        findings_by_severity = {}
        for severity in ["critical", "high", "medium", "low", "info"]:
            count = sum(1 for f in findings if f.severity.value == severity)
            findings_by_severity[severity] = count
        
        # Recent findings
        recent_findings = db.query(Finding)\
            .filter(Finding.false_positive == False)\
            .order_by(Finding.discovered_at.desc())\
            .limit(10)\
            .all()
        
        # Recent scans
        recent_scans = db.query(Scan)\
            .order_by(Scan.created_at.desc())\
            .limit(5)\
            .all()
        
        from app.schemas import FindingResponse, ScanResponse
        
        return {
            "total_projects": total_projects,
            "total_scans": total_scans,
            "total_findings": total_findings,
            "active_scans": active_scans,
            "findings_by_severity": findings_by_severity,
            "recent_findings": [FindingResponse.model_validate(f) for f in recent_findings],
            "recent_scans": [ScanResponse.model_validate(s) for s in recent_scans]
        }
    finally:
        db.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
