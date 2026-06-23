#!/bin/bash

# ==========================================
# VoicePrism Services Startup & Tunneling Guide
# ==========================================

# Colors for pretty terminal output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color
BOLD='\033[1m'

# Configuration
FASTAPI_PORT=8000
STREAMLIT_PORT=8501
VENV_PATH="$HOME/voiceprism-env"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo -e "${BLUE}${BOLD}==================================================${NC}"
echo -e "${BLUE}${BOLD}     VoicePrism - Phase 8 Services Launcher       ${NC}"
echo -e "${BLUE}${BOLD}==================================================${NC}"

# Navigate to the workspace directory
cd "$SCRIPT_DIR"

# 1. Check Virtual Environment
if [ -d "$VENV_PATH" ]; then
    echo -e "[1/4] Activating virtual environment..."
    source "$VENV_PATH/bin/activate"
else
    echo -e "${RED}[ERROR] Virtual environment not found at $VENV_PATH.${NC}"
    echo -e "Please run the setup script first: ./setup.sh"
    exit 1
fi

# 2. Check for and free ports 8000 and 8501 if they are already in use
echo -e "[2/4] Checking ports $FASTAPI_PORT and $STREAMLIT_PORT..."
for PORT in $FASTAPI_PORT $STREAMLIT_PORT; do
    PID=$(lsof -t -i:$PORT 2>/dev/null)
    if [ ! -z "$PID" ]; then
        echo -e "${YELLOW}Port $PORT is already in use by process $PID. Cleaning up...${NC}"
        kill -9 $PID 2>/dev/null
        sleep 1
    fi
done

# 3. Launch FastAPI backend
echo -e "[3/4] Starting FastAPI backend (VoicePrism Core)..."
PYTHONUNBUFFERED=1 python main.py > fastapi.log 2>&1 &
FASTAPI_PID=$!

# 4. Launch Streamlit frontend
echo -e "[4/4] Starting Streamlit frontend dashboard..."
PYTHONUNBUFFERED=1 streamlit run phase8_dashboard.py --server.port $STREAMLIT_PORT --server.address 0.0.0.0 > streamlit.log 2>&1 &
STREAMLIT_PID=$!

# Wait a brief moment to check if processes started successfully
sleep 3

# Verify background processes are still running
if ! kill -0 $FASTAPI_PID 2>/dev/null; then
    echo -e "${RED}[ERROR] FastAPI failed to start. Check fastapi.log for details.${NC}"
    tail -n 15 fastapi.log
    kill $STREAMLIT_PID 2>/dev/null
    exit 1
fi

if ! kill -0 $STREAMLIT_PID 2>/dev/null; then
    echo -e "${RED}[ERROR] Streamlit failed to start. Check streamlit.log for details.${NC}"
    tail -n 15 streamlit.log
    kill $FASTAPI_PID 2>/dev/null
    exit 1
fi

# Get SSH user and IP details
USER_NAME=$(whoami)
IP_ADDRESSES=$(hostname -I)

echo -e "\n${GREEN}${BOLD}✔ Both services started successfully!${NC}"
echo -e "  - FastAPI Core running on Port: ${BOLD}$FASTAPI_PORT${NC} (PID: $FASTAPI_PID)"
echo -e "  - Streamlit UI running on Port: ${BOLD}$STREAMLIT_PORT${NC} (PID: $STREAMLIT_PID)"
echo -e "  - Logs saved to: ${BLUE}fastapi.log${NC} and ${BLUE}streamlit.log${NC}\n"

echo -e "${YELLOW}${BOLD}==================================================${NC}"
echo -e "${YELLOW}${BOLD}    HOW TO ACCESS THE WEBPAGE ON YOUR LOCAL MACHINE${NC}"
echo -e "${YELLOW}${BOLD}==================================================${NC}"
echo -e "Since you are connected via SSH, you must set up port forwarding."
echo -e "Open a ${BOLD}NEW terminal window on your LOCAL machine${NC} and run one of these commands:\n"

# Loop through available IPs to print forwarding instructions
for IP in $IP_ADDRESSES; do
    # Skip IPv6 and loopback (simplified filter)
    if [[ $IP =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
        echo -e "👉 ${BOLD}Option (IP: $IP):${NC}"
        echo -e "   ${BLUE}ssh -L ${STREAMLIT_PORT}:localhost:${STREAMLIT_PORT} -L ${FASTAPI_PORT}:localhost:${FASTAPI_PORT} ${USER_NAME}@${IP}${NC}\n"
    fi
done

echo -e "After running the SSH forwarding command, open this URL in your local browser:"
echo -e "🔗 ${GREEN}${BOLD}http://localhost:${STREAMLIT_PORT}${NC}"
echo -e "==================================================\n"

# Clean up processes on Ctrl+C (SIGINT)
cleanup() {
    echo -e "\n\n${YELLOW}Shutting down VoicePrism services...${NC}"
    kill $FASTAPI_PID 2>/dev/null
    kill $STREAMLIT_PID 2>/dev/null
    echo -e "${GREEN}Cleanup complete. Goodbye!${NC}"
    exit 0
}

trap cleanup SIGINT SIGTERM

echo -e "Press ${BOLD}Ctrl+C${NC} to stop the servers and exit."

# Keep script running to monitor background tasks and handle Ctrl+C
while true; do
    if ! kill -0 $FASTAPI_PID 2>/dev/null; then
        echo -e "${RED}\n[ALERT] FastAPI server crashed! Check fastapi.log for details.${NC}"
        cleanup
    fi
    if ! kill -0 $STREAMLIT_PID 2>/dev/null; then
        echo -e "${RED}\n[ALERT] Streamlit server crashed! Check streamlit.log for details.${NC}"
        cleanup
    fi
    sleep 2
done
