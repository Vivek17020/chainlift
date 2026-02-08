"""
Repository Parser for Smart Contract Analysis
Parses Solidity projects and builds dependency graphs
"""

import os
import json
import asyncio
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
import logging

import pygments
from pygments.lexers import SolidityLexer
from pygments.token import Token

logger = logging.getLogger(__name__)

@dataclass
class ContractInfo:
    """Information about a parsed contract"""
    name: str
    file_path: str
    source_code: str
    imports: List[str]
    dependencies: List[str]
    functions: List[Dict[str, Any]]
    state_variables: List[Dict[str, Any]]
    inheritance: List[str]
    compiler_version: str
    contract_type: str  # contract, interface, library

@dataclass
class RepositoryAnalysis:
    """Complete repository analysis result"""
    contracts: List[ContractInfo]
    dependency_graph: Dict[str, List[str]]
    external_libraries: List[str]
    compiler_versions: List[str]
    total_lines: int
    complexity_score: float

class RepositoryParser:
    def __init__(self):
        self.lexer = SolidityLexer()
        self.supported_extensions = {'.sol', '.solidity'}
    
    async def parse_repository(self, repo_path: str) -> RepositoryAnalysis:
        """Parse entire repository and return analysis"""
        repo_path = Path(repo_path)
        if not repo_path.exists():
            raise ValueError(f"Repository path does not exist: {repo_path}")
        
        # Find all Solidity files
        solidity_files = self._find_solidity_files(repo_path)
        logger.info(f"Found {len(solidity_files)} Solidity files")
        
        # Parse all contracts
        contracts = await self._parse_contracts(solidity_files)
        
        # Build dependency graph
        dependency_graph = self._build_dependency_graph(contracts)
        
        # Analyze external libraries
        external_libraries = self._find_external_libraries(contracts)
        
        # Get compiler versions
        compiler_versions = list(set(c.compiler_version for c in contracts if c.compiler_version))
        
        # Calculate metrics
        total_lines = sum(len(c.source_code.splitlines()) for c in contracts)
        complexity_score = self._calculate_complexity(contracts)
        
        return RepositoryAnalysis(
            contracts=contracts,
            dependency_graph=dependency_graph,
            external_libraries=external_libraries,
            compiler_versions=compiler_versions,
            total_lines=total_lines,
            complexity_score=complexity_score
        )
    
    def _find_solidity_files(self, repo_path: Path) -> List[Path]:
        """Find all Solidity files in repository"""
        solidity_files = []
        for root, dirs, files in os.walk(repo_path):
            # Skip common build directories
            dirs[:] = [d for d in dirs if d not in {'node_modules', 'build', 'artifacts', '.git'}]
            
            for file in files:
                if Path(file).suffix.lower() in self.supported_extensions:
                    solidity_files.append(Path(root) / file)
        
        return solidity_files
    
    async def _parse_contracts(self, files: List[Path]) -> List[ContractInfo]:
        """Parse all Solidity files into contract information"""
        contracts = []
        
        for file_path in files:
            try:
                contract_info = await self._parse_single_file(file_path)
                if contract_info:
                    contracts.extend(contract_info)
            except Exception as e:
                logger.warning(f"Failed to parse {file_path}: {e}")
                continue
        
        return contracts
    
    async def _parse_single_file(self, file_path: Path) -> List[ContractInfo]:
        """Parse a single Solidity file"""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            source_code = f.read()
        
        # Tokenize the code
        tokens = list(pygments.lex(source_code, self.lexer))
        
        contracts = []
        current_contract = None
        in_contract = False
        brace_count = 0
        
        i = 0
        while i < len(tokens):
            token_type, token_value = tokens[i]
            
            # Look for contract declarations
            if (token_type == Token.Keyword and 
                token_value in ['contract', 'interface', 'library']):
                
                # Get contract name
                if i + 1 < len(tokens) and tokens[i + 1][0] == Token.Name:
                    contract_name = tokens[i + 1][1]
                    contract_type = token_value
                    
                    current_contract = ContractInfo(
                        name=contract_name,
                        file_path=str(file_path),
                        source_code=source_code,
                        imports=[],
                        dependencies=[],
                        functions=[],
                        state_variables=[],
                        inheritance=[],
                        compiler_version="",
                        contract_type=contract_type
                    )
                    
                    # Parse inheritance
                    await self._parse_inheritance(tokens, i, current_contract)
                    in_contract = True
                    brace_count = 0
            
            # Track brace depth to know when contract ends
            elif in_contract and token_type == Token.Punctuation:
                if token_value == '{':
                    brace_count += 1
                elif token_value == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        in_contract = False
                        if current_contract:
                            contracts.append(current_contract)
                            current_contract = None
            
            # Parse imports
            elif token_type == Token.Keyword and token_value == 'import':
                await self._parse_import(tokens, i, current_contract or contracts[-1] if contracts else None)
            
            # Parse pragma
            elif token_type == Token.Keyword and token_value == 'pragma':
                await self._parse_pragma(tokens, i, current_contract or contracts[-1] if contracts else None)
            
            i += 1
        
        return contracts
    
    async def _parse_inheritance(self, tokens: List, start_index: int, contract: ContractInfo):
        """Parse contract inheritance"""
        i = start_index + 2  # Skip contract name
        while i < len(tokens):
            token_type, token_value = tokens[i]
            
            if token_type == Token.Name:
                contract.inheritance.append(token_value)
            elif token_type == Token.Punctuation and token_value == '{':
                break
            elif token_type == Token.Keyword and token_value == 'is':
                pass  # Skip the 'is' keyword
            else:
                break
            i += 1
    
    async def _parse_import(self, tokens: List, start_index: int, contract: ContractInfo):
        """Parse import statements"""
        if not contract:
            return
            
        i = start_index
        import_path = ""
        
        # Look for string literal import
        while i < len(tokens):
            token_type, token_value = tokens[i]
            if token_type == Token.Literal.String:
                import_path = token_value.strip('"\'')
                break
            i += 1
        
        if import_path:
            contract.imports.append(import_path)
            # Extract contract names from imports if possible
            if '/' in import_path:
                contract_name = import_path.split('/')[-1].split('.')[0]
                contract.dependencies.append(contract_name)
    
    async def _parse_pragma(self, tokens: List, start_index: int, contract: ContractInfo):
        """Parse pragma statements"""
        if not contract:
            return
            
        i = start_index
        # Look for version pragma
        while i < len(tokens) - 1:
            if (tokens[i][1] == 'solidity' and 
                tokens[i + 1][0] == Token.Literal.String):
                contract.compiler_version = tokens[i + 1][1].strip('"\'')
                break
            i += 1
    
    def _build_dependency_graph(self, contracts: List[ContractInfo]) -> Dict[str, List[str]]:
        """Build dependency graph between contracts"""
        graph = {}
        
        for contract in contracts:
            graph[contract.name] = []
            
            # Add inheritance dependencies
            graph[contract.name].extend(contract.inheritance)
            
            # Add import dependencies
            for dep in contract.dependencies:
                if dep not in graph[contract.name]:
                    graph[contract.name].append(dep)
        
        return graph
    
    def _find_external_libraries(self, contracts: List[ContractInfo]) -> List[str]:
        """Find external library dependencies"""
        external_libs = set()
        
        for contract in contracts:
            for imp in contract.imports:
                if imp.startswith('https://') or imp.startswith('http://'):
                    external_libs.add(imp)
                elif imp.startswith('@') or 'node_modules' in imp:
                    external_libs.add(imp)
        
        return list(external_libs)
    
    def _calculate_complexity(self, contracts: List[ContractInfo]) -> float:
        """Calculate repository complexity score"""
        total_functions = sum(len(c.functions) for c in contracts)
        total_lines = sum(len(c.source_code.splitlines()) for c in contracts)
        total_contracts = len(contracts)
        
        # Simple complexity formula
        if total_lines == 0:
            return 0.0
            
        complexity = (total_functions * 0.3 + 
                     total_contracts * 0.4 + 
                     (total_lines / 1000) * 0.3)
        
        return min(complexity, 10.0)  # Cap at 10.0