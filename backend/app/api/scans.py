from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.models import Scan, Project, ScanStatus, ScanLog
from app.schemas import ScanCreate, ScanResponse, ScanLogResponse
from app.core.scanner import ScanOrchestrator

router = APIRouter(prefix="/api/scans", tags=["scans"])

# Store active scan tasks
active_scans = {}

@router.post("/", response_model=ScanResponse, status_code=status.HTTP_201_CREATED)
async def create_scan(
    project_id: int,
    scan: ScanCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Create and start a new scan"""
    
    # Verify project exists
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found"
        )
    
    # Create scan record
    db_scan = Scan(
        project_id=project_id,
        name=scan.name,
        profile=scan.profile,
        modules=scan.modules,
        config=scan.config.model_dump() if scan.config else None,
        status=ScanStatus.PENDING
    )
    
    db.add(db_scan)
    db.commit()
    db.refresh(db_scan)
    
    # Start scan in background
    background_tasks.add_task(run_scan_task, db_scan.id)
    
    return ScanResponse.model_validate(db_scan)

async def run_scan_task(scan_id: int):
    """Background task to run scan"""
    from app.database import SessionLocal
    
    db = SessionLocal()
    try:
        orchestrator = ScanOrchestrator(db, scan_id)
        active_scans[scan_id] = orchestrator
        
        await orchestrator.run()
        
        # Remove from active scans
        if scan_id in active_scans:
            del active_scans[scan_id]
    
    finally:
        db.close()

@router.get("/", response_model=List[ScanResponse])
async def list_scans(
    project_id: Optional[int] = None,
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List scans with optional filters"""
    
    query = db.query(Scan)
    
    if project_id:
        query = query.filter(Scan.project_id == project_id)
    
    if status_filter:
        try:
            status_enum = ScanStatus(status_filter)
            query = query.filter(Scan.status == status_enum)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status: {status_filter}"
            )
    
    scans = query.order_by(Scan.created_at.desc()).all()
    
    return [ScanResponse.model_validate(scan) for scan in scans]

@router.get("/{scan_id}", response_model=ScanResponse)
async def get_scan(scan_id: int, db: Session = Depends(get_db)):
    """Get a specific scan"""
    
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    
    if not scan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scan {scan_id} not found"
        )
    
    return ScanResponse.model_validate(scan)

@router.post("/{scan_id}/pause", response_model=ScanResponse)
async def pause_scan(scan_id: int, db: Session = Depends(get_db)):
    """Pause a running scan"""
    
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    
    if not scan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scan {scan_id} not found"
        )
    
    if scan.status != ScanStatus.RUNNING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only running scans can be paused"
        )
    
    # Cancel the scan (will mark as cancelled)
    if scan_id in active_scans:
        active_scans[scan_id].cancel()
    
    scan.status = ScanStatus.PAUSED
    scan.can_resume = True
    db.commit()
    db.refresh(scan)
    
    return ScanResponse.model_validate(scan)

@router.post("/{scan_id}/resume", response_model=ScanResponse)
async def resume_scan(
    scan_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Resume a paused scan"""
    
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    
    if not scan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scan {scan_id} not found"
        )
    
    if scan.status != ScanStatus.PAUSED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only paused scans can be resumed"
        )
    
    if not scan.can_resume:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This scan cannot be resumed"
        )
    
    # Resume in background
    scan.status = ScanStatus.RUNNING
    db.commit()
    
    background_tasks.add_task(resume_scan_task, scan_id)
    
    db.refresh(scan)
    return ScanResponse.model_validate(scan)

async def resume_scan_task(scan_id: int):
    """Background task to resume scan"""
    from app.database import SessionLocal
    
    db = SessionLocal()
    try:
        orchestrator = ScanOrchestrator(db, scan_id)
        active_scans[scan_id] = orchestrator
        
        await orchestrator.resume()
        
        if scan_id in active_scans:
            del active_scans[scan_id]
    
    finally:
        db.close()

@router.delete("/{scan_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_scan(scan_id: int, db: Session = Depends(get_db)):
    """Delete a scan and all associated findings"""
    
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    
    if not scan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scan {scan_id} not found"
        )
    
    # Cannot delete running scans
    if scan.status == ScanStatus.RUNNING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete a running scan. Pause it first."
        )
    
    db.delete(scan)
    db.commit()
    
    return None

@router.get("/{scan_id}/logs", response_model=List[ScanLogResponse])
async def get_scan_logs(
    scan_id: int,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get scan logs"""
    
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    
    if not scan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scan {scan_id} not found"
        )
    
    logs = db.query(ScanLog)\
        .filter(ScanLog.scan_id == scan_id)\
        .order_by(ScanLog.timestamp.desc())\
        .limit(limit)\
        .all()
    
    return [ScanLogResponse.model_validate(log) for log in logs]
