#!/bin/bash
# Monad Migration MCP Server Startup Script
# Usage: ./run_server.sh

echo "Starting Monad Migration MCP Server..."

# Activate virtual environment if it exists
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
fi

# Load environment variables from .env file
if [ -f ".env" ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Run the MCP server
python -m src.server