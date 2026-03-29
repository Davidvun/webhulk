from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models import Finding, Scan, Project
from app.schemas import ExportFormat, ExportRequest
from app.utils.exporters import ExportHandler

router = APIRouter(prefix="/api/exports", tags=["exports"])

@router.post("/")
async def export_findings(
    export_request: ExportRequest,
    db: Session = Depends(get_db)
):
    """Export findings in various formats"""
    
    # Build query
    query = db.query(Finding)
    
    if export_request.project_id:
        query = query.filter(Finding.project_id == export_request.project_id)
    
    if export_request.scan_id:
        query = query.filter(Finding.scan_id == export_request.scan_id)
    
    if not export_request.include_false_positives:
        query = query.filter(Finding.false_positive == False)
    
    if export_request.severity_filter:
        query = query.filter(Finding.severity.in_(export_request.severity_filter))
    
    findings = query.order_by(Finding.severity, Finding.discovered_at.desc()).all()
    
    if not findings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No findings match the export criteria"
        )
    
    # Get additional context for markdown
    scan = None
    project = None
    
    if export_request.scan_id:
        scan = db.query(Scan).filter(Scan.id == export_request.scan_id).first()
        if scan:
            project = db.query(Project).filter(Project.id == scan.project_id).first()
    elif export_request.project_id:
        project = db.query(Project).filter(Project.id == export_request.project_id).first()
        # Get latest scan
        scan = db.query(Scan).filter(Scan.project_id == export_request.project_id)\
            .order_by(Scan.created_at.desc()).first()
    
    # Export based on format
    if export_request.format == ExportFormat.JSON:
        content = ExportHandler.to_json(findings)
        media_type = "application/json"
        filename = "findings.json"
    
    elif export_request.format == ExportFormat.MARKDOWN:
        if not project or not scan:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Markdown export requires project and scan context"
            )
        content = ExportHandler.to_markdown(findings, project, scan)
        media_type = "text/markdown"
        filename = f"{project.name}_report.md"
    
    elif export_request.format == ExportFormat.HTTP:
        content = ExportHandler.to_http_requests(findings)
        media_type = "text/plain"
        filename = "requests.txt"
    
    elif export_request.format == ExportFormat.CSV:
        content = ExportHandler.to_csv(findings)
        media_type = "text/csv"
        filename = "findings.csv"
    
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported export format: {export_request.format}"
        )
    
    return Response(
        content=content,
        media_type=media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )
