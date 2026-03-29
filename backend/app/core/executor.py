import asyncio
import subprocess
from typing import List, Optional, Dict, Any, Callable
from pathlib import Path
from datetime import datetime
from app.config import settings
from app.core.logger import logger
import json

class ToolExecutor:
    """Execute security tools with proper error handling and logging"""
    
    def __init__(self, project_dir: Path, scan_id: int, log_callback: Optional[Callable] = None):
        self.project_dir = project_dir
        self.scan_id = scan_id
        self.log_callback = log_callback
        self.output_dir = project_dir / f"scan_{scan_id}"
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    async def log(self, level: str, stage: str, message: str, data: Optional[Dict] = None):
        """Log message with callback if available"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            "stage": stage,
            "message": message,
            "data": data
        }
        
        # Log to file
        logger_method = getattr(logger, level.lower(), logger.info)
        logger_method(f"[{stage}] {message}")
        
        # Callback for database storage
        if self.log_callback:
            await self.log_callback(log_entry)
    
    async def run_command(
        self,
        command: List[str],
        stage: str,
        output_file: Optional[str] = None,
        timeout: int = 3600,
        input_data: Optional[str] = None
    ) -> tuple[int, str, str]:
        """
        Run a command asynchronously with timeout
        
        Returns: (returncode, stdout, stderr)
        """
        await self.log("INFO", stage, f"Running: {' '.join(command)}")
        
        try:
            process = await asyncio.create_subprocess_exec(
                *command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                stdin=asyncio.subprocess.PIPE if input_data else None
            )
            
            # Wait with timeout
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(input=input_data.encode() if input_data else None),
                    timeout=timeout
                )
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()
                await self.log("ERROR", stage, f"Command timed out after {timeout}s")
                return -1, "", "Timeout"
            
            stdout_str = stdout.decode('utf-8', errors='replace')
            stderr_str = stderr.decode('utf-8', errors='replace')
            
            # Save output to file if specified
            if output_file:
                output_path = self.output_dir / output_file
                output_path.write_text(stdout_str)
                await self.log("INFO", stage, f"Output saved to {output_file}")
            
            if process.returncode != 0:
                await self.log("WARNING", stage, f"Command failed with code {process.returncode}")
                if stderr_str:
                    await self.log("ERROR", stage, f"Error: {stderr_str[:500]}")
            else:
                await self.log("SUCCESS", stage, f"Command completed successfully")
            
            return process.returncode, stdout_str, stderr_str
            
        except Exception as e:
            await self.log("ERROR", stage, f"Exception: {str(e)}")
            return -1, "", str(e)
    
    async def run_with_input_file(
        self,
        command: List[str],
        stage: str,
        input_file: str,
        output_file: str,
        timeout: int = 3600
    ) -> tuple[int, str, str]:
        """Run command with input file piped to stdin"""
        input_path = self.output_dir / input_file
        
        if not input_path.exists():
            await self.log("ERROR", stage, f"Input file not found: {input_file}")
            return -1, "", "Input file not found"
        
        input_data = input_path.read_text()
        return await self.run_command(command, stage, output_file, timeout, input_data)
    
    def get_output_path(self, filename: str) -> Path:
        """Get full path to output file"""
        return self.output_dir / filename
    
    def read_output(self, filename: str) -> Optional[str]:
        """Read output file content"""
        path = self.get_output_path(filename)
        if path.exists():
            return path.read_text()
        return None
    
    def read_lines(self, filename: str) -> List[str]:
        """Read output file as lines (without empty lines)"""
        content = self.read_output(filename)
        if content:
            return [line.strip() for line in content.split('\n') if line.strip()]
        return []
    
    async def deduplicate_file(self, input_file: str, output_file: str, stage: str = "dedup"):
        """Deduplicate lines in a file using anew"""
        await self.log("INFO", stage, f"Deduplicating {input_file} -> {output_file}")
        
        # Read input
        lines = self.read_lines(input_file)
        unique_lines = sorted(set(lines))
        
        # Write output
        output_path = self.get_output_path(output_file)
        output_path.write_text('\n'.join(unique_lines) + '\n')
        
        await self.log("INFO", stage, f"Deduplicated: {len(lines)} -> {len(unique_lines)} unique")
        
        return unique_lines
    
    async def merge_files(self, input_files: List[str], output_file: str, stage: str = "merge"):
        """Merge multiple files and deduplicate"""
        await self.log("INFO", stage, f"Merging {len(input_files)} files into {output_file}")
        
        all_lines = []
        for input_file in input_files:
            lines = self.read_lines(input_file)
            all_lines.extend(lines)
        
        unique_lines = sorted(set(all_lines))
        
        output_path = self.get_output_path(output_file)
        output_path.write_text('\n'.join(unique_lines) + '\n')
        
        await self.log("INFO", stage, f"Merged: {len(all_lines)} -> {len(unique_lines)} unique")
        
        return unique_lines
    
    def count_lines(self, filename: str) -> int:
        """Count non-empty lines in file"""
        return len(self.read_lines(filename))
