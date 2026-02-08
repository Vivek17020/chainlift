#!/usr/bin/env python3
"""
Setup script for Monad Migration MCP
Automates the installation and configuration process
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def install_dependencies():
    """Install Python dependencies"""
    print("📦 Installing Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def check_solidity_compiler():
    """Check if Solidity compiler is available"""
    print("🔍 Checking Solidity compiler...")
    try:
        result = subprocess.run(["solc", "--version"], 
                              capture_output=True, text=True, check=True)
        version_line = result.stdout.split('\n')[1]
        print(f"✅ Solidity compiler found: {version_line}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠️  Solidity compiler not found")
        print("Please install Solidity compiler:")
        print("  npm install -g solc")
        print("  # or")
        print("  brew install solidity  # macOS")
        return False

def create_env_file():
    """Create .env file template"""
    env_file = Path(".env")
    if not env_file.exists():
        print("📝 Creating .env file template...")
        env_content = """# Anthropic API Configuration
ANTHROPIC_API_KEY=your_api_key_here

# Testnet RPC Endpoints
MONAD_TESTNET_RPC=https://testnet.monad.dev
SEPOLIA_RPC=https://sepolia.infura.io/v3/YOUR_PROJECT_ID

# Optional: Custom configuration
LOG_LEVEL=INFO
"""
        env_file.write_text(env_content)
        print("✅ .env file created")
        print("💡 Please update ANTHROPIC_API_KEY with your actual API key")
        return True
    else:
        print("✅ .env file already exists")
        return True

def validate_installation():
    """Validate that installation was successful"""
    print("🧪 Validating installation...")
    
    # Test imports
    try:
        # Add src to path
        src_path = Path(__file__).parent / "src"
        sys.path.insert(0, str(src_path))
        
        from analyzer.repository_parser import RepositoryParser
        from transformer.transformation_engine import TransformationEngine
        from utils.claude_client import ClaudeClient
        
        print("✅ All modules imported successfully")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def run_example():
    """Run the example script"""
    print("🚀 Running example migration...")
    try:
        example_script = Path("examples/migrate_erc20.py")
        if example_script.exists():
            subprocess.run([sys.executable, str(example_script)], check=True)
            print("✅ Example completed successfully")
            return True
        else:
            print("⚠️  Example script not found")
            return False
    except subprocess.CalledProcessError:
        print("❌ Example failed - this is expected without API key")
        return True

def main():
    """Main setup function"""
    print("🎯 Monad Migration MCP Setup")
    print("=" * 40)
    
    # Check prerequisites
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Check Solidity compiler
    check_solidity_compiler()  # Warning only, not fatal
    
    # Create configuration files
    create_env_file()
    
    # Validate installation
    if not validate_installation():
        sys.exit(1)
    
    # Run example
    run_example()
    
    print("\n" + "=" * 40)
    print("🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Set your ANTHROPIC_API_KEY in the .env file")
    print("2. Run the server: python -m src.server")
    print("3. Try the example: python examples/migrate_erc20.py")
    print("4. Check documentation: README.md")
    
    print("\n🔧 Quick start commands:")
    print("To run the MCP server:")
    print("  python -m src.server")
    print("\nTo run the example:")
    print("  python examples/migrate_erc20.py")
    print("\nTo run tests:")
    print("  pytest tests/")

if __name__ == "__main__":
    main()