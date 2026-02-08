"""
Monad Migration MCP Server
AI-powered blockchain migration service using Anthropic's Model Context Protocol
"""

import asyncio
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from src.utils.claude_client import ClaudeClient
from src.analyzer.repository_parser import RepositoryParser
from src.analyzer.pattern_detector import PatternDetector
from src.transformer.transformation_engine import TransformationEngine
from src.validator.validation_framework import ValidationFramework

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MonadMigrationServer:
    def __init__(self):
        self.server = Server("monad-migration-mcp")
        self.claude_client = ClaudeClient()
        self.repo_parser = RepositoryParser()
        self.pattern_detector = PatternDetector()
        self.transformer = TransformationEngine(self.claude_client)
        self.validator = ValidationFramework()
        
        self._register_tools()
        
    def _register_tools(self):
        """Register all MCP tools for blockchain migration"""
        
        @self.server.call_tool
        async def analyze_repository(arguments: Dict[str, Any]) -> List[TextContent]:
            """Analyze a smart contract repository for migration compatibility"""
            try:
                repo_path = arguments.get("repository_path")
                source_chain = arguments.get("source_chain", "ethereum")
                
                if not repo_path:
                    return [TextContent(type="text", text="Error: repository_path is required")]
                
                # Parse repository
                parsed_data = await self.repo_parser.parse_repository(repo_path)
                
                # Detect patterns and compatibility issues
                analysis = await self.pattern_detector.analyze_compatibility(
                    parsed_data, source_chain
                )
                
                return [TextContent(type="text", text=json.dumps(analysis, indent=2))]
                
            except Exception as e:
                logger.error(f"Repository analysis failed: {e}")
                return [TextContent(type="text", text=f"Error: {str(e)}")]
        
        @self.server.call_tool
        async def generate_migration_plan(arguments: Dict[str, Any]) -> List[TextContent]:
            """Generate detailed migration plan with steps and timeline"""
            try:
                repo_path = arguments.get("repository_path")
                source_chain = arguments.get("source_chain", "ethereum")
                target_chain = arguments.get("target_chain", "monad")
                
                if not repo_path:
                    return [TextContent(type="text", text="Error: repository_path is required")]
                
                # Generate comprehensive migration plan
                plan = await self.transformer.generate_migration_plan(
                    repo_path, source_chain, target_chain
                )
                
                return [TextContent(type="text", text=json.dumps(plan, indent=2))]
                
            except Exception as e:
                logger.error(f"Migration plan generation failed: {e}")
                return [TextContent(type="text", text=f"Error: {str(e)}")]
        
        @self.server.call_tool
        async def transform_contracts(arguments: Dict[str, Any]) -> List[TextContent]:
            """Apply code transformations for Monad compatibility"""
            try:
                repo_path = arguments.get("repository_path")
                transformations = arguments.get("transformations", [])
                
                if not repo_path:
                    return [TextContent(type="text", text="Error: repository_path is required")]
                
                # Apply transformations
                result = await self.transformer.apply_transformations(
                    repo_path, transformations
                )
                
                return [TextContent(type="text", text=json.dumps(result, indent=2))]
                
            except Exception as e:
                logger.error(f"Contract transformation failed: {e}")
                return [TextContent(type="text", text=f"Error: {str(e)}")]
        
        @self.server.call_tool
        async def validate_migration(arguments: Dict[str, Any]) -> List[TextContent]:
            """Validate transformed contracts on Monad testnet"""
            try:
                transformed_path = arguments.get("transformed_path")
                original_path = arguments.get("original_path")
                
                if not transformed_path:
                    return [TextContent(type="text", text="Error: transformed_path is required")]
                
                # Validate on testnet
                validation_result = await self.validator.validate_contracts(
                    transformed_path, original_path
                )
                
                return [TextContent(type="text", text=json.dumps(validation_result, indent=2))]
                
            except Exception as e:
                logger.error(f"Migration validation failed: {e}")
                return [TextContent(type="text", text=f"Error: {str(e)}")]
        
        @self.server.call_tool
        async def explain_changes(arguments: Dict[str, Any]) -> List[TextContent]:
            """Provide detailed explanations for all transformations"""
            try:
                changes = arguments.get("changes", [])
                original_code = arguments.get("original_code", "")
                transformed_code = arguments.get("transformed_code", "")
                
                # Generate detailed explanations
                explanations = await self.claude_client.explain_transformations(
                    changes, original_code, transformed_code
                )
                
                return [TextContent(type="text", text=json.dumps(explanations, indent=2))]
                
            except Exception as e:
                logger.error(f"Change explanation failed: {e}")
                return [TextContent(type="text", text=f"Error: {str(e)}")]
    
    async def run(self):
        """Run the MCP server"""
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(read_stream, write_stream, self.server)

async def main():
    """Main entry point"""
    server = MonadMigrationServer()
    await server.run()

if __name__ == "__main__":
    asyncio.run(main())