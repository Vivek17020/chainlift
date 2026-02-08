"""
Example: Simple ERC-20 Token Migration
Demonstrates basic usage of the Monad Migration MCP
"""

import asyncio
import json
import os
from pathlib import Path

# Add src to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.server import MonadMigrationServer

async def migrate_erc20_example():
    """Migrate a simple ERC-20 token contract"""
    
    # Create sample contract directory
    sample_dir = Path("examples/sample_contracts")
    sample_dir.mkdir(exist_ok=True)
    
    # Create sample ERC-20 contract
    erc20_contract = """
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract SimpleToken {
    string public name = "Simple Token";
    string public symbol = "STK";
    uint8 public decimals = 18;
    uint256 public totalSupply;
    
    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;
    
    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);
    
    constructor(uint256 initialSupply) {
        totalSupply = initialSupply;
        balanceOf[msg.sender] = initialSupply;
        emit Transfer(address(0), msg.sender, initialSupply);
    }
    
    function transfer(address to, uint256 value) public returns (bool) {
        require(balanceOf[msg.sender] >= value, "Insufficient balance");
        balanceOf[msg.sender] -= value;
        balanceOf[to] += value;
        emit Transfer(msg.sender, to, value);
        return true;
    }
    
    function approve(address spender, uint256 value) public returns (bool) {
        allowance[msg.sender][spender] = value;
        emit Approval(msg.sender, spender, value);
        return true;
    }
    
    function transferFrom(address from, address to, uint256 value) public returns (bool) {
        require(balanceOf[from] >= value, "Insufficient balance");
        require(allowance[from][msg.sender] >= value, "Insufficient allowance");
        
        balanceOf[from] -= value;
        balanceOf[to] += value;
        allowance[from][msg.sender] -= value;
        
        emit Transfer(from, to, value);
        return true;
    }
}
"""
    
    # Write sample contract
    contract_file = sample_dir / "SimpleToken.sol"
    with open(contract_file, 'w') as f:
        f.write(erc20_contract)
    
    print("📁 Created sample ERC-20 contract")
    print(f"📍 Location: {contract_file}")
    
    # Initialize migration server
    print("\n🚀 Initializing Monad Migration Server...")
    server = MonadMigrationServer()
    
    try:
        # Step 1: Analyze repository
        print("\n🔍 Analyzing contract for compatibility...")
        analysis = await server.server.call_tool("analyze_repository", {
            "repository_path": str(sample_dir),
            "source_chain": "ethereum"
        })
        
        print("✅ Analysis complete")
        print(json.dumps(json.loads(analysis[0].text), indent=2))
        
        # Step 2: Generate migration plan
        print("\n📋 Generating migration plan...")
        plan = await server.server.call_tool("generate_migration_plan", {
            "repository_path": str(sample_dir),
            "source_chain": "ethereum",
            "target_chain": "monad"
        })
        
        print("✅ Migration plan generated")
        print(json.dumps(json.loads(plan[0].text), indent=2))
        
        # Step 3: Explain changes (using sample data)
        print("\n📝 Explaining transformation rationale...")
        explanations = await server.server.call_tool("explain_changes", {
            "changes": [
                {
                    "type": "gas_optimization",
                    "original": "balanceOf[msg.sender] -= value;",
                    "transformed": "unchecked { balanceOf[msg.sender] -= value; }",
                    "rationale": "Optimize arithmetic operations"
                }
            ],
            "original_code": erc20_contract[:200],
            "transformed_code": erc20_contract[:200] + " // Optimized version"
        })
        
        print("✅ Explanations generated")
        print(json.dumps(json.loads(explanations[0].text), indent=2))
        
        print("\n🎉 Migration example completed successfully!")
        print("\n📊 Summary:")
        print("- Repository analyzed for Monad compatibility")
        print("- Migration plan generated with optimization suggestions")
        print("- Transformation rationale provided")
        print("- Ready for testnet validation")
        
    except Exception as e:
        print(f"❌ Error during migration: {e}")
        print("💡 Make sure you have set ANTHROPIC_API_KEY environment variable")

if __name__ == "__main__":
    print("🎯 Monad Migration MCP - ERC-20 Example")
    print("=" * 50)
    
    # Check for API key
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("⚠️  Warning: ANTHROPIC_API_KEY not set")
        print("Please set your Anthropic API key:")
        print("  export ANTHROPIC_API_KEY='your-api-key-here'")
        print("  # or on Windows:")
        print("  set ANTHROPIC_API_KEY=your-api-key-here")
    else:
        asyncio.run(migrate_erc20_example())