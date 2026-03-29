from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from pathlib import Path
from app.core.executor import ToolExecutor
from app.schemas import ScanConfig

class BaseScanner(ABC):
    """Base class for all vulnerability scanners"""
    
    def __init__(
        self,
        executor: ToolExecutor,
        config: Optional[ScanConfig] = None
    ):
        self.executor = executor
        self.config = config or ScanConfig()
        self.name = self.__class__.__name__
    
    @abstractmethod
    async def run(self, scope: List[str]) -> Dict[str, Any]:
        """
        Run the complete scan pipeline
        
        Args:
            scope: List of target domains/URLs
            
        Returns:
            Dictionary with scan results and statistics
        """
        pass
    
    @abstractmethod
    async def parse_results(self) -> List[Dict[str, Any]]:
        """
        Parse tool outputs into structured findings
        
        Returns:
            List of finding dictionaries
        """
        pass
    
    async def log(self, level: str, stage: str, message: str, data: Optional[Dict] = None):
        """Log message via executor"""
        await self.executor.log(level, stage, message, data)
    
    def get_stage_name(self, stage: str) -> str:
        """Get formatted stage name"""
        return f"{self.name}:{stage}"
