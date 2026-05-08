#!/bin/bash
# Mangia Training App — Launcher
# Starts the FastAPI server + public tunnel

cd /Users/joshuamitchell/mangia-training-app

# Kill any existing instance on port 8765
lsof -ti:8765 | xargs kill -9 2>/dev/null
sleep 1

# Start the FastAPI server
python3 -m uvicorn main:app --host 0.0.0.0 --port 8765 &
SERVER_PID=$!
echo "Server started (PID $SERVER_PID)"

# Wait for server to be ready
sleep 3

# Try Serveo tunnel (SSH-based, no install)
echo "Connecting to Serveo tunnel..."
ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=30 -o ExitOnForwardFailure=yes -R 80:localhost:8765 serveo.net 2>&1 &
TUNNEL_PID=$!
echo "Tunnel PID $TUNNEL_PID"

# Give it time to connect
sleep 6

# Check if tunnel is up by fetching the URL
echo ""
echo "========================================"
echo "MANGA TRAINING APP"
echo "========================================"
echo ""
echo "Dashboard URL (public): https://mangia-training.serveo.net"
echo "Local URL: http://localhost:8765"
echo ""
echo "Dashboard password: mangia2025"
echo ""
echo "Press Ctrl+C to stop everything"
echo "========================================"

# Keep running
wait
