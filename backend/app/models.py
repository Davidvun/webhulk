from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, JSON, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()

class ScanStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ScanProfile(str, enum.Enum):
    QUICK = "quick"
    DEEP = "deep"
    CUSTOM = "custom"

class VulnerabilityType(str, enum.Enum):
    XSS_REFLECTED = "xss_reflected"
    XSS_DOM = "xss_dom"
    XSS_STORED = "xss_stored"
    SQLI = "sqli"
    SSRF = "ssrf"
    OPEN_REDIRECT = "open_redirect"
    LFI = "lfi"
    RFI = "rfi"
    XXE = "xxe"

class Severity(str, enum.Enum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class Project(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    scope = Column(JSON, nullable=False)  # List of domains/URLs
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    scans = relationship("Scan", back_populates="project", cascade="all, delete-orphan")
    findings = relationship("Finding", back_populates="project", cascade="all, delete-orphan")

class Scan(Base):
    __tablename__ = "scans"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    name = Column(String, nullable=False)
    profile = Column(Enum(ScanProfile), default=ScanProfile.QUICK)
    status = Column(Enum(ScanStatus), default=ScanStatus.PENDING, index=True)
    
    # Scan configuration
    config = Column(JSON, nullable=True)  # Custom tool settings
    modules = Column(JSON, nullable=False)  # List of enabled modules (xss, sqli, etc.)
    
    # Progress tracking
    current_stage = Column(String, nullable=True)
    progress_percentage = Column(Integer, default=0)
    
    # Results summary
    total_urls = Column(Integer, default=0)
    total_findings = Column(Integer, default=0)
    findings_by_severity = Column(JSON, nullable=True)  # {"critical": 0, "high": 2, ...}
    
    # Timing
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    
    # Resume capability
    resume_data = Column(JSON, nullable=True)  # State for resuming
    can_resume = Column(Boolean, default=False)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="scans")
    findings = relationship("Finding", back_populates="scan", cascade="all, delete-orphan")
    logs = relationship("ScanLog", back_populates="scan", cascade="all, delete-orphan")

class Finding(Base):
    __tablename__ = "findings"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    scan_id = Column(Integer, ForeignKey("scans.id"), nullable=False)
    
    # Vulnerability details
    vulnerability_type = Column(Enum(VulnerabilityType), nullable=False, index=True)
    severity = Column(Enum(Severity), nullable=False, index=True)
    
    # Location
    url = Column(Text, nullable=False)
    parameter = Column(String, nullable=True)
    
    # Exploitation
    payload = Column(Text, nullable=False)
    evidence = Column(Text, nullable=True)  # Response snippet or DOM change
    
    # Request/Response
    request_raw = Column(Text, nullable=True)
    response_raw = Column(Text, nullable=True)
    
    # Additional data
    confidence = Column(Integer, default=100)  # 0-100
    false_positive = Column(Boolean, default=False)
    verified = Column(Boolean, default=False)
    notes = Column(Text, nullable=True)
    metadata = Column(JSON, nullable=True)  # Tool-specific data
    
    # Timestamps
    discovered_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="findings")
    scan = relationship("Scan", back_populates="findings")

class ScanLog(Base):
    __tablename__ = "scan_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, ForeignKey("scans.id"), nullable=False)
    
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    level = Column(String, nullable=False)  # INFO, WARNING, ERROR, SUCCESS
    stage = Column(String, nullable=True)
    message = Column(Text, nullable=False)
    data = Column(JSON, nullable=True)
    
    # Relationships
    scan = relationship("Scan", back_populates="logs")
