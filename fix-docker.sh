#!/bin/bash
# Quick fix for Docker build issues

echo "🔧 Fixing Docker configuration..."

# Fix backend Dockerfile
cat > backend/Dockerfile << 'EOF'
FROM ubuntu:24.04

# Prevent interactive prompts
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    git \
    wget \
    curl \
    unzip \
    chromium \
    build-essential \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install Go (required for many tools)
RUN wget https://go.dev/dl/go1.21.5.linux-amd64.tar.gz && \
    tar -C /usr/local -xzf go1.21.5.linux-amd64.tar.gz && \
    rm go1.21.5.linux-amd64.tar.gz

ENV PATH="/usr/local/go/bin:${PATH}"
ENV GOPATH="/root/go"
ENV PATH="${GOPATH}/bin:${PATH}"

# Install security tools
# Subdomain enumeration
RUN go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest

# HTTP probing
RUN go install -v github.com/projectdiscovery/httpx/cmd/httpx@latest

# URL collection
RUN go install github.com/lc/gau/v2/cmd/gau@latest
RUN go install github.com/tomnomnom/waybackurls@latest

# Crawlers
RUN go install github.com/projectdiscovery/katana/cmd/katana@latest
RUN go install github.com/hakluke/hakrawler@latest
RUN go install github.com/jaeles-project/gospider@latest

# XSS scanner
RUN wget https://github.com/hahwul/dalfox/releases/download/v2.9.2/dalfox_2.9.2_linux_amd64.tar.gz && \
    tar -xzf dalfox_2.9.2_linux_amd64.tar.gz && \
    mv dalfox /usr/local/bin/ && \
    rm dalfox_2.9.2_linux_amd64.tar.gz

# URL deduplication
RUN go install github.com/tomnomnom/anew@latest
RUN pip3 install uro --break-system-packages

# Pattern matching
RUN go install github.com/tomnomnom/gf@latest
RUN mkdir -p ~/.gf && \
    git clone https://github.com/1ndianl33t/Gf-Patterns /tmp/gf-patterns && \
    mv /tmp/gf-patterns/*.json ~/.gf/ && \
    rm -rf /tmp/gf-patterns

# Additional useful tools
RUN go install github.com/tomnomnom/qsreplace@latest
RUN go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest
RUN go install github.com/ffuf/ffuf/v2@latest

# Create symlinks to ensure tools are in PATH
RUN ln -sf ${GOPATH}/bin/subfinder /usr/local/bin/subfinder && \
    ln -sf ${GOPATH}/bin/httpx /usr/local/bin/httpx && \
    ln -sf ${GOPATH}/bin/gau /usr/local/bin/gau && \
    ln -sf ${GOPATH}/bin/waybackurls /usr/local/bin/waybackurls && \
    ln -sf ${GOPATH}/bin/katana /usr/local/bin/katana && \
    ln -sf ${GOPATH}/bin/hakrawler /usr/local/bin/hakrawler && \
    ln -sf ${GOPATH}/bin/gospider /usr/local/bin/gospider && \
    ln -sf ${GOPATH}/bin/anew /usr/local/bin/anew && \
    ln -sf ${GOPATH}/bin/gf /usr/local/bin/gf && \
    ln -sf ${GOPATH}/bin/qsreplace /usr/local/bin/qsreplace && \
    ln -sf ${GOPATH}/bin/nuclei /usr/local/bin/nuclei && \
    ln -sf ${GOPATH}/bin/ffuf /usr/local/bin/ffuf

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt --break-system-packages

# Copy application code
COPY . .

# Create data directories
RUN mkdir -p /app/data/projects /app/data/results /app/data/exports

# Expose port
EXPOSE 8000

# Run the application
CMD ["python3", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
EOF

# Fix docker-compose.yml (remove version)
sed -i '1d' docker-compose.yml 2>/dev/null || sed -i.bak '1d' docker-compose.yml

echo "✅ Fixed! Now run: docker-compose up --build"
EOF

chmod +x /mnt/user-data/outputs/webhulk/fix-docker.sh

cat > /mnt/user-data/outputs/webhulk/fix-docker.bat << 'EOF'
@echo off
echo Fixing Docker configuration...

REM Fix docker-compose.yml
powershell -Command "(Get-Content docker-compose.yml) | Select-Object -Skip 1 | Set-Content docker-compose.yml"

echo.
echo Fixed! Now run: docker-compose up --build
pause
EOF
