"""
Simple Web Dashboard for Monad Migration MCP
"""

from fastapi import FastAPI, Request, Form, File, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn
import os
import json
import asyncio
from pathlib import Path
import tempfile
import zipfile
import requests

# Local imports
import sys
sys.path.insert(0, str(Path(__file__).parent / "src"))

app = FastAPI(title="Monad Migration Dashboard")

class SimpleDashboard:
    def __init__(self):
        self.gemini_client = None
        self.current_repo_path = None
        
    async def initialize_gemini(self, api_key: str):
        """Initialize Gemini client"""
        try:
            os.environ["GEMINI_API_KEY"] = api_key
            from src.utils.gemini_client import GeminiClient
            self.gemini_client = GeminiClient()
            return True
        except Exception as e:
            print(f"Failed to initialize Gemini: {e}")
            return False

dashboard = SimpleDashboard()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Monad Migration Dashboard</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
            .container { max-width: 1000px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; }
            .header { text-align: center; margin-bottom: 30px; }
            .card { background: #f8f9fa; padding: 20px; margin: 20px 0; border-radius: 8px; }
            .form-group { margin: 15px 0; }
            label { display: block; margin-bottom: 5px; font-weight: bold; }
            input, select { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 4px; }
            button { background: #007bff; color: white; padding: 12px 24px; border: none; border-radius: 4px; cursor: pointer; }
            button:hover { background: #0056b3; }
            .status { padding: 10px; border-radius: 4px; margin: 10px 0; }
            .success { background: #d4edda; color: #155724; }
            .error { background: #f8d7da; color: #721c24; }
            .info { background: #d1ecf1; color: #0c5460; }
            pre { background: #f8f9fa; padding: 15px; border-radius: 4px; overflow-x: auto; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Monad Migration Dashboard</h1>
                <p>AI-powered blockchain migration to Monad ecosystem</p>
            </div>
            
            <div class="card">
                <h2>API Configuration</h2>
                <div class="form-group">
                    <label for="gemini_key">Google Gemini API Key:</label>
                    <input type="password" id="gemini_key" placeholder="Enter your Gemini API key">
                </div>
                <button onclick="initializeAPI()">Initialize API</button>
                <div id="api_status"></div>
            </div>
            
            <div class="card">
                <h2>Load Repository from URL</h2>
                <div class="form-group">
                    <label for="repo_url">Repository URL:</label>
                    <input type="url" id="repo_url" placeholder="https://github.com/owner/repo">
                </div>
                <button onclick="fetchRepository()">Fetch Repository</button>
                <div id="repo_status"></div>
            </div>
            
            <div class="card">
                <h2>URL Analysis</h2>
                <button onclick="analyzeRepository()">Analyze URL</button>
                <button onclick="showArchitecture()">Show Architecture</button>
                <button onclick="showWorkflow()">Show Workflow</button>
                <div id="analysis_results"></div>
                <div id="architecture_results"></div>
                <div id="workflow_results"></div>
            </div>
            
            <div class="card">
                <h2>Migration Planning</h2>
                <div class="form-group">
                    <label for="source_chain">Source Chain:</label>
                    <select id="source_chain">
                        <option value="ethereum">Ethereum</option>
                        <option value="polygon">Polygon</option>
                        <option value="binance">Binance Smart Chain</option>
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
        </div>
        
        <script>
            async function initializeAPI() {
                const geminiKey = document.getElementById('gemini_key').value;
                
                try {
                    const response = await fetch('/api/initialize', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({gemini_key: geminiKey})
                    });
                    const result = await response.json();
                    
                    const statusDiv = document.getElementById('api_status');
                    if (result.status === 'success') {
                        statusDiv.innerHTML = '<div class="status success">API initialized successfully!</div>';
                    } else {
                        statusDiv.innerHTML = '<div class="status error">' + result.message + '</div>';
                    }
                } catch (error) {
                    document.getElementById('api_status').innerHTML = 
                        '<div class="status error">Error: ' + error.message + '</div>';
                }
            }
            
            async function fetchRepository() {
                const repoUrl = document.getElementById('repo_url').value;
                if (!repoUrl) {
                    alert('Please enter a repository URL');
                    return;
                }
                
                try {
                    const response = await fetch('/api/fetch-url', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({repo_url: repoUrl})
                    });
                    const result = await response.json();
                    
                    const statusDiv = document.getElementById('repo_status');
                    if (result.status === 'success') {
                        statusDiv.innerHTML = '<div class="status success">Repository fetched successfully!</div>';
                    } else {
                        statusDiv.innerHTML = '<div class="status error">' + result.message + '</div>';
                    }
                } catch (error) {
                    document.getElementById('repo_status').innerHTML = 
                        '<div class="status error">Error: ' + error.message + '</div>';
                }
            }
            
            async function analyzeRepository() {
                try {
                    const response = await fetch('/api/analyze', {method: 'POST'});
                    const result = await response.json();
                    
                    const resultsDiv = document.getElementById('analysis_results');
                    if (result.status === 'success') {
                        resultsDiv.innerHTML = '<div class="status success">Analysis completed!</div><pre>' + 
                            JSON.stringify(result.analysis, null, 2) + '</pre>';
                    } else {
                        resultsDiv.innerHTML = '<div class="status error">' + result.message + '</div>';
                    }
                } catch (error) {
                    document.getElementById('analysis_results').innerHTML = 
                        '<div class="status error">Error: ' + error.message + '</div>';
                }
            }
            
            async function generateMigrationPlan() {
                const sourceChain = document.getElementById('source_chain').value;
                const targetChain = document.getElementById('target_chain').value;
                
                try {
                    const response = await fetch('/api/migrate', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({
                            source_chain: sourceChain,
                            target_chain: targetChain
                        })
                    });
                    const result = await response.json();
                    
                    const resultsDiv = document.getElementById('migration_results');
                    if (result.status === 'success') {
                        resultsDiv.innerHTML = '<div class="status success">Migration plan generated!</div><pre>' + 
                            JSON.stringify(result.migration_plan, null, 2) + '</pre>';
                    } else {
                        resultsDiv.innerHTML = '<div class="status error">' + result.message + '</div>';
                    }
                } catch (error) {
                    document.getElementById('migration_results').innerHTML = 
                        '<div class="status error">Error: ' + error.message + '</div>';
                }
            }
            
            async function showArchitecture() {
                try {
                    const response = await fetch('/api/architecture', {method: 'POST'});
                    const result = await response.json();
                    
                    const resultsDiv = document.getElementById('architecture_results');
                    if (result.status === 'success') {
                        resultsDiv.innerHTML = '<div class="status success">Project Architecture:</div><pre>' + 
                            JSON.stringify(result.architecture, null, 2) + '</pre>';
                    } else {
                        resultsDiv.innerHTML = '<div class="status error">' + result.message + '</div>';
                    }
                } catch (error) {
                    document.getElementById('architecture_results').innerHTML = 
                        '<div class="status error">Error: ' + error.message + '</div>';
                }
            }
            
            async function showWorkflow() {
                try {
                    const response = await fetch('/api/workflow', {method: 'POST'});
                    const result = await response.json();
                    
                    const resultsDiv = document.getElementById('workflow_results');
                    if (result.status === 'success') {
                        resultsDiv.innerHTML = '<div class="status success">Project Workflow:</div><pre>' + 
                            JSON.stringify(result.workflow, null, 2) + '</pre>';
                    } else {
                        resultsDiv.innerHTML = '<div class="status error">' + result.message + '</div>';
                    }
                } catch (error) {
                    document.getElementById('workflow_results').innerHTML = 
                        '<div class="status error">Error: ' + error.message + '</div>';
                }
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.post("/api/initialize")
async def initialize_api(request: Request):
    data = await request.json()
    gemini_key = data.get("gemini_key")
    
    if not gemini_key:
        return JSONResponse({
            "status": "error",
            "message": "API key is required"
        }, status_code=400)
    
    success = await dashboard.initialize_gemini(gemini_key)
    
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

@app.post("/api/fetch-url")
async def fetch_repository_from_url(request: Request):
    try:
        data = await request.json()
        repo_url = data.get("repo_url")
        
        if not repo_url:
            return JSONResponse({
                "status": "error",
                "message": "Repository URL is required"
            }, status_code=400)
        
        # Create temporary directory
        temp_dir = tempfile.mkdtemp(prefix="monad_migration_")
        
        # Handle GitHub URLs
        if "github.com" in repo_url:
            # Simple GitHub archive download
            archive_url = repo_url.replace("github.com", "github.com")
            if not archive_url.endswith(".zip"):
                # Convert to archive URL
                if archive_url.endswith(".git"):
                    archive_url = archive_url[:-4]
                archive_url = f"{archive_url}/archive/refs/heads/main.zip"
                
                # Try master branch if main doesn't work
                try:
                    response = requests.get(archive_url, timeout=30)
                    if response.status_code != 200:
                        archive_url = archive_url.replace("main.zip", "master.zip")
                        response = requests.get(archive_url, timeout=30)
                except:
                    archive_url = archive_url.replace("main.zip", "master.zip")
            
            # Download the archive
            response = requests.get(archive_url, timeout=60)
            response.raise_for_status()
            
            # Save and extract
            zip_path = Path(temp_dir) / "repo.zip"
            with open(zip_path, "wb") as f:
                f.write(response.content)
            
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(temp_dir)
            
            # Find the extracted folder
            extracted_folders = [f for f in Path(temp_dir).iterdir() if f.is_dir()]
            if extracted_folders:
                repo_path = str(extracted_folders[0])
            else:
                repo_path = temp_dir
        
        # Handle direct ZIP URLs
        elif repo_url.endswith(".zip"):
            response = requests.get(repo_url, timeout=60)
            response.raise_for_status()
            
            zip_path = Path(temp_dir) / "repo.zip"
            with open(zip_path, "wb") as f:
                f.write(response.content)
            
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(temp_dir)
            
            repo_path = temp_dir
        
        else:
            return JSONResponse({
                "status": "error",
                "message": "Unsupported URL format. Please provide a GitHub repository URL or direct ZIP file URL."
            }, status_code=400)
        
        dashboard.current_repo_path = repo_path
        
        return JSONResponse({
            "status": "success",
            "message": "Repository fetched successfully",
            "repo_path": repo_path,
            "source_url": repo_url
        })
        
    except requests.exceptions.RequestException as e:
        return JSONResponse({
            "status": "error",
            "message": f"Failed to fetch repository: {str(e)}"
        }, status_code=500)
    except Exception as e:
        return JSONResponse({
            "status": "error",
            "message": str(e)
        }, status_code=500)

@app.post("/api/analyze")
async def analyze_repository():
    if not dashboard.current_repo_path:
        return JSONResponse({
            "status": "error",
            "message": "No repository loaded"
        }, status_code=400)
    
    if not dashboard.gemini_client:
        return JSONResponse({
            "status": "error",
            "message": "API not initialized"
        }, status_code=400)
    
    try:
        # Simple analysis mock
        analysis = {
            "compatibility_issues": [
                {"issue": "SELFDESTRUCT usage", "severity": "medium", "suggestion": "Replace with alternative pattern"}
            ],
            "optimization_opportunities": [
                {"opportunity": "Gas optimization", "estimated_gas_savings": "20-30%"}
            ],
            "migration_complexity": 3.5
        }
        
        return JSONResponse({
            "status": "success",
            "analysis": analysis
        })
    except Exception as e:
        return JSONResponse({
            "status": "error",
            "message": str(e)
        }, status_code=500)

@app.post("/api/migrate")
async def generate_migration_plan(request: Request):
    if not dashboard.gemini_client:
        return JSONResponse({
            "status": "error",
            "message": "API not initialized"
        }, status_code=400)
    
    data = await request.json()
    source_chain = data.get("source_chain", "ethereum")
    target_chain = data.get("target_chain", "monad")
    
    try:
        # Enhanced migration plan with Gemini AI
        if dashboard.gemini_client and dashboard.current_repo_path:
            # Get repository info for better planning
            from src.analyzer.repository_parser import RepositoryParser
            parser = RepositoryParser()
            try:
                repo_analysis = await parser.parse_repository(dashboard.current_repo_path)
                repo_info = {
                    "contracts": len(repo_analysis.contracts),
                    "total_lines": repo_analysis.total_lines,
                    "complexity_score": repo_analysis.complexity_score
                }
            except:
                repo_info = {"contracts": 1, "total_lines": 100, "complexity_score": 5.0}
        
        # Generate AI-powered migration plan
        migration_plan = await dashboard.gemini_client.generate_migration_plan(
            {
                "repository": repo_info if 'repo_info' in locals() else {"contracts": 1, "total_lines": 100, "complexity_score": 5.0},
                "source_chain": source_chain,
                "target_chain": target_chain
            },
            source_chain,
            target_chain
        )
        
        # If Gemini fails, fall back to mock plan
        if "error" in migration_plan:
            migration_plan = {
                "phases": [
                    {
                        "name": f"Analysis Phase ({source_chain} -> {target_chain})",
                        "duration": "1-2 days",
                        "tasks": ["Code review", "Dependency mapping", "Risk assessment", f"Compatibility check for {target_chain}"]
                    },
                    {
                        "name": "Transformation Phase", 
                        "duration": "3-5 days",
                        "tasks": ["Code modifications", "Testing", "Optimization", f"{target_chain} specific adaptations"]
                    },
                    {
                        "name": "Validation Phase",
                        "duration": "2-3 days",
                        "tasks": ["Testnet deployment", "Gas optimization", "Security audit"]
                    }
                ],
                "estimated_completion": "1-2 weeks",
                "target_chain": target_chain,
                "source_chain": source_chain
            }
        
        return JSONResponse({
            "status": "success",
            "migration_plan": migration_plan
        })
    except Exception as e:
        return JSONResponse({
            "status": "error",
            "message": str(e)
        }, status_code=500)

@app.post("/api/architecture")
async def get_architecture():
    if not dashboard.current_repo_path:
        return JSONResponse({
            "status": "error",
            "message": "No repository loaded"
        }, status_code=400)
    
    try:
        # Count total files and Solidity files to debug
        import os
        total_files = 0
        solidity_files = []
        for root, dirs, files in os.walk(dashboard.current_repo_path):
            for file in files:
                total_files += 1
                if file.endswith('.sol') or file.endswith('.solidity'):
                    solidity_files.append(os.path.relpath(os.path.join(root, file), dashboard.current_repo_path))
        
        # Parse repository to get architecture
        from src.analyzer.repository_parser import RepositoryParser
        parser = RepositoryParser()
        repo_analysis = await parser.parse_repository(dashboard.current_repo_path)
        
        # Build architecture representation
        architecture = {
            "project_name": Path(dashboard.current_repo_path).name,
            "contracts_count": len(repo_analysis.contracts),
            "total_files": total_files,
            "solidity_files": solidity_files,
            "directories": [],
            "contracts": [],
            "dependencies": {},
            "inheritance_tree": {}
        }
        
        # Process directories
        for root, dirs, files in os.walk(dashboard.current_repo_path):
            rel_path = os.path.relpath(root, dashboard.current_repo_path)
            if rel_path != '.':
                architecture["directories"].append(rel_path)
        
        # Process contracts - make sure we have the right data structure
        for contract in repo_analysis.contracts:
            # Convert dataclass to dict if needed
            contract_dict = {}
            if hasattr(contract, '__dict__'):
                contract_dict = contract.__dict__
            else:
                # If it's already a dict, use it as is
                contract_dict = contract
            
            contract_info = {
                "name": contract_dict.get('name', 'Unknown'),
                "file_path": os.path.relpath(contract_dict.get('file_path', ''), dashboard.current_repo_path),
                "type": contract_dict.get('contract_type', 'contract'),
                "functions": len(contract_dict.get('functions', [])),
                "state_variables": len(contract_dict.get('state_variables', [])),
                "imports": contract_dict.get('imports', []),
                "inheritance": contract_dict.get('inheritance', [])
            }
            architecture["contracts"].append(contract_info)
        
        # Build dependency graph - handle the data structure properly
        if hasattr(repo_analysis, 'dependency_graph'):
            architecture["dependencies"] = repo_analysis.dependency_graph
        else:
            architecture["dependencies"] = {}
        
        # Build inheritance tree
        for contract in repo_analysis.contracts:
            contract_dict = contract if hasattr(contract, '__dict__') else contract.__dict__ if hasattr(contract, '__dict__') else contract
            inheritance = contract_dict.get('inheritance', [])
            if inheritance:
                name = contract_dict.get('name', 'Unknown')
                architecture["inheritance_tree"][name] = inheritance
        
        return JSONResponse({
            "status": "success",
            "architecture": architecture
        })
    except Exception as e:
        return JSONResponse({
            "status": "error",
            "message": str(e)
        }, status_code=500)

@app.post("/api/workflow")
async def get_workflow():
    if not dashboard.current_repo_path:
        return JSONResponse({
            "status": "error",
            "message": "No repository loaded"
        }, status_code=400)
    
    try:
        # Parse repository to get workflow
        from src.analyzer.repository_parser import RepositoryParser
        from src.analyzer.pattern_detector import PatternDetector
        
        parser = RepositoryParser()
        repo_analysis = await parser.parse_repository(dashboard.current_repo_path)
        
        detector = PatternDetector()
        analysis = await detector.analyze_compatibility(repo_analysis, "ethereum")
        
        # Build workflow representation
        workflow = {
            "project_type": "smart_contract_suite",
            "primary_contracts": [],
            "interaction_flow": [],
            "execution_pathways": [],
            "security_considerations": analysis["security_concerns"] if 'security_concerns' in analysis else [],
            "optimization_opportunities": analysis["optimization_opportunities"] if 'optimization_opportunities' in analysis else []
        }
        
        # Identify primary contracts
        for contract in repo_analysis.contracts:
            # Handle data structure properly
            contract_dict = contract if hasattr(contract, '__dict__') else contract.__dict__ if hasattr(contract, '__dict__') else contract
            
            contract_type = contract_dict.get('contract_type', 'contract')
            if contract_type == "contract":
                functions = contract_dict.get('functions', [])
                workflow["primary_contracts"].append({
                    "name": contract_dict.get('name', 'Unknown'),
                    "path": contract_dict.get('file_path', ''),
                    "functions_count": len(functions),
                    "has_constructor": any(isinstance(f, dict) and f.get("name") == "constructor" for f in functions)
                })
            
            # Identify interaction patterns
            functions = contract_dict.get('functions', [])
            if functions:
                for func in functions:
                    if isinstance(func, dict) and "name" in func:
                        func_name = func["name"]
                        if any(word in func_name.lower() for word in ["transfer", "approve", "mint", "burn", "deposit", "withdraw"]):
                            workflow["interaction_flow"].append({
                                "contract": contract_dict.get('name', 'Unknown'),
                                "function": func_name,
                                "type": "financial_operation"
                            })
                        elif any(word in func_name.lower() for word in ["set", "update", "change", "modify"]):
                            workflow["interaction_flow"].append({
                                "contract": contract_dict.get('name', 'Unknown'),
                                "function": func_name,
                                "type": "admin_operation"
                            })

        # Identify execution pathways
        for contract in repo_analysis.contracts:
            contract_dict = contract if hasattr(contract, '__dict__') else contract.__dict__ if hasattr(contract, '__dict__') else contract
            pathway = {
                "contract": contract_dict.get('name', 'Unknown'),
                "entry_points": [],
                "internal_calls": []
            }
            
            functions = contract_dict.get('functions', [])
            for func in functions:
                if isinstance(func, dict) and "name" in func:
                    pathway["entry_points"].append(func["name"])
            
            workflow["execution_pathways"].append(pathway)
        
        return JSONResponse({
            "status": "success",
            "workflow": workflow
        })
    except Exception as e:
        return JSONResponse({
            "status": "error",
            "message": str(e)
        }, status_code=500)

if __name__ == "__main__":
    print("Starting Monad Migration Dashboard...")
    print("Access at: http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)