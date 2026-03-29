from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models import Finding, Scan
from app.schemas import FindingResponse, FindingUpdate, SeverityEnum, VulnerabilityTypeEnum

router = APIRouter(prefix="/api/findings", tags=["findings"])

@router.get("/", response_model=List[FindingResponse])
async def list_findings(
    project_id: Optional[int] = None,
    scan_id: Optional[int] = None,
    severity: Optional[SeverityEnum] = None,
    vuln_type: Optional[VulnerabilityTypeEnum] = None,
    include_false_positives: bool = False,
    limit: int = Query(default=100, le=1000),
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """List findings with filters"""
    
    query = db.query(Finding)
    
    if project_id:
        query = query.filter(Finding.project_id == project_id)
    
    if scan_id:
        query = query.filter(Finding.scan_id == scan_id)
    
    if severity:
        query = query.filter(Finding.severity == severity)
    
    if vuln_type:
        query = query.filter(Finding.vulnerability_type == vuln_type)
    
    if not include_false_positives:
        query = query.filter(Finding.false_positive == False)
    
    findings = query.order_by(Finding.discovered_at.desc())\
        .limit(limit)\
        .offset(offset)\
        .all()
    
    return [FindingResponse.model_validate(f) for f in findings]

@router.get("/{finding_id}", response_model=FindingResponse)
async def get_finding(finding_id: int, db: Session = Depends(get_db)):
    """Get a specific finding"""
    
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    
    if not finding:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Finding {finding_id} not found"
        )
    
    return FindingResponse.model_validate(finding)

@router.put("/{finding_id}", response_model=FindingResponse)
async def update_finding(
    finding_id: int,
    finding_update: FindingUpdate,
    db: Session = Depends(get_db)
):
    """Update a finding (mark false positive, change severity, add notes)"""
    
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    
    if not finding:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Finding {finding_id} not found"
        )
    
    # Update fields
    update_data = finding_update.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(finding, field, value)
    
    db.commit()
    db.refresh(finding)
    
    return FindingResponse.model_validate(finding)

@router.delete("/{finding_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_finding(finding_id: int, db: Session = Depends(get_db)):
    """Delete a finding"""
    
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    
    if not finding:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Finding {finding_id} not found"
        )
    
    db.delete(finding)
    db.commit()
    
    return None

@router.get("/stats/summary")
async def get_findings_summary(
    project_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Get findings statistics"""
    
    query = db.query(Finding)
    
    if project_id:
        query = query.filter(Finding.project_id == project_id)
    
    # Get all findings
    findings = query.filter(Finding.false_positive == False).all()
    
    # Calculate statistics
    stats = {
        "total": len(findings),
        "by_severity": {},
        "by_type": {},
        "verified": sum(1 for f in findings if f.verified),
        "high_confidence": sum(1 for f in findings if f.confidence >= 80)
    }
    
    # Count by severity
    for severity in SeverityEnum:
        count = sum(1 for f in findings if f.severity == severity)
        stats["by_severity"][severity.value] = count
    
    # Count by type
    for vuln_type in VulnerabilityTypeEnum:
        count = sum(1 for f in findings if f.vulnerability_type == vuln_type)
        if count > 0:
            stats["by_type"][vuln_type.value] = count
    
    return stats
