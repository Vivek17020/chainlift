"""
Web Dashboard for Monad Migration MCP
Frontend with GitHub integration and Gemini API
"""

from fastapi import FastAPI, Request, Form, File, UploadFile, BackgroundTasks
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn
import os
import json
import asyncio
from pathlib import Path
from typing import List, Dict, Any
import tempfile
import shutil
import zipfile

# GitHub integration
from github import Github
import requests

# Local imports
import sys
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.utils.gemini_client import GeminiClient
from src.analyzer.repository_parser import RepositoryParser
from src.analyzer.pattern_detector import PatternDetector
from src.transformer.transformation_engine import TransformationEngine
from src.validator.validation_framework import ValidationFramework

app = FastAPI(title="Monad Migration Dashboard")

# Create templates directory
templates_dir = Path("templates")
templates_dir.mkdir(exist_ok=True)

# Create static directory
static_dir = Path("static")
static_dir.mkdir(exist_ok=True)

templates = Jinja2Templates(directory=str(templates_dir))

class MigrationDashboard:
    def __init__(self):
        self.gemini_client = None
        self.repo_parser = RepositoryParser()
        self.pattern_detector = PatternDetector()
        self.transformer = None
        self.validator = ValidationFramework()
        self.github_client = None
        self.current_repo_path = None
        
    async def initialize_gemini(self):
        """Initialize Gemini client"""
        try:
            self.gemini_client = GeminiClient()
            self.transformer = TransformationEngine(self.gemini_client)
            return True
        except Exception as e:
            print(f"Failed to initialize Gemini: {e}")
            return False
    
    def initialize_github(self, token: str):
        """Initialize GitHub client"""
        try:
            self.github_client = Github(token)
            return True
        except Exception as e:
            print(f"Failed to initialize GitHub: {e}")
            return False
    
    async def fetch_github_repo(self, repo_url: str, token: str) -> str:
        """Fetch repository from GitHub"""
        try:
            # Parse repo URL
            if "github.com" not in repo_url:
                raise ValueError("Invalid GitHub URL")
            
            # Extract owner/repo from URL
            parts = repo_url.split("github.com/")[-1].split("/")
            if len(parts) < 2:
                raise ValueError("Invalid repository URL format")
            
            owner, repo_name = parts[0], parts[1].split(".")[0]  # Remove .git if present
            
            # Initialize GitHub client
            if not self.github_client:
                self.initialize_github(token)
            
            # Get repository
            repo = self.github_client.get_repo(f"{owner}/{repo_name}")
            
            # Create temporary directory
            temp_dir = tempfile.mkdtemp(prefix="monad_migration_")
            
            # Download repository
            zip_url = repo.get_archive_link("zipball")
            headers = {"Authorization": f"token {token}"} if token else {}
            
            response = requests.get(zip_url, headers=headers)
            response.raise_for_status()
            
            # Extract zip file
            zip_path = Path(temp_dir) / "repo.zip"
            with open(zip_path, "wb") as f:
                f.write(response.content)
            
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(temp_dir)
            
            # Find the extracted folder (it will have a hash name)
            extracted_folders = [f for f in Path(temp_dir).iterdir() if f.is_dir()]
            if extracted_folders:
                repo_path = extracted_folders[0]
                self.current_repo_path = str(repo_path)
                return self.current_repo_path
            else:
                raise Exception("Failed to extract repository")
                
        except Exception as e:
            raise Exception(f"Failed to fetch repository: {str(e)}")

# Global dashboard instance
dashboard = MigrationDashboard()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request,
        "title": "Monad Migration Dashboard"
    })

@app.post("/api/initialize")
async def initialize_api(gemini_key: str = Form(...), github_token: str = Form(None)):
    """Initialize Gemini API and GitHub"""
    # Set environment variables
    os.environ["GEMINI_API_KEY"] = gemini_key
    if github_token:
        os.environ["GITHUB_TOKEN"] = github_token
    
    # Initialize Gemini
    success = await dashboard.initialize_gemini()
    
    if success:
        return JSONResponse({
            "status": "success",
            "message": "API initialized successfully"
        })
    else:
        return JSONResponse({
            "status": "error",
            "message": "Failed to initialize Gemini API"
        }, status_code=500)

@app.post("/api/fetch-repo")
async def fetch_repository(repo_url: str = Form(...)):
    """Fetch repository from GitHub"""
    try:
        github_token = os.getenv("GITHUB_TOKEN", "")
        repo_path = await dashboard.fetch_github_repo(repo_url, github_token)
        
        return JSONResponse({
            "status": "success",
            "message": "Repository fetched successfully",
            "repo_path": repo_path
        })
    except Exception as e:
        return JSONResponse({
            "status": "error",
            "message": str(e)
        }, status_code=400)

@app.post("/api/analyze")
async def analyze_repository():
    """Analyze current repository"""
    if not dashboard.current_repo_path:
        return JSONResponse({
            "status": "error",
            "message": "No repository loaded"
        }, status_code=400)
    
    try:
        # Parse repository
        repo_analysis = await dashboard.repo_parser.parse_repository(dashboard.current_repo_path)
        
        # Detect patterns
        compatibility_analysis = await dashboard.pattern_detector.analyze_compatibility(
            repo_analysis, "ethereum"
        )
        
        return JSONResponse({
            "status": "success",
            "analysis": compatibility_analysis,
            "repository_info": {
                "contracts": len(repo_analysis.contracts),
                "total_lines": repo_analysis.total_lines,
                "complexity_score": repo_analysis.complexity_score
            }
        })
    except Exception as e:
        return JSONResponse({
            "status": "error",
            "message": str(e)
        }, status_code=500)

@app.post("/api/migrate")
async def generate_migration_plan(source_chain: str = Form("ethereum"), target_chain: str = Form("monad")):
    """Generate migration plan"""
    if not dashboard.current_repo_path or not dashboard.gemini_client:
        return JSONResponse({
            "status": "error",
            "message": "Repository not loaded or API not initialized"
        }, status_code=400)
    
    try:
        # Parse repository for analysis
        repo_analysis = await dashboard.repo_parser.parse_repository(dashboard.current_repo_path)
        
        # Generate migration plan with Gemini
        migration_plan = await dashboard.gemini_client.generate_migration_plan(
            {
                "repository": {
                    "contracts": len(repo_analysis.contracts),
                    "total_lines": repo_analysis.total_lines,
                    "complexity_score": repo_analysis.complexity_score
                }
            },
            source_chain,
            target_chain
        )
        
        return JSONResponse({
            "status": "success",
            "migration_plan": migration_plan
        })
    except Exception as e:
        return JSONResponse({
            "status": "error",
            "message": str(e)
        }, status_code=500)

@app.post("/api/upload")
async def upload_repository(file: UploadFile = File(...)):
    """Upload local repository"""
    try:
        # Create temporary directory
        temp_dir = tempfile.mkdtemp(prefix="monad_migration_")
        
        # Save uploaded file
        file_path = Path(temp_dir) / file.filename
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Extract if it's a zip file
        if file_path.suffix == ".zip":
            extract_dir = Path(temp_dir) / "extracted"
            extract_dir.mkdir()
            
            with zipfile.ZipFile(file_path, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)
            
            # Find the main directory
            extracted_folders = [f for f in extract_dir.iterdir() if f.is_dir()]
            if extracted_folders:
                repo_path = str(extracted_folders[0])
            else:
                repo_path = str(extract_dir)
        else:
            repo_path = str(file_path.parent)
        
        dashboard.current_repo_path = repo_path
        
        return JSONResponse({
            "status": "success",
            "message": "Repository uploaded successfully",
            "repo_path": repo_path
        })
    except Exception as e:
        return JSONResponse({
            "status": "error",
            "message": str(e)
        }, status_code=500)

@app.get("/api/status")
async def get_status():
    """Get current system status"""
    return JSONResponse({
        "status": "success",
        "gemini_initialized": dashboard.gemini_client is not None,
        "github_initialized": dashboard.github_client is not None,
        "repository_loaded": dashboard.current_repo_path is not None,
        "repo_path": dashboard.current_repo_path
    })

if __name__ == "__main__":
    # Create basic HTML template
    index_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Monad Migration Dashboard</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
            .container { max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .header { text-align: center; margin-bottom: 30px; }
            .card { background: #f8f9fa; padding: 20px; margin: 20px 0; border-radius: 8px; }
            .form-group { margin: 15px 0; }
            label { display: block; margin-bottom: 5px; font-weight: bold; }
            input, select { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 4px; }
            button { background: #007bff; color: white; padding: 12px 24px; border: none; border-radius: 4px; cursor: pointer; font-size: 16px; }
            button:hover { background: #0056b3; }
            .status { padding: 10px; border-radius: 4px; margin: 10px 0; }
            .success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
            .error { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
            .info { background: #d1ecf1; color: #0c5460; border: 1px solid #bee5eb; }
            pre { background: #f8f9fa; padding: 15px; border-radius: 4px; overflow-x: auto; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🎯 Monad Migration Dashboard</h1>
                <p>AI-powered blockchain migration to Monad ecosystem</p>
            </div>
            
            <!-- API Initialization -->
            <div class="card">
                <h2>🔧 API Configuration</h2>
                <div class="form-group">
                    <label for="gemini_key">Google Gemini API Key:</label>
                    <input type="password" id="gemini_key" placeholder="Enter your Gemini API key">
                </div>
                <div class="form-group">
                    <label for="github_token">GitHub Token (Optional):</label>
                    <input type="password" id="github_token" placeholder="Enter GitHub personal access token">
                </div>
                <button onclick="initializeAPI()">Initialize APIs</button>
                <div id="api_status"></div>
            </div>
            
            <!-- Repository Loading -->
            <div class="card">
                <h2>📂 Load Repository</h2>
                <div class="form-group">
                    <label for="repo_url">GitHub Repository URL:</label>
                    <input type="url" id="repo_url" placeholder="https://github.com/owner/repo">
                </div>
                <button onclick="fetchRepository()">Fetch from GitHub</button>
                
                <div style="margin: 20px 0; text-align: center;">
                    <strong>OR</strong>
                </div>
                
                <div class="form-group">
                    <label for="repo_file">Upload Local Repository (ZIP):</label>
                    <input type="file" id="repo_file" accept=".zip">
                </div>
                <button onclick="uploadRepository()">Upload Repository</button>
                <div id="repo_status"></div>
            </div>
            
            <!-- Analysis Section -->
            <div class="card">
                <h2>🔍 Repository Analysis</h2>
                <button onclick="analyzeRepository()">Analyze Repository</button>
                <div id="analysis_results"></div>
            </div>
            
            <!-- Migration Section -->
            <div class="card">
                <h2>🚀 Migration Planning</h2>
                <div class="form-group">
                    <label for="source_chain">Source Chain:</label>
                    <select id="source_chain">
                        <option value="ethereum">Ethereum</option>
                        <option value="polygon">Polygon</option>
                        <option value="binance-smart-chain">Binance Smart Chain</option>
                        <option value="arbitrum">Arbitrum</option>
                        <option value="optimism">Optimism</option>
                    </select>
                </div>
                <div class="form-group">
                    <label for="target_chain">Target Chain:</label>
                    <select id="target_chain">
                        <option value="monad">Monad</option>
                    </select>
                </div>
                <button onclick="generateMigrationPlan()">Generate Migration Plan</button>
                <div id="migration_results"></div>
            </div>
            
            <!-- System Status -->
            <div class="card">
                <h2>📊 System Status</h2>
                <button onclick="checkStatus()">Check Status</button>
                <div id="system_status"></div>
            </div>
        </div>
        
        <script>
            async function initializeAPI() {
                const geminiKey = document.getElementById('gemini_key').value;
                const githubToken = document.getElementById('github_token').value;
                
                const formData = new FormData();
                formData.append('gemini_key', geminiKey);
                if (githubToken) {
                    formData.append('github_token', githubToken);
                }
                
                try {
                    const response = await fetch('/api/initialize', {
                        method: 'POST',
                        body: formData
                    });
                    const result = await response.json();
                    
                    const statusDiv = document.getElementById('api_status');
                    if (result.status === 'success') {
                        statusDiv.innerHTML = '<div class="status success">✅ APIs initialized successfully!</div>';
                    } else {
                        statusDiv.innerHTML = `<div class="status error">❌ ${result.message}</div>`;
                    }
                } catch (error) {
                    document.getElementById('api_status').innerHTML = 
                        `<div class="status error">❌ Error: ${error.message}</div>`;
                }
            }
            
            async function fetchRepository() {
                const repoUrl = document.getElementById('repo_url').value;
                
                const formData = new FormData();
                formData.append('repo_url', repoUrl);
                
                try {
                    const response = await fetch('/api/fetch-repo', {
                        method: 'POST',
                        body: formData
                    });
                    const result = await response.json();
                    
                    const statusDiv = document.getElementById('repo_status');
                    if (result.status === 'success') {
                        statusDiv.innerHTML = `<div class="status success">✅ Repository fetched: ${result.repo_path}</div>`;
                    } else {
                        statusDiv.innerHTML = `<div class="status error">❌ ${result.message}</div>`;
                    }
                } catch (error) {
                    document.getElementById('repo_status').innerHTML = 
                        `<div class="status error">❌ Error: ${error.message}</div>`;
                }
            }
            
            async function uploadRepository() {
                const fileInput = document.getElementById('repo_file');
                if (!fileInput.files[0]) {
                    alert('Please select a file first');
                    return;
                }
                
                const formData = new FormData();
                formData.append('file', fileInput.files[0]);
                
                try {
                    const response = await fetch('/api/upload', {
                        method: 'POST',
                        body: formData
                    });
                    const result = await response.json();
                    
                    const statusDiv = document.getElementById('repo_status');
                    if (result.status === 'success') {
                        statusDiv.innerHTML = `<div class="status success">✅ Repository uploaded: ${result.repo_path}</div>`;
                    } else {
                        statusDiv.innerHTML = `<div class="status error">❌ ${result.message}</div>`;
                    }
                } catch (error) {
                    document.getElementById('repo_status').innerHTML = 
                        `<div class="status error">❌ Error: ${error.message}</div>`;
                }
            }
            
            async function analyzeRepository() {
                try {
                    const response = await fetch('/api/analyze', {
                        method: 'POST'
                    });
                    const result = await response.json();
                    
                    const resultsDiv = document.getElementById('analysis_results');
                    if (result.status === 'success') {
                        resultsDiv.innerHTML = `
                            <div class="status success">✅ Analysis completed!</div>
                            <div class="info">
                                <strong>Repository Summary:</strong><br>
                                Contracts: ${result.repository_info.contracts}<br>
                                Total Lines: ${result.repository_info.total_lines}<br>
                                Complexity Score: ${result.repository_info.complexity_score.toFixed(2)}<br>
                            </div>
                            <pre>${JSON.stringify(result.analysis, null, 2)}</pre>
                        `;
                    } else {
                        resultsDiv.innerHTML = `<div class="status error">❌ ${result.message}</div>`;
                    }
                } catch (error) {
                    document.getElementById('analysis_results').innerHTML = 
                        `<div class="status error">❌ Error: ${error.message}</div>`;
                }
            }
            
            async function generateMigrationPlan() {
                const sourceChain = document.getElementById('source_chain').value;
                const targetChain = document.getElementById('target_chain').value;
                
                const formData = new FormData();
                formData.append('source_chain', sourceChain);
                formData.append('target_chain', targetChain);
                
                try {
                    const response = await fetch('/api/migrate', {
                        method: 'POST',
                        body: formData
                    });
                    const result = await response.json();
                    
                    const resultsDiv = document.getElementById('migration_results');
                    if (result.status === 'success') {
                        resultsDiv.innerHTML = `
                            <div class="status success">✅ Migration plan generated!</div>
                            <pre>${JSON.stringify(result.migration_plan, null, 2)}</pre>
                        `;
                    } else {
                        resultsDiv.innerHTML = `<div class="status error">❌ ${result.message}</div>`;
                    }
                } catch (error) {
                    document.getElementById('migration_results').innerHTML = 
                        `<div class="status error">❌ Error: ${error.message}</div>`;
                }
            }
            
            async function checkStatus() {
                try {
                    const response = await fetch('/api/status');
                    const result = await response.json();
                    
                    const statusDiv = document.getElementById('system_status');
                    statusDiv.innerHTML = `
                        <div class="info">
                            <strong>System Status:</strong><br>
                            Gemini API: ${result.gemini_initialized ? '✅ Initialized' : '❌ Not initialized'}<br>
                            GitHub: ${result.github_initialized ? '✅ Initialized' : '❌ Not initialized'}<br>
                            Repository: ${result.repository_loaded ? '✅ Loaded' : '❌ Not loaded'}<br>
                            ${result.repo_path ? `Path: ${result.repo_path}` : ''}
                        </div>
                    `;
                } catch (error) {
                    document.getElementById('system_status').innerHTML = 
                        `<div class="status error">❌ Error: ${error.message}</div>`;
                }
            }
            
            // Check status on page load
            window.onload = checkStatus;
        </script>
    </body>
    </html>
    """
    
    # Write the template file
    with open(templates_dir / "index.html", "w") as f:
        f.write(index_html)
    
    print("🚀 Starting Monad Migration Dashboard...")
    print("🌐 Access the dashboard at: http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)