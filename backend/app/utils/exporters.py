import json
from typing import List, Dict
from datetime import datetime
from app.models import Finding, Scan, Project
from app.schemas import SeverityEnum

class ExportHandler:
    """Handle exports to various formats"""
    
    @staticmethod
    def to_json(findings: List[Finding]) -> str:
        """Export findings to JSON"""
        data = []
        
        for finding in findings:
            data.append({
                "id": finding.id,
                "vulnerability_type": finding.vulnerability_type.value,
                "severity": finding.severity.value,
                "url": finding.url,
                "parameter": finding.parameter,
                "payload": finding.payload,
                "evidence": finding.evidence,
                "confidence": finding.confidence,
                "verified": finding.verified,
                "false_positive": finding.false_positive,
                "notes": finding.notes,
                "discovered_at": finding.discovered_at.isoformat(),
                "metadata": finding.metadata
            })
        
        return json.dumps(data, indent=2)
    
    @staticmethod
    def to_markdown(findings: List[Finding], project: Project, scan: Scan) -> str:
        """Export findings as Markdown bug bounty report"""
        
        # Group by severity
        by_severity = {
            SeverityEnum.CRITICAL: [],
            SeverityEnum.HIGH: [],
            SeverityEnum.MEDIUM: [],
            SeverityEnum.LOW: [],
            SeverityEnum.INFO: []
        }
        
        for finding in findings:
            if not finding.false_positive:
                by_severity[finding.severity].append(finding)
        
        # Build report
        md = f"""# Security Assessment Report
## {project.name}

**Generated:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}  
**Scan:** {scan.name}  
**Duration:** {scan.duration_seconds}s  
**Total Findings:** {len([f for f in findings if not f.false_positive])}

---

## Executive Summary

"""
        
        # Summary by severity
        for severity in [SeverityEnum.CRITICAL, SeverityEnum.HIGH, SeverityEnum.MEDIUM, SeverityEnum.LOW]:
            count = len(by_severity[severity])
            if count > 0:
                md += f"- **{severity.value.upper()}**: {count} finding(s)\n"
        
        md += "\n---\n\n"
        
        # Detailed findings
        for severity in [SeverityEnum.CRITICAL, SeverityEnum.HIGH, SeverityEnum.MEDIUM, SeverityEnum.LOW, SeverityEnum.INFO]:
            findings_list = by_severity[severity]
            
            if not findings_list:
                continue
            
            md += f"## {severity.value.upper()} Severity Findings\n\n"
            
            for idx, finding in enumerate(findings_list, 1):
                md += f"### {idx}. {finding.vulnerability_type.value.replace('_', ' ').title()}\n\n"
                
                md += f"**Severity:** {finding.severity.value.upper()}  \n"
                md += f"**URL:** `{finding.url}`  \n"
                
                if finding.parameter:
                    md += f"**Parameter:** `{finding.parameter}`  \n"
                
                md += f"**Confidence:** {finding.confidence}%  \n"
                md += f"**Verified:** {'Yes' if finding.verified else 'No'}  \n\n"
                
                md += "**Description:**\n\n"
                md += f"A {finding.vulnerability_type.value.replace('_', ' ')} vulnerability was discovered. "
                md += "An attacker can exploit this to execute arbitrary JavaScript code in the victim's browser.\n\n"
                
                md += "**Proof of Concept:**\n\n"
                md += "```\n"
                md += f"Payload: {finding.payload}\n"
                md += "```\n\n"
                
                if finding.evidence:
                    md += "**Evidence:**\n\n"
                    md += "```\n"
                    md += finding.evidence[:500]
                    if len(finding.evidence) > 500:
                        md += "\n... (truncated)"
                    md += "\n```\n\n"
                
                md += "**Impact:**\n\n"
                if finding.severity in [SeverityEnum.CRITICAL, SeverityEnum.HIGH]:
                    md += "- Session hijacking\n"
                    md += "- Credential theft\n"
                    md += "- Unauthorized actions on behalf of users\n"
                    md += "- Phishing attacks\n"
                else:
                    md += "- Limited information disclosure\n"
                    md += "- Minor user interaction compromise\n"
                
                md += "\n**Remediation:**\n\n"
                md += "1. Implement proper input validation and output encoding\n"
                md += "2. Use Content Security Policy (CSP) headers\n"
                md += "3. Sanitize all user input before rendering\n"
                md += "4. Use framework built-in XSS protection mechanisms\n\n"
                
                if finding.notes:
                    md += f"**Notes:**\n\n{finding.notes}\n\n"
                
                md += "---\n\n"
        
        return md
    
    @staticmethod
    def to_http_requests(findings: List[Finding]) -> str:
        """Export findings as raw HTTP requests for tools like Burp Suite"""
        
        requests = []
        
        for finding in findings:
            if finding.false_positive:
                continue
            
            # Build HTTP request
            from urllib.parse import urlparse, parse_qs, urlencode
            
            parsed = urlparse(finding.url)
            
            request = f"# {finding.vulnerability_type.value} - {finding.severity.value}\n"
            request += f"# Payload: {finding.payload}\n\n"
            
            # Build request with payload
            if finding.parameter and '?' in finding.url:
                # GET parameter
                params = parse_qs(parsed.query)
                params[finding.parameter] = [finding.payload]
                new_query = urlencode(params, doseq=True)
                
                request += f"GET {parsed.path}?{new_query} HTTP/1.1\n"
            else:
                request += f"GET {parsed.path}?{parsed.query} HTTP/1.1\n"
            
            request += f"Host: {parsed.netloc}\n"
            request += "User-Agent: Mozilla/5.0 (WebHulk Scanner)\n"
            request += "Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8\n"
            request += "Accept-Language: en-US,en;q=0.5\n"
            request += "Connection: close\n\n"
            
            requests.append(request)
        
        return "\n\n".join(requests)
    
    @staticmethod
    def to_csv(findings: List[Finding]) -> str:
        """Export findings to CSV"""
        import csv
        from io import StringIO
        
        output = StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow([
            "ID", "Type", "Severity", "URL", "Parameter", 
            "Payload", "Confidence", "Verified", "Discovered"
        ])
        
        # Data
        for finding in findings:
            if not finding.false_positive:
                writer.writerow([
                    finding.id,
                    finding.vulnerability_type.value,
                    finding.severity.value,
                    finding.url,
                    finding.parameter or "",
                    finding.payload,
                    finding.confidence,
                    finding.verified,
                    finding.discovered_at.isoformat()
                ])
        
        return output.getvalue()
