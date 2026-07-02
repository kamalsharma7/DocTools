#!/bin/bash

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
API_PORT=8000
STREAMLIT_PORT=8501
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  PDF & Image Converter Pro${NC}"
echo -e "${BLUE}  Startup Script${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Python found: $(python3 --version)${NC}\n"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}⚙️  Creating virtual environment...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
echo -e "${YELLOW}⚙️  Activating virtual environment...${NC}"
source venv/bin/activate

# Install/upgrade dependencies
echo -e "${YELLOW}⚙️  Checking dependencies...${NC}"
pip install -q -r requirements.txt

echo -e "${GREEN}✅ Environment ready!\n${NC}"

# Check if poppler is installed
if ! command -v pdftoimage &> /dev/null && ! command -v pdftoppm &> /dev/null; then
    echo -e "${YELLOW}⚠️  Warning: poppler-utils not found${NC}"
    echo -e "${YELLOW}   Install with: brew install poppler${NC}\n"
fi

# Create necessary directories
mkdir -p uploads downloads

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  Starting Services${NC}"
echo -e "${BLUE}========================================${NC}\n"

echo -e "${GREEN}📡 FastAPI Backend${NC}"
echo -e "   URL: ${BLUE}http://localhost:${API_PORT}${NC}"
echo -e "   Docs: ${BLUE}http://localhost:${API_PORT}/docs${NC}\n"

echo -e "${GREEN}🎨 Streamlit Frontend${NC}"
echo -e "   URL: ${BLUE}http://localhost:${STREAMLIT_PORT}${NC}\n"

echo -e "${YELLOW}⏳ Starting FastAPI backend in background...${NC}"
python api/main.py > /tmp/api.log 2>&1 &
API_PID=$!
echo -e "${GREEN}✅ API started (PID: $API_PID)${NC}"

# Wait for API to start
echo -e "${YELLOW}⏳ Waiting for API to be ready...${NC}"
sleep 3

# Check if API is running
if kill -0 $API_PID 2>/dev/null; then
    echo -e "${GREEN}✅ API is running${NC}\n"
else
    echo -e "${RED}❌ API failed to start. Check /tmp/api.log${NC}"
    exit 1
fi

echo -e "${YELLOW}⏳ Starting Streamlit frontend...${NC}"
streamlit run app.py --logger.level=info

# Cleanup on exit
trap "kill $API_PID 2>/dev/null; echo -e '\n${YELLOW}Shutting down...${NC}'" EXIT
