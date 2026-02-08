@echo off
REM Monad Migration MCP Server Startup Script
REM Usage: run_server.bat

echo Starting Monad Migration MCP Server...

REM Activate virtual environment if it exists
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)

REM Set environment variables from .env file
for /f "tokens=*" %%i in ('type .env ^| findstr /v "^#"') do (
    for /f "tokens=1,* delims==" %%a in ("%%i") do (
        set "%%a=%%b"
    )
)

REM Run the MCP server
python -m src.server

pause