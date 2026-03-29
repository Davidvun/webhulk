from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db
from app.models import Project, Scan, Finding
from app.schemas import ProjectCreate, ProjectUpdate, ProjectResponse

router = APIRouter(prefix="/api/projects", tags=["projects"])

@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """Create a new project"""
    
    # Check if project name already exists
    existing = db.query(Project).filter(Project.name == project.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Project with name '{project.name}' already exists"
        )
    
    # Validate scope
    if not project.scope or len(project.scope) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one target must be provided in scope"
        )
    
    # Create project
    db_project = Project(
        name=project.name,
        description=project.description,
        scope=project.scope
    )
    
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    
    # Add counts
    response = ProjectResponse.model_validate(db_project)
    response.scan_count = 0
    response.finding_count = 0
    
    return response

@router.get("/", response_model=List[ProjectResponse])
async def list_projects(db: Session = Depends(get_db)):
    """List all projects with statistics"""
    
    projects = db.query(Project).order_by(Project.created_at.desc()).all()
    
    response_projects = []
    for project in projects:
        scan_count = db.query(Scan).filter(Scan.project_id == project.id).count()
        finding_count = db.query(Finding).filter(Finding.project_id == project.id).count()
        
        proj_dict = ProjectResponse.model_validate(project)
        proj_dict.scan_count = scan_count
        proj_dict.finding_count = finding_count
        
        response_projects.append(proj_dict)
    
    return response_projects

@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: int, db: Session = Depends(get_db)):
    """Get a specific project"""
    
    project = db.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found"
        )
    
    scan_count = db.query(Scan).filter(Scan.project_id == project.id).count()
    finding_count = db.query(Finding).filter(Finding.project_id == project.id).count()
    
    proj_dict = ProjectResponse.model_validate(project)
    proj_dict.scan_count = scan_count
    proj_dict.finding_count = finding_count
    
    return proj_dict

@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: int,
    project_update: ProjectUpdate,
    db: Session = Depends(get_db)
):
    """Update a project"""
    
    project = db.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found"
        )
    
    # Update fields
    update_data = project_update.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(project, field, value)
    
    project.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(project)
    
    scan_count = db.query(Scan).filter(Scan.project_id == project.id).count()
    finding_count = db.query(Finding).filter(Finding.project_id == project.id).count()
    
    proj_dict = ProjectResponse.model_validate(project)
    proj_dict.scan_count = scan_count
    proj_dict.finding_count = finding_count
    
    return proj_dict

@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(project_id: int, db: Session = Depends(get_db)):
    """Delete a project and all associated scans and findings"""
    
    project = db.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found"
        )
    
    # Delete project (cascade will handle scans and findings)
    db.delete(project)
    db.commit()
    
    return None
