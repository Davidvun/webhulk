# 🎓 WebHulk Usage Guide for Beginners

Welcome to WebHulk! This guide will help you find your first bug.

## 📋 Table of Contents

1. [First Steps](#first-steps)
2. [Creating Your First Project](#creating-your-first-project)
3. [Running a Scan](#running-a-scan)
4. [Understanding Results](#understanding-results)
5. [Verifying Findings](#verifying-findings)
6. [Creating Reports](#creating-reports)
7. [Best Practices](#best-practices)

---

## First Steps

### 1. Choose Your Target

Before using WebHulk, you need:
- Permission to test (bug bounty program or own website)
- Program scope (which domains/URLs are allowed)
- Program rules (what NOT to do)

**Popular Bug Bounty Platforms:**
- HackerOne: https://hackerone.com/
- Bugcrowd: https://bugcrowd.com/
- Intigriti: https://intigriti.com/
- YesWeHack: https://yeswehack.com/

### 2. Understand the Scope

Example scope from a bug bounty program:
```
✅ IN SCOPE:
- *.example.com
- https://app.example.com
- https://api.example.com

❌ OUT OF SCOPE:
- marketing.example.com
- blog.example.com
```

---

## Creating Your First Project

### Step 1: Access WebHulk
Open http://localhost:3000 in your browser

### Step 2: Create Project
1. Click **"New Project"** button
2. Fill in details:
   - **Name**: Give it a clear name (e.g., "Acme Corp - Main App")
   - **Description**: Optional notes
   - **Scope**: Add target domains, one per line

Example scope input:
```
example.com
*.example.com
app.example.com
```

### Step 3: Save Project
Click **"Create Project"** - you'll see your project card appear!

---

## Running a Scan

### Quick Scan (Recommended for Beginners)

1. Click **"New Scan"** on your project
2. Configure settings:
   - **Scan Name**: "Initial Recon" or "Quick Test"
   - **Profile**: Select "Quick"
   - **Modules**: Keep "XSS" checked
   - **Settings**:
     - Subdomain enumeration: OFF (faster)
     - Max Depth: 3
     - Threads: 10

3. Click **"Launch Scan"**

**What happens now:**
```
Stage 1: Live Detection     [2-5 min]
  → Checking which domains are online

Stage 2: URL Collection     [3-8 min]
  → Finding URLs from archives
  → Crawling websites

Stage 3: Processing          [1-2 min]
  → Removing duplicates
  → Finding parameters

Stage 4: XSS Testing         [5-15 min]
  → Testing each URL for XSS
  → Verifying vulnerabilities
```

### Deep Scan (For Comprehensive Testing)

Use this when:
- You have time (1-2 hours)
- You want thorough results
- Target has many subdomains

Settings:
- **Profile**: "Deep"
- **Subdomain enumeration**: ON
- **Max Depth**: 5
- **Threads**: 20

---

## Understanding Results

### Finding Severity Levels

| Severity | What It Means | Bug Bounty Impact |
|----------|---------------|-------------------|
| 🟣 **Critical** | Severe impact, easy to exploit | $500-$5000+ |
| 🔴 **High** | Significant impact | $250-$2000 |
| 🟠 **Medium** | Moderate impact | $100-$750 |
| 🟡 **Low** | Minor impact | $50-$250 |
| 🔵 **Info** | No direct impact | Usually not paid |

### Reading a Finding

Example finding:
```
Severity: HIGH
Type: XSS_REFLECTED
URL: https://app.example.com/search?q=test
Parameter: q
Payload: <script>alert(document.domain)</script>
Confidence: 90%
```

**What this means:**
- There's a **reflected XSS** vulnerability
- It's in the **search** feature
- The **q parameter** is vulnerable
- The payload **<script>alert(document.domain)</script>** triggers it
- 90% confidence = very likely a real bug

---

## Verifying Findings

### Why Verify?

WebHulk finds potential vulnerabilities, but you should verify them manually:
1. Confirm it's a real bug (not false positive)
2. Understand the impact
3. Create a proof of concept (PoC)
4. Write a good report

### How to Verify XSS

#### Step 1: Copy the URL and Payload
From the finding:
```
URL: https://app.example.com/search?q=test
Payload: <script>alert(1)</script>
```

#### Step 2: Test in Browser
1. Open the URL
2. Replace parameter value with payload:
   ```
   https://app.example.com/search?q=<script>alert(1)</script>
   ```
3. Press Enter

#### Step 3: Check Result
✅ **Alert popup appears** = Confirmed XSS!
❌ **No alert** = Check page source, might be filtered

#### Step 4: Test Impact
Try more impactful payloads:
```javascript
// Steal cookies
<script>alert(document.cookie)</script>

// Show current user
<script>alert(document.domain)</script>

// DOM XSS test
<img src=x onerror=alert(1)>
```

#### Step 5: Mark in WebHulk
1. Go to Findings page
2. Find your verified vulnerability
3. Click **"Details"**
4. Click **"Mark Verified"**
5. Add notes about your testing

---

## Creating Reports

### Export Options

WebHulk offers multiple export formats:

#### 1. Markdown Report (For Submissions)
Best for bug bounty reports:
- Professional format
- Includes PoC
- Severity assessment
- Remediation steps

**How to use:**
1. Click **"Export"** button
2. Select **"Markdown Report"**
3. Choose severity filter
4. Download
5. Submit to bug bounty platform

#### 2. JSON Export (For Your Records)
Technical format with all data:
- Backup your findings
- Share with team
- Import into other tools

#### 3. HTTP Requests (For Manual Testing)
Import into Burp Suite or Caido:
- Manual verification
- Further testing
- Custom exploits

#### 4. CSV (For Spreadsheets)
Track findings over time:
- Excel/Google Sheets
- Statistics
- Client reporting

---

## Best Practices

### 🎯 Finding Your First Bug

**Start Small:**
1. Choose small programs with less competition
2. Look for forgotten subdomains
3. Test obscure parameters
4. Check mobile apps' web views

**Focus on Quality:**
- One good report > Ten bad reports
- Always verify manually
- Write clear steps to reproduce
- Include screenshots/video

### ⚡ Efficient Scanning

**Quick Wins:**
```
Morning: Run deep scan on 3-5 targets
Midday: Review findings, verify top results
Afternoon: Write reports, submit bugs
Evening: Run new quick scans for tomorrow
```

**Avoid These Mistakes:**
- ❌ Scanning out-of-scope domains
- ❌ Too many concurrent scans (system overload)
- ❌ Submitting unverified findings
- ❌ Ignoring "Info" findings (sometimes useful context)

### 🔐 Responsible Testing

**Always:**
- ✅ Test only in-scope targets
- ✅ Respect rate limits
- ✅ Report findings responsibly
- ✅ Don't exploit vulnerabilities
- ✅ Follow program rules

**Never:**
- ❌ Test production systems aggressively
- ❌ Access other users' data
- ❌ Modify/delete data
- ❌ DOS/DDOS targets
- ❌ Share vulnerabilities publicly before disclosure

---

## Example Workflow

### Day 1: Setup and Recon
```bash
09:00 - Create project for "Acme Corp"
09:15 - Run Deep scan (subdomain enum ON)
09:30 - Let it run, work on other targets
11:00 - Check progress: 2000 URLs found
15:00 - Scan complete: 15 findings
```

### Day 2: Verification
```bash
09:00 - Review findings, sort by severity
09:30 - Test HIGH severity findings (5 found)
10:00 - 3 confirmed, 2 false positives
11:00 - Mark verified in WebHulk
12:00 - Test MEDIUM severity (7 found)
14:00 - 2 more confirmed
```

### Day 3: Reporting
```bash
09:00 - Export findings to Markdown
09:30 - Write detailed report for critical bug
10:30 - Create PoC video
11:00 - Submit to bug bounty platform
12:00 - Write reports for remaining bugs
15:00 - All submitted!
```

### Result
```
Submitted: 5 valid XSS vulnerabilities
Expected payout: $500-$1500
Time invested: ~12 hours
```

---

## Troubleshooting

### Scan Stuck?
- Check logs in real-time monitor
- Some tools might timeout
- Click "Pause" then "Resume"

### No Findings?
- Target might be well-secured (good!)
- Try different scan profile
- Adjust parameters (more depth, more threads)
- Some targets need manual testing

### False Positives?
- Always verify manually
- Mark as false positive in WebHulk
- Helps improve future scans

### Need Help?
- Check logs for errors
- Review scan configuration
- Ask in Discord community
- Report issues on GitHub

---

## Next Steps

1. **Learn More About XSS:**
   - PortSwigger Web Security Academy
   - OWASP XSS Guide
   - PentesterLab exercises

2. **Try Other Vulnerability Types:**
   - Wait for SQLi module (coming soon)
   - Learn manual testing techniques
   - Combine WebHulk with manual work

3. **Join Community:**
   - Follow bug bounty hunters on Twitter
   - Join HackerOne Discord
   - Read writeups on Medium/HackerOne

4. **Track Progress:**
   - Keep notes of what works
   - Build your own methodology
   - Share knowledge with community

---

## Success Tips

**From $0 to First Bounty:**
1. Start with low-hanging fruit (XSS is perfect)
2. Test 10-15 programs before giving up
3. Focus on learning, not money
4. Build a routine (scan, verify, report)
5. Be patient - first bug might take weeks
6. Celebrate small wins

**Remember:**
- Every expert was once a beginner
- Your first bug is the hardest
- WebHulk automates boring parts
- You focus on verification and impact
- Happy hunting! 🎯

---

## Quick Reference

### Scan Profiles
- **Quick**: 5-15 min, ~500-2k URLs
- **Deep**: 30-120 min, ~5k-20k URLs

### Severity Guide
- Critical/High: Always verify
- Medium: Verify promising ones
- Low/Info: Review for context

### Export Formats
- Markdown → Bug bounty reports
- JSON → Backups
- HTTP → Burp Suite
- CSV → Spreadsheets

### Best Targets for Beginners
- Small business SaaS apps
- Lesser-known bug bounty programs
- Educational platforms
- Open source projects

Good luck with your first bug! 🚀
