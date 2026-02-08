"""
Pattern Detector for Blockchain Compatibility Analysis
Identifies common patterns and compatibility issues in smart contracts
"""

import re
import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class CompatibilityIssue:
    """Represents a compatibility issue found in code"""
    issue_type: str
    severity: str  # critical, high, medium, low
    location: str
    description: str
    suggestion: str
    affected_functions: List[str]

@dataclass
class OptimizationOpportunity:
    """Represents a gas optimization opportunity"""
    pattern: str
    location: str
    current_implementation: str
    suggested_implementation: str
    estimated_gas_savings: str
    complexity: str  # simple, moderate, complex

class PatternDetector:
    def __init__(self):
        self.compatibility_patterns = self._load_compatibility_patterns()
        self.optimization_patterns = self._load_optimization_patterns()
        self.security_patterns = self._load_security_patterns()
    
    def _load_compatibility_patterns(self) -> Dict[str, Any]:
        """Load blockchain compatibility patterns"""
        return {
            "evm_opcodes": {
                "SELFDESTRUCT": {
                    "severity": "high",
                    "description": "SELFDESTRUCT opcode behavior differs on Monad",
                    "suggestion": "Use alternative contract termination patterns"
                },
                "CREATE2": {
                    "severity": "medium",
                    "description": "CREATE2 address calculation may differ",
                    "suggestion": "Verify address generation logic"
                }
            },
            "precompiles": {
                "ecrecover": {
                    "severity": "medium",
                    "description": "ECRECOVER precompile gas costs may vary",
                    "suggestion": "Test signature verification thoroughly"
                }
            },
            "block_properties": {
                "block.timestamp": {
                    "severity": "medium",
                    "description": "Timestamp precision differences",
                    "suggestion": "Use appropriate time-based logic"
                },
                "block.difficulty": {
                    "severity": "high",
                    "description": "Not available on all chains",
                    "suggestion": "Replace with chain-specific alternatives"
                }
            }
        }
    
    def _load_optimization_patterns(self) -> Dict[str, Any]:
        """Load gas optimization patterns"""
        return {
            "storage_patterns": {
                "sload_sstore": {
                    "pattern": r"sload\s*\(\s*\d+\s*\).*?sstore\s*\(\s*\d+\s*\)",
                    "suggestion": "Batch storage operations",
                    "gas_savings": "200-500 gas per operation"
                }
            },
            "loop_optimizations": {
                "array_length_in_loop": {
                    "pattern": r"for\s*\(.*?i\s*<\s*array\.length",
                    "suggestion": "Cache array length before loop",
                    "gas_savings": "3-10 gas per iteration"
                }
            },
            "function_modifiers": {
                "view_pure_optimization": {
                    "pattern": r"function\s+\w+\s*\([^)]*\)\s+(public|external)",
                    "suggestion": "Add view/pure modifiers where appropriate",
                    "gas_savings": "Free call gas for view functions"
                }
            }
        }
    
    def _load_security_patterns(self) -> Dict[str, Any]:
        """Load security vulnerability patterns"""
        return {
            "reentrancy": {
                "pattern": r"call\s*\(\s*value\s*\([^)]*\)",
                "severity": "high",
                "description": "Potential reentrancy vulnerability",
                "suggestion": "Use Checks-Effects-Interactions pattern or ReentrancyGuard"
            },
            "arithmetic_overflow": {
                "pattern": r"(\w+)\s*[\+\-\*\/]\=\s*(\w+)",
                "severity": "medium",
                "description": "Potential arithmetic overflow",
                "suggestion": "Use SafeMath or Solidity 0.8+ checked arithmetic"
            },
            "unchecked_return": {
                "pattern": r"(call|delegatecall|staticcall)\s*\(",
                "severity": "medium",
                "description": "Unchecked external call return value",
                "suggestion": "Check return values or use transfer/send for ETH"
            }
        }
    
    async def analyze_compatibility(self, repository_analysis: Any, source_chain: str) -> Dict[str, Any]:
        """Analyze repository for compatibility issues"""
        issues = []
        optimizations = []
        security_concerns = []
        
        # Analyze each contract
        for contract in repository_analysis.contracts:
            contract_issues = await self._analyze_contract_compatibility(contract, source_chain)
            issues.extend(contract_issues)
            
            contract_optimizations = await self._find_optimization_opportunities(contract)
            optimizations.extend(contract_optimizations)
            
            contract_security = await self._find_security_issues(contract)
            security_concerns.extend(contract_security)
        
        # Calculate migration complexity
        complexity_score = self._calculate_migration_complexity(
            issues, optimizations, security_concerns
        )
        
        return {
            "compatibility_issues": [asdict(issue) for issue in issues],
            "optimization_opportunities": [asdict(opt) for opt in optimizations],
            "security_concerns": [asdict(security) for security in security_concerns],
            "migration_complexity": complexity_score,
            "summary": {
                "total_issues": len(issues),
                "critical_issues": len([i for i in issues if i.severity == "critical"]),
                "high_issues": len([i for i in issues if i.severity == "high"]),
                "optimization_count": len(optimizations),
                "security_concerns_count": len(security_concerns)
            }
        }
    
    async def _analyze_contract_compatibility(self, contract: Any, source_chain: str) -> List[CompatibilityIssue]:
        """Analyze single contract for compatibility issues"""
        issues = []
        source_code = contract.source_code
        
        # Check EVM opcode compatibility
        for opcode, pattern_info in self.compatibility_patterns["evm_opcodes"].items():
            if opcode.lower() in source_code.lower():
                issues.append(CompatibilityIssue(
                    issue_type="evm_opcode",
                    severity=pattern_info["severity"],
                    location=f"{contract.name}:{contract.file_path}",
                    description=pattern_info["description"],
                    suggestion=pattern_info["suggestion"],
                    affected_functions=self._find_affected_functions(source_code, opcode)
                ))
        
        # Check block property usage
        for prop, pattern_info in self.compatibility_patterns["block_properties"].items():
            if prop in source_code:
                issues.append(CompatibilityIssue(
                    issue_type="block_property",
                    severity=pattern_info["severity"],
                    location=f"{contract.name}:{contract.file_path}",
                    description=pattern_info["description"],
                    suggestion=pattern_info["suggestion"],
                    affected_functions=self._find_affected_functions(source_code, prop)
                ))
        
        # Check precompile usage
        for precompile, pattern_info in self.compatibility_patterns["precompiles"].items():
            if precompile.lower() in source_code.lower():
                issues.append(CompatibilityIssue(
                    issue_type="precompile",
                    severity=pattern_info["severity"],
                    location=f"{contract.name}:{contract.file_path}",
                    description=pattern_info["description"],
                    suggestion=pattern_info["suggestion"],
                    affected_functions=self._find_affected_functions(source_code, precompile)
                ))
        
        return issues
    
    async def _find_optimization_opportunities(self, contract: Any) -> List[OptimizationOpportunity]:
        """Find gas optimization opportunities in contract"""
        optimizations = []
        source_code = contract.source_code
        
        for category, patterns in self.optimization_patterns.items():
            for pattern_name, pattern_info in patterns.items():
                matches = re.finditer(pattern_info["pattern"], source_code, re.DOTALL)
                
                for match in matches:
                    optimizations.append(OptimizationOpportunity(
                        pattern=pattern_name,
                        location=f"{contract.name}:{contract.file_path}",
                        current_implementation=match.group(0)[:100] + "...",
                        suggested_implementation=pattern_info["suggestion"],
                        estimated_gas_savings=pattern_info["gas_savings"],
                        complexity="simple"  # Simplified for now
                    ))
        
        return optimizations
    
    async def _find_security_issues(self, contract: Any) -> List[CompatibilityIssue]:
        """Find security vulnerabilities in contract"""
        security_issues = []
        source_code = contract.source_code
        
        for issue_name, pattern_info in self.security_patterns.items():
            matches = re.finditer(pattern_info["pattern"], source_code)
            
            for match in matches:
                security_issues.append(CompatibilityIssue(
                    issue_type="security",
                    severity=pattern_info["severity"],
                    location=f"{contract.name}:{contract.file_path}",
                    description=pattern_info["description"],
                    suggestion=pattern_info["suggestion"],
                    affected_functions=[]  # Would need more sophisticated parsing
                ))
        
        return security_issues
    
    def _find_affected_functions(self, source_code: str, pattern: str) -> List[str]:
        """Find functions affected by a compatibility issue"""
        functions = []
        # Simple regex to find function names containing the pattern
        escaped_pattern = re.escape(pattern)
        function_pattern = rf"function\s+(\w+)[^{{]*{escaped_pattern}"
        matches = re.finditer(function_pattern, source_code)
        
        for match in matches:
            functions.append(match.group(1))
        
        return functions if functions else ["Unknown"]
    
    def _calculate_migration_complexity(self, issues: List, optimizations: List, security: List) -> float:
        """Calculate overall migration complexity score (0-10)"""
        # Weighted scoring
        critical_count = len([i for i in issues if i.severity == "critical"])
        high_count = len([i for i in issues if i.severity == "high"])
        medium_count = len([i for i in issues if i.severity == "medium"])
        
        # Base complexity from issues
        complexity = (critical_count * 3.0 + 
                     high_count * 2.0 + 
                     medium_count * 1.0 +
                     len(optimizations) * 0.1 +
                     len(security) * 0.5)
        
        # Normalize to 0-10 scale
        return min(complexity, 10.0)