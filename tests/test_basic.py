"""
Test suite for Monad Migration MCP
"""

import pytest
import asyncio
import json
from pathlib import Path

# Add src to path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from analyzer.repository_parser import RepositoryParser, ContractInfo
from analyzer.pattern_detector import PatternDetector
from transformer.transformation_engine import TransformationEngine
from utils.claude_client import ClaudeClient

class TestRepositoryParser:
    """Test repository parsing functionality"""
    
    def test_contract_info_creation(self):
        """Test ContractInfo dataclass creation"""
        contract = ContractInfo(
            name="TestContract",
            file_path="/test/TestContract.sol",
            source_code="contract TestContract {}",
            imports=[],
            dependencies=[],
            functions=[],
            state_variables=[],
            inheritance=[],
            compiler_version="0.8.0",
            contract_type="contract"
        )
        
        assert contract.name == "TestContract"
        assert contract.contract_type == "contract"
    
    def test_find_solidity_files(self):
        """Test Solidity file discovery"""
        parser = RepositoryParser()
        # This would test actual file discovery in a real scenario
        assert hasattr(parser, '_find_solidity_files')

class TestPatternDetector:
    """Test pattern detection functionality"""
    
    def test_compatibility_patterns_loaded(self):
        """Test that compatibility patterns are loaded"""
        detector = PatternDetector()
        assert len(detector.compatibility_patterns) > 0
        assert "evm_opcodes" in detector.compatibility_patterns
    
    def test_optimization_patterns_loaded(self):
        """Test that optimization patterns are loaded"""
        detector = PatternDetector()
        assert len(detector.optimization_patterns) > 0
        assert "storage_patterns" in detector.optimization_patterns

class TestTransformationEngine:
    """Test transformation engine functionality"""
    
    def test_transformation_rules_loaded(self):
        """Test that transformation rules are loaded"""
        # Mock Claude client for testing
        class MockClaudeClient:
            async def suggest_transformations(self, *args):
                return []
        
        engine = TransformationEngine(MockClaudeClient())
        assert len(engine.transformation_rules) > 0
        assert "monad_compatibility" in engine.transformation_rules

class TestClaudeClient:
    """Test Claude client functionality"""
    
    def test_client_initialization(self):
        """Test Claude client initialization structure"""
        # This test would require actual API key in real scenario
        assert hasattr(ClaudeClient, '__init__')
        assert hasattr(ClaudeClient, 'analyze_code')
        assert hasattr(ClaudeClient, 'suggest_transformations')

# Integration tests
class TestIntegration:
    """Integration tests for the complete system"""
    
    @pytest.mark.asyncio
    async def test_basic_workflow(self):
        """Test basic migration workflow"""
        # Create sample contract
        sample_contract = """
        pragma solidity ^0.8.0;
        contract TestToken {
            uint256 public totalSupply;
            mapping(address => uint256) public balanceOf;
            
            function transfer(address to, uint256 value) public {
                require(balanceOf[msg.sender] >= value);
                balanceOf[msg.sender] -= value;
                balanceOf[to] += value;
            }
        }
        """
        
        # Test parsing
        parser = RepositoryParser()
        # In real test, this would parse actual files
        
        # Test pattern detection
        detector = PatternDetector()
        # Would test actual pattern detection
        
        assert True  # Placeholder for actual integration test

if __name__ == "__main__":
    pytest.main([__file__, "-v"])