"""
Transformation Engine for Smart Contract Migration
Applies code transformations and manages the migration process
"""

import os
import json
import asyncio
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
import logging

from src.utils.claude_client import ClaudeClient

logger = logging.getLogger(__name__)

@dataclass
class Transformation:
    """Represents a single code transformation"""
    id: str
    type: str  # function_signature, gas_optimization, security_fix, compatibility
    file_path: str
    original_code: str
    transformed_code: str
    rationale: str
    complexity: str  # simple, moderate, complex
    status: str = "pending"  # pending, applied, failed

@dataclass
class MigrationStep:
    """Represents a step in the migration process"""
    id: str
    name: str
    description: str
    transformations: List[Transformation]
    dependencies: List[str]
    status: str = "pending"  # pending, in_progress, completed, failed

class TransformationEngine:
    def __init__(self, claude_client: ClaudeClient):
        self.claude_client = claude_client
        self.transformation_rules = self._load_transformation_rules()
    
    def _load_transformation_rules(self) -> Dict[str, Any]:
        """Load transformation rules for different blockchain patterns"""
        return {
            "monad_compatibility": {
                "selfdestruct_replacement": {
                    "pattern": "selfdestruct\\(",
                    "replacement": "// TODO: Replace with Monad-compatible termination pattern",
                    "rationale": "SELFDESTRUCT behavior differs on Monad"
                },
                "block_difficulty_removal": {
                    "pattern": "block\\.difficulty",
                    "replacement": "// TODO: Replace with chain-specific randomness",
                    "rationale": "block.difficulty not available on all chains"
                }
            },
            "gas_optimizations": {
                "array_length_caching": {
                    "pattern": "for\\s*\\(.*?;\\s*i\\s*<\\s*(\\w+)\\.length\\s*;",
                    "replacement": "uint256 length = \\1.length; for (...; i < length; ",
                    "rationale": "Cache array length to save gas"
                },
                "storage_batching": {
                    "pattern": "sload\\(.*?\\).*?sstore\\(.*?\\)",
                    "replacement": "// TODO: Batch storage operations",
                    "rationale": "Reduce storage operation costs"
                }
            }
        }
    
    async def generate_migration_plan(self, repo_path: str, source_chain: str, target_chain: str) -> Dict[str, Any]:
        """Generate comprehensive migration plan"""
        # Analyze repository first
        from analyzer.repository_parser import RepositoryParser
        parser = RepositoryParser()
        repo_analysis = await parser.parse_repository(repo_path)
        
        # Get AI-powered plan
        ai_plan = await self.claude_client.generate_migration_plan(
            {
                "repository": asdict(repo_analysis),
                "source_chain": source_chain,
                "target_chain": target_chain
            },
            source_chain,
            target_chain
        )
        
        # Create structured plan
        steps = await self._create_migration_steps(repo_analysis, ai_plan)
        
        return {
            "plan_id": f"migration_{int(asyncio.get_event_loop().time())}",
            "source_chain": source_chain,
            "target_chain": target_chain,
            "repository_path": repo_path,
            "steps": [asdict(step) for step in steps],
            "estimated_duration": self._estimate_duration(steps),
            "risk_assessment": ai_plan.get("risk_assessment", {}),
            "success_criteria": ai_plan.get("success_criteria", [])
        }
    
    async def _create_migration_steps(self, repo_analysis: Any, ai_plan: Dict) -> List[MigrationStep]:
        """Create migration steps from AI plan"""
        steps = []
        
        # Phase 1: Analysis and Preparation
        steps.append(MigrationStep(
            id="phase_1",
            name="Repository Analysis",
            description="Analyze codebase structure and dependencies",
            transformations=[],
            dependencies=[]
        ))
        
        # Phase 2: Compatibility Fixes
        compatibility_transformations = await self._generate_compatibility_transformations(repo_analysis)
        steps.append(MigrationStep(
            id="phase_2",
            name="Compatibility Fixes",
            description="Apply blockchain compatibility transformations",
            transformations=compatibility_transformations,
            dependencies=["phase_1"]
        ))
        
        # Phase 3: Gas Optimizations
        optimization_transformations = await self._generate_optimization_transformations(repo_analysis)
        steps.append(MigrationStep(
            id="phase_3",
            name="Gas Optimizations",
            description="Apply gas optimization improvements",
            transformations=optimization_transformations,
            dependencies=["phase_2"]
        ))
        
        # Phase 4: Security Enhancements
        security_transformations = await self._generate_security_transformations(repo_analysis)
        steps.append(MigrationStep(
            id="phase_4",
            name="Security Enhancements",
            description="Apply security improvements",
            transformations=security_transformations,
            dependencies=["phase_3"]
        ))
        
        return steps
    
    async def _generate_compatibility_transformations(self, repo_analysis: Any) -> List[Transformation]:
        """Generate compatibility transformation suggestions"""
        transformations = []
        
        for contract in repo_analysis.contracts:
            # Get AI suggestions for this contract
            ai_suggestions = await self.claude_client.suggest_transformations(
                contract.source_code, "monad"
            )
            
            for i, suggestion in enumerate(ai_suggestions):
                transformation = Transformation(
                    id=f"compat_{contract.name}_{i}",
                    type=suggestion.get("type", "compatibility_update"),
                    file_path=contract.file_path,
                    original_code=suggestion.get("original", ""),
                    transformed_code=suggestion.get("transformed", ""),
                    rationale=suggestion.get("rationale", ""),
                    complexity=suggestion.get("complexity", "moderate")
                )
                transformations.append(transformation)
        
        return transformations
    
    async def _generate_optimization_transformations(self, repo_analysis: Any) -> List[Transformation]:
        """Generate gas optimization transformations"""
        transformations = []
        
        for contract in repo_analysis.contracts:
            # Apply rule-based optimizations
            for category, rules in self.transformation_rules.get("gas_optimizations", {}).items():
                for rule_name, rule in rules.items():
                    import re
                    matches = re.finditer(rule["pattern"], contract.source_code)
                    
                    for j, match in enumerate(matches):
                        transformation = Transformation(
                            id=f"opt_{contract.name}_{rule_name}_{j}",
                            type="gas_optimization",
                            file_path=contract.file_path,
                            original_code=match.group(0),
                            transformed_code=rule["replacement"],
                            rationale=rule["rationale"],
                            complexity="simple"
                        )
                        transformations.append(transformation)
        
        return transformations
    
    async def _generate_security_transformations(self, repo_analysis: Any) -> List[Transformation]:
        """Generate security enhancement transformations"""
        transformations = []
        
        # This would integrate with security analysis tools
        # For now, placeholder for security transformations
        for contract in repo_analysis.contracts:
            # Example: Add reentrancy guards
            if "call(" in contract.source_code and "ReentrancyGuard" not in contract.source_code:
                transformation = Transformation(
                    id=f"security_{contract.name}_reentrancy",
                    type="security_fix",
                    file_path=contract.file_path,
                    original_code="",
                    transformed_code="// TODO: Add ReentrancyGuard inheritance",
                    rationale="Add protection against reentrancy attacks",
                    complexity="moderate"
                )
                transformations.append(transformation)
        
        return transformations
    
    async def apply_transformations(self, repo_path: str, transformations: List[Dict]) -> Dict[str, Any]:
        """Apply specified transformations to the codebase"""
        results = {
            "applied": 0,
            "failed": 0,
            "transformed_files": [],
            "errors": []
        }
        
        # Create backup
        backup_path = await self._create_backup(repo_path)
        
        try:
            for transform_data in transformations:
                try:
                    result = await self._apply_single_transformation(transform_data)
                    if result["success"]:
                        results["applied"] += 1
                        results["transformed_files"].append(result["file_path"])
                    else:
                        results["failed"] += 1
                        results["errors"].append(result["error"])
                except Exception as e:
                    results["failed"] += 1
                    results["errors"].append(f"Transformation failed: {str(e)}")
        
        except Exception as e:
            # Restore from backup on critical failure
            await self._restore_backup(repo_path, backup_path)
            results["errors"].append(f"Critical error, restored from backup: {str(e)}")
        
        return results
    
    async def _apply_single_transformation(self, transform_data: Dict) -> Dict[str, Any]:
        """Apply a single transformation"""
        try:
            file_path = transform_data["file_path"]
            original_code = transform_data["original_code"]
            new_code = transform_data["transformed_code"]
            
            # Read file
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Apply transformation
            if original_code in content:
                content = content.replace(original_code, new_code)
            else:
                # Try fuzzy matching for minor variations
                content = await self._fuzzy_replace(content, original_code, new_code)
            
            # Write back
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return {
                "success": True,
                "file_path": file_path,
                "transformation_id": transform_data.get("id", "unknown")
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "file_path": transform_data.get("file_path", "unknown")
            }
    
    async def _fuzzy_replace(self, content: str, original: str, replacement: str) -> str:
        """Attempt fuzzy matching for code replacement"""
        # Simple whitespace normalization
        import re
        normalized_original = re.sub(r'\s+', ' ', original.strip())
        normalized_content = re.sub(r'\s+', ' ', content)
        
        if normalized_original in normalized_content:
            # Find and replace with original formatting preserved
            start_idx = normalized_content.find(normalized_original)
            # This is a simplified approach - real implementation would be more sophisticated
            return content.replace(original, replacement)
        
        return content  # Return unchanged if no match
    
    async def _create_backup(self, repo_path: str) -> str:
        """Create backup of repository"""
        import shutil
        from datetime import datetime
        
        backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        backup_path = Path(repo_path).parent / backup_name
        
        shutil.copytree(repo_path, backup_path)
        return str(backup_path)
    
    async def _restore_backup(self, repo_path: str, backup_path: str):
        """Restore repository from backup"""
        import shutil
        
        # Remove current repo
        shutil.rmtree(repo_path)
        # Restore from backup
        shutil.copytree(backup_path, repo_path)
    
    def _estimate_duration(self, steps: List[MigrationStep]) -> str:
        """Estimate migration duration"""
        # Simple estimation based on complexity
        total_transformations = sum(len(step.transformations) for step in steps)
        
        if total_transformations == 0:
            return "1-2 hours"
        elif total_transformations < 10:
            return "2-4 hours"
        elif total_transformations < 50:
            return "1-3 days"
        else:
            return "1-2 weeks"