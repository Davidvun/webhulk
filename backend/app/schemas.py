from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

# Enums
class ScanStatusEnum(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ScanProfileEnum(str, Enum):
    QUICK = "quick"
    DEEP = "deep"
    CUSTOM = "custom"

class VulnerabilityTypeEnum(str, Enum):
    XSS_REFLECTED = "xss_reflected"
    XSS_DOM = "xss_dom"
    XSS_STORED = "xss_stored"
    SQLI = "sqli"
    SSRF = "ssrf"
    OPEN_REDIRECT = "open_redirect"

class SeverityEnum(str, Enum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

# Base schemas
class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    scope: List[str] = Field(..., min_items=1)

class ProjectCreate(ProjectBase):
    pass

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    scope: Optional[List[str]] = None

class ProjectResponse(ProjectBase):
    id: int
    created_at: datetime
    updated_at: datetime
    scan_count: Optional[int] = 0
    finding_count: Optional[int] = 0
    
    class Config:
        from_attributes = True

# Scan schemas
class ScanConfig(BaseModel):
    # Recon settings
    subdomain_enumeration: bool = True
    active_scan: bool = True
    
    # Crawling settings
    max_depth: int = 3
    max_urls: Optional[int] = None
    
    # Fuzzing settings
    custom_payloads: Optional[List[str]] = None
    threads: int = 10
    
    # Tool-specific overrides
    tool_args: Optional[Dict[str, str]] = None

class ScanCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    profile: ScanProfileEnum = ScanProfileEnum.QUICK
    modules: List[str] = Field(default=["xss"])
    config: Optional[ScanConfig] = None

class ScanResponse(BaseModel):
    id: int
    project_id: int
    name: str
    profile: ScanProfileEnum
    status: ScanStatusEnum
    current_stage: Optional[str] = None
    progress_percentage: int
    total_urls: int
    total_findings: int
    findings_by_severity: Optional[Dict[str, int]] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[int] = None
    can_resume: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Finding schemas
class FindingBase(BaseModel):
    vulnerability_type: VulnerabilityTypeEnum
    severity: SeverityEnum
    url: str
    parameter: Optional[str] = None
    payload: str
    evidence: Optional[str] = None
    confidence: int = Field(default=100, ge=0, le=100)

class FindingCreate(FindingBase):
    scan_id: int
    request_raw: Optional[str] = None
    response_raw: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class FindingResponse(FindingBase):
    id: int
    project_id: int
    scan_id: int
    request_raw: Optional[str] = None
    response_raw: Optional[str] = None
    false_positive: bool
    verified: bool
    notes: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    discovered_at: datetime
    
    class Config:
        from_attributes = True

class FindingUpdate(BaseModel):
    severity: Optional[SeverityEnum] = None
    false_positive: Optional[bool] = None
    verified: Optional[bool] = None
    notes: Optional[str] = None

# Log schemas
class ScanLogResponse(BaseModel):
    id: int
    scan_id: int
    timestamp: datetime
    level: str
    stage: Optional[str] = None
    message: str
    data: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True

# Export schemas
class ExportFormat(str, Enum):
    JSON = "json"
    MARKDOWN = "markdown"
    HTTP = "http"
    CSV = "csv"

class ExportRequest(BaseModel):
    format: ExportFormat
    scan_id: Optional[int] = None
    project_id: Optional[int] = None
    include_false_positives: bool = False
    severity_filter: Optional[List[SeverityEnum]] = None

# Statistics schemas
class DashboardStats(BaseModel):
    total_projects: int
    total_scans: int
    total_findings: int
    active_scans: int
    findings_by_severity: Dict[str, int]
    recent_findings: List[FindingResponse]
    recent_scans: List[ScanResponse]

# Scope import schemas
class ScopeImportRequest(BaseModel):
    format: str = Field(..., pattern="^(txt|json|manual)$")
    content: Optional[str] = None  # For txt
    data: Optional[List[str]] = None  # For manual/json
    
    @validator('data', always=True)
    def validate_scope(cls, v, values):
        if values.get('format') == 'manual' and not v:
            raise ValueError("data is required for manual format")
        return v
