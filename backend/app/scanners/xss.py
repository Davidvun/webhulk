import asyncio
from typing import List, Dict, Any, Optional
from pathlib import Path
from app.scanners.base import BaseScanner
from app.config import settings
from app.schemas import VulnerabilityTypeEnum, SeverityEnum
import json
import re

class XSSScanner(BaseScanner):
    """Complete XSS vulnerability scanner with full pipeline"""
    
    async def run(self, scope: List[str]) -> Dict[str, Any]:
        """
        Execute complete XSS scan pipeline:
        1. Subdomain enumeration
        2. Live host detection
        3. URL collection (wayback + gau)
        4. Crawling (katana, hakrawler, gospider)
        5. Deduplication & filtering
        6. Parameter extraction
        7. XSS fuzzing with dalfox
        """
        stats = {
            "subdomains": 0,
            "live_hosts": 0,
            "total_urls": 0,
            "crawled_urls": 0,
            "parameters_found": 0,
            "vulnerabilities": 0
        }
        
        # Stage 1: Subdomain Enumeration
        if self.config.subdomain_enumeration:
            subdomains = await self.enumerate_subdomains(scope)
            stats["subdomains"] = len(subdomains)
            targets = subdomains
        else:
            targets = scope
        
        # Stage 2: Live Host Detection
        if self.config.active_scan:
            live_hosts = await self.detect_live_hosts(targets)
            stats["live_hosts"] = len(live_hosts)
            if not live_hosts:
                await self.log("WARNING", "live_hosts", "No live hosts found!")
                return stats
            targets = live_hosts
        
        # Stage 3: URL Collection from Archives
        archive_urls = await self.collect_archive_urls(targets)
        stats["total_urls"] = len(archive_urls)
        
        # Stage 4: Active Crawling
        crawled_urls = await self.crawl_targets(targets)
        stats["crawled_urls"] = len(crawled_urls)
        
        # Stage 5: Merge and Deduplicate URLs
        all_urls = await self.merge_and_dedupe(
            ["archive_urls.txt", "crawled_urls.txt"],
            "all_urls.txt"
        )
        stats["total_urls"] = len(all_urls)
        
        # Stage 6: Filter URLs with Parameters
        param_urls = await self.filter_parameters(all_urls)
        stats["parameters_found"] = len(param_urls)
        
        if not param_urls:
            await self.log("WARNING", "params", "No URLs with parameters found!")
            return stats
        
        # Stage 7: XSS Fuzzing
        findings = await self.fuzz_xss(param_urls)
        stats["vulnerabilities"] = len(findings)
        
        return stats
    
    async def enumerate_subdomains(self, domains: List[str]) -> List[str]:
        """Run subfinder for subdomain enumeration"""
        stage = "subdomain_enum"
        await self.log("INFO", stage, f"Enumerating subdomains for {len(domains)} domains")
        
        # Save domains to file
        domains_file = self.executor.get_output_path("domains.txt")
        domains_file.write_text('\n'.join(domains) + '\n')
        
        # Run subfinder
        command = [
            settings.SUBFINDER_PATH,
            "-list", str(domains_file),
            "-all",
            "-recursive",
            "-silent"
        ]
        
        returncode, stdout, stderr = await self.executor.run_command(
            command,
            stage,
            output_file="subdomains.txt",
            timeout=1800
        )
        
        subdomains = self.executor.read_lines("subdomains.txt")
        await self.log("INFO", stage, f"Found {len(subdomains)} subdomains")
        
        return subdomains
    
    async def detect_live_hosts(self, hosts: List[str]) -> List[str]:
        """Use httpx to detect live hosts"""
        stage = "live_detection"
        await self.log("INFO", stage, f"Checking {len(hosts)} hosts")
        
        # Save hosts to file
        hosts_file = self.executor.get_output_path("hosts.txt")
        hosts_file.write_text('\n'.join(hosts) + '\n')
        
        # Run httpx
        command = [
            settings.HTTPX_PATH,
            "-list", str(hosts_file),
            "-silent",
            "-no-color",
            "-threads", str(self.config.threads),
            "-timeout", "10",
            "-retries", "2"
        ]
        
        returncode, stdout, stderr = await self.executor.run_command(
            command,
            stage,
            output_file="live_hosts.txt",
            timeout=1800
        )
        
        live_hosts = self.executor.read_lines("live_hosts.txt")
        await self.log("INFO", stage, f"Found {len(live_hosts)} live hosts")
        
        return live_hosts
    
    async def collect_archive_urls(self, targets: List[str]) -> List[str]:
        """Collect URLs from wayback machine and other archives"""
        stage = "archive_urls"
        await self.log("INFO", stage, "Collecting URLs from archives")
        
        # Create tasks for parallel execution
        tasks = []
        
        # GAU (GetAllURLs)
        tasks.append(self.run_gau(targets))
        
        # Waybackurls
        tasks.append(self.run_waybackurls(targets))
        
        # Run in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Merge results
        all_urls = await self.executor.merge_files(
            ["gau_urls.txt", "wayback_urls.txt"],
            "archive_urls.txt",
            stage
        )
        
        return all_urls
    
    async def run_gau(self, targets: List[str]) -> int:
        """Run gau for each target"""
        stage = "gau"
        all_urls = []
        
        for target in targets:
            command = [
                settings.GAU_PATH,
                "--subs",
                "--threads", str(self.config.threads),
                target
            ]
            
            returncode, stdout, stderr = await self.executor.run_command(
                command,
                stage,
                timeout=600
            )
            
            if stdout:
                all_urls.extend([line for line in stdout.split('\n') if line.strip()])
        
        # Save all URLs
        output_file = self.executor.get_output_path("gau_urls.txt")
        output_file.write_text('\n'.join(all_urls) + '\n')
        
        await self.log("INFO", stage, f"Found {len(all_urls)} URLs via GAU")
        return len(all_urls)
    
    async def run_waybackurls(self, targets: List[str]) -> int:
        """Run waybackurls"""
        stage = "waybackurls"
        all_urls = []
        
        for target in targets:
            command = [settings.WAYBACKURLS_PATH, target]
            
            returncode, stdout, stderr = await self.executor.run_command(
                command,
                stage,
                timeout=600
            )
            
            if stdout:
                all_urls.extend([line for line in stdout.split('\n') if line.strip()])
        
        output_file = self.executor.get_output_path("wayback_urls.txt")
        output_file.write_text('\n'.join(all_urls) + '\n')
        
        await self.log("INFO", stage, f"Found {len(all_urls)} URLs via Wayback")
        return len(all_urls)
    
    async def crawl_targets(self, targets: List[str]) -> List[str]:
        """Active crawling with multiple tools"""
        stage = "crawling"
        await self.log("INFO", stage, f"Crawling {len(targets)} targets")
        
        tasks = []
        
        # Katana
        tasks.append(self.run_katana(targets))
        
        # Hakrawler
        tasks.append(self.run_hakrawler(targets))
        
        # GoSpider
        tasks.append(self.run_gospider(targets))
        
        # Run in parallel
        await asyncio.gather(*tasks, return_exceptions=True)
        
        # Merge results
        crawled = await self.executor.merge_files(
            ["katana_urls.txt", "hakrawler_urls.txt", "gospider_urls.txt"],
            "crawled_urls.txt",
            stage
        )
        
        return crawled
    
    async def run_katana(self, targets: List[str]) -> int:
        """Run katana crawler"""
        stage = "katana"
        
        targets_file = self.executor.get_output_path("targets.txt")
        targets_file.write_text('\n'.join(targets) + '\n')
        
        command = [
            settings.KATANA_PATH,
            "-list", str(targets_file),
            "-depth", str(self.config.max_depth),
            "-concurrency", str(self.config.threads),
            "-silent",
            "-js-crawl"
        ]
        
        returncode, stdout, stderr = await self.executor.run_command(
            command,
            stage,
            output_file="katana_urls.txt",
            timeout=1800
        )
        
        count = self.executor.count_lines("katana_urls.txt")
        await self.log("INFO", stage, f"Found {count} URLs")
        return count
    
    async def run_hakrawler(self, targets: List[str]) -> int:
        """Run hakrawler"""
        stage = "hakrawler"
        all_urls = []
        
        for target in targets:
            command = [
                settings.HAKRAWLER_PATH,
                "-url", target,
                "-depth", str(self.config.max_depth),
                "-plain"
            ]
            
            returncode, stdout, stderr = await self.executor.run_command(
                command,
                stage,
                timeout=600
            )
            
            if stdout:
                all_urls.extend([line for line in stdout.split('\n') if line.strip()])
        
        output_file = self.executor.get_output_path("hakrawler_urls.txt")
        output_file.write_text('\n'.join(all_urls) + '\n')
        
        await self.log("INFO", stage, f"Found {len(all_urls)} URLs")
        return len(all_urls)
    
    async def run_gospider(self, targets: List[str]) -> int:
        """Run gospider"""
        stage = "gospider"
        
        targets_file = self.executor.get_output_path("targets_gospider.txt")
        targets_file.write_text('\n'.join(targets) + '\n')
        
        command = [
            settings.GOSPIDER_PATH,
            "-S", str(targets_file),
            "-d", str(self.config.max_depth),
            "-c", str(self.config.threads),
            "--other-source",
            "--include-subs",
            "-q"
        ]
        
        returncode, stdout, stderr = await self.executor.run_command(
            command,
            stage,
            timeout=1800
        )
        
        # GoSpider outputs in format: [source] - url
        # Extract URLs
        urls = []
        if stdout:
            for line in stdout.split('\n'):
                if line.strip() and ' - ' in line:
                    url = line.split(' - ', 1)[1].strip()
                    urls.append(url)
        
        output_file = self.executor.get_output_path("gospider_urls.txt")
        output_file.write_text('\n'.join(urls) + '\n')
        
        await self.log("INFO", stage, f"Found {len(urls)} URLs")
        return len(urls)
    
    async def merge_and_dedupe(self, input_files: List[str], output_file: str) -> List[str]:
        """Merge files and run uro for deduplication"""
        stage = "dedup"
        
        # First merge
        merged = await self.executor.merge_files(input_files, "merged_raw.txt", stage)
        
        # Run uro for smart deduplication
        command = [
            settings.URO_PATH
        ]
        
        await self.executor.run_with_input_file(
            command,
            stage,
            "merged_raw.txt",
            output_file,
            timeout=600
        )
        
        deduplicated = self.executor.read_lines(output_file)
        await self.log("INFO", stage, f"Deduplicated: {len(merged)} -> {len(deduplicated)}")
        
        return deduplicated
    
    async def filter_parameters(self, urls: List[str]) -> List[str]:
        """Filter URLs with parameters using gf"""
        stage = "param_filter"
        await self.log("INFO", stage, "Filtering URLs with XSS-relevant parameters")
        
        # Save URLs to file
        urls_file = self.executor.get_output_path("all_urls_for_gf.txt")
        urls_file.write_text('\n'.join(urls) + '\n')
        
        # Run gf with xss patterns
        command = [
            settings.GF_PATH,
            "xss"
        ]
        
        await self.executor.run_with_input_file(
            command,
            stage,
            "all_urls_for_gf.txt",
            "param_urls.txt",
            timeout=600
        )
        
        param_urls = self.executor.read_lines("param_urls.txt")
        await self.log("INFO", stage, f"Found {len(param_urls)} URLs with parameters")
        
        return param_urls
    
    async def fuzz_xss(self, urls: List[str]) -> List[Dict[str, Any]]:
        """Fuzz for XSS vulnerabilities using dalfox"""
        stage = "xss_fuzzing"
        await self.log("INFO", stage, f"Testing {len(urls)} URLs for XSS")
        
        # Save URLs to file
        urls_file = self.executor.get_output_path("param_urls_for_dalfox.txt")
        urls_file.write_text('\n'.join(urls) + '\n')
        
        # Prepare dalfox command
        command = [
            settings.DALFOX_PATH,
            "file", str(urls_file),
            "--output", str(self.executor.get_output_path("dalfox_results.json")),
            "--format", "json",
            "--silence",
            "--worker", str(self.config.threads),
            "--timeout", "10"
        ]
        
        # Add custom payloads if provided
        if self.config.custom_payloads:
            payloads_file = self.executor.get_output_path("custom_payloads.txt")
            payloads_file.write_text('\n'.join(self.config.custom_payloads) + '\n')
            command.extend(["--custom-payload", str(payloads_file)])
        
        returncode, stdout, stderr = await self.executor.run_command(
            command,
            stage,
            timeout=3600
        )
        
        # Parse results
        findings = await self.parse_results()
        await self.log("INFO", stage, f"Found {len(findings)} XSS vulnerabilities")
        
        return findings
    
    async def parse_results(self) -> List[Dict[str, Any]]:
        """Parse dalfox JSON output into structured findings"""
        results_file = self.executor.get_output_path("dalfox_results.json")
        
        if not results_file.exists():
            return []
        
        findings = []
        
        try:
            content = results_file.read_text()
            # Dalfox outputs one JSON object per line
            for line in content.split('\n'):
                if not line.strip():
                    continue
                
                try:
                    result = json.loads(line)
                    
                    # Determine XSS type
                    vuln_type = VulnerabilityTypeEnum.XSS_REFLECTED
                    if 'type' in result:
                        if 'stored' in result['type'].lower():
                            vuln_type = VulnerabilityTypeEnum.XSS_STORED
                        elif 'dom' in result['type'].lower():
                            vuln_type = VulnerabilityTypeEnum.XSS_DOM
                    
                    # Determine severity based on context
                    severity = SeverityEnum.MEDIUM
                    if result.get('verified', False):
                        severity = SeverityEnum.HIGH
                    
                    finding = {
                        "vulnerability_type": vuln_type.value,
                        "severity": severity.value,
                        "url": result.get("data", result.get("url", "")),
                        "parameter": result.get("param", ""),
                        "payload": result.get("payload", ""),
                        "evidence": result.get("evidence", result.get("message", "")),
                        "confidence": 90 if result.get("verified") else 70,
                        "metadata": {
                            "poc": result.get("poc", ""),
                            "cwe": result.get("cwe", "CWE-79"),
                            "type": result.get("type", "reflected"),
                            "method": result.get("method", "GET")
                        }
                    }
                    
                    findings.append(finding)
                    
                except json.JSONDecodeError:
                    continue
        
        except Exception as e:
            await self.log("ERROR", "parse_results", f"Error parsing results: {str(e)}")
        
        return findings
