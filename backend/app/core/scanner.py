import asyncio
from typing import Dict, List, Optional, Callable
from pathlib import Path
from datetime import datetime
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Scan, ScanStatus, Finding
from app.schemas import ScanConfig, FindingCreate
from app.core.executor import ToolExecutor
from app.core.logger import logger
from app.scanners.xss import XSSScanner

class ScanOrchestrator:
    """
    Main orchestrator for running vulnerability scans
    Handles scan lifecycle, progress tracking, and result storage
    """
    
    def __init__(self, db: Session, scan_id: int):
        self.db = db
        self.scan_id = scan_id
        self.scan = self.db.query(Scan).filter(Scan.id == scan_id).first()
        
        if not self.scan:
            raise ValueError(f"Scan {scan_id} not found")
        
        # Setup project directory
        self.project_dir = settings.PROJECTS_DIR / f"project_{self.scan.project_id}"
        self.project_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize executor
        self.executor = ToolExecutor(
            self.project_dir,
            self.scan_id,
            log_callback=self.store_log
        )
        
        # Parse config
        if self.scan.config:
            self.config = ScanConfig(**self.scan.config)
        else:
            # Default config based on profile
            self.config = self.get_default_config(self.scan.profile.value)
        
        # Track cancellation
        self.cancelled = False
    
    def get_default_config(self, profile: str) -> ScanConfig:
        """Get default configuration based on scan profile"""
        if profile == "quick":
            return ScanConfig(
                subdomain_enumeration=False,
                active_scan=True,
                max_depth=2,
                max_urls=1000,
                threads=10
            )
        elif profile == "deep":
            return ScanConfig(
                subdomain_enumeration=True,
                active_scan=True,
                max_depth=5,
                max_urls=None,
                threads=20
            )
        else:
            return ScanConfig()
    
    async def store_log(self, log_entry: Dict):
        """Store scan log to database"""
        from app.models import ScanLog
        
        log = ScanLog(
            scan_id=self.scan_id,
            timestamp=datetime.fromisoformat(log_entry["timestamp"]),
            level=log_entry["level"],
            stage=log_entry.get("stage"),
            message=log_entry["message"],
            data=log_entry.get("data")
        )
        self.db.add(log)
        self.db.commit()
    
    def update_scan_status(
        self,
        status: ScanStatus,
        stage: Optional[str] = None,
        progress: Optional[int] = None
    ):
        """Update scan status in database"""
        self.scan.status = status
        
        if stage:
            self.scan.current_stage = stage
        
        if progress is not None:
            self.scan.progress_percentage = progress
        
        self.db.commit()
    
    async def store_finding(self, finding_data: Dict):
        """Store a finding to database"""
        finding = Finding(
            project_id=self.scan.project_id,
            scan_id=self.scan_id,
            **finding_data
        )
        self.db.add(finding)
        self.db.commit()
        
        # Update scan statistics
        self.scan.total_findings += 1
        
        if not self.scan.findings_by_severity:
            self.scan.findings_by_severity = {}
        
        severity = finding_data["severity"]
        self.scan.findings_by_severity[severity] = \
            self.scan.findings_by_severity.get(severity, 0) + 1
        
        self.db.commit()
    
    async def run(self) -> Dict:
        """Execute the complete scan"""
        try:
            # Update status to running
            self.scan.started_at = datetime.utcnow()
            self.update_scan_status(ScanStatus.RUNNING, "initializing", 0)
            
            logger.info(f"Starting scan {self.scan_id} for project {self.scan.project_id}")
            
            # Get scope from project
            from app.models import Project
            project = self.db.query(Project).filter(Project.id == self.scan.project_id).first()
            
            if not project:
                raise ValueError(f"Project {self.scan.project_id} not found")
            
            scope = project.scope
            logger.info(f"Scope: {scope}")
            
            # Initialize scanners based on enabled modules
            scanners = []
            
            if "xss" in self.scan.modules:
                scanners.append(("xss", XSSScanner(self.executor, self.config)))
            
            # Run each scanner
            total_scanners = len(scanners)
            
            for idx, (module_name, scanner) in enumerate(scanners):
                if self.cancelled:
                    break
                
                stage = f"scanning_{module_name}"
                progress = int((idx / total_scanners) * 80)  # Reserve 20% for final steps
                
                self.update_scan_status(ScanStatus.RUNNING, stage, progress)
                
                logger.info(f"Running {module_name} scanner")
                
                # Run scanner
                stats = await scanner.run(scope)
                
                # Parse and store findings
                findings = await scanner.parse_results()
                
                for finding_data in findings:
                    await self.store_finding(finding_data)
                
                logger.info(f"{module_name} scan completed: {len(findings)} findings")
            
            # Finalize
            self.scan.completed_at = datetime.utcnow()
            self.scan.duration_seconds = int(
                (self.scan.completed_at - self.scan.started_at).total_seconds()
            )
            
            if self.cancelled:
                self.update_scan_status(ScanStatus.CANCELLED, "cancelled", 100)
            else:
                self.update_scan_status(ScanStatus.COMPLETED, "completed", 100)
            
            logger.info(f"Scan {self.scan_id} completed with {self.scan.total_findings} findings")
            
            return {
                "status": "success",
                "scan_id": self.scan_id,
                "findings": self.scan.total_findings,
                "duration": self.scan.duration_seconds
            }
            
        except Exception as e:
            logger.error(f"Scan {self.scan_id} failed: {str(e)}", exc_info=True)
            
            self.scan.completed_at = datetime.utcnow()
            if self.scan.started_at:
                self.scan.duration_seconds = int(
                    (self.scan.completed_at - self.scan.started_at).total_seconds()
                )
            
            self.update_scan_status(ScanStatus.FAILED, "failed", 100)
            
            return {
                "status": "failed",
                "scan_id": self.scan_id,
                "error": str(e)
            }
    
    def cancel(self):
        """Cancel the running scan"""
        self.cancelled = True
        logger.info(f"Scan {self.scan_id} cancellation requested")
    
    async def resume(self) -> Dict:
        """Resume a paused scan"""
        if not self.scan.can_resume:
            raise ValueError("Scan cannot be resumed")
        
        # TODO: Implement resume logic using saved state
        # For now, just run from scratch
        return await self.run()
