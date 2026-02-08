"""
Claude API Client for Blockchain Code Analysis
Handles AI-powered code understanding and transformation suggestions
"""

import json
import os
import asyncio
from typing import List, Dict, Any, Optional
from pathlib import Path

import anthropic
from anthropic import AsyncAnthropic
import logging

logger = logging.getLogger(__name__)

class ClaudeClient:
    def __init__(self):
        """Initialize Claude client with configuration"""
        # Load configuration
        config_path = Path(__file__).parent.parent.parent / "config" / "claude_config.json"
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        # Initialize client
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable is required")
        
        self.client = AsyncAnthropic(api_key=api_key)
        self.model = self.config["api"]["model"]
        self.max_tokens = self.config["api"]["max_tokens"]
        self.temperature = self.config["api"]["temperature"]
        self.system_prompt = self.config["context"]["system_prompt"]
        
        # Rate limiting
        self.rate_limit = self.config["rate_limiting"]["requests_per_minute"]
        self.requests_made = 0
        self.last_reset = asyncio.get_event_loop().time()
    
    async def _rate_limit_check(self):
        """Implement rate limiting"""
        current_time = asyncio.get_event_loop().time()
        if current_time - self.last_reset > 60:
            self.requests_made = 0
            self.last_reset = current_time
        
        if self.requests_made >= self.rate_limit:
            sleep_time = 60 - (current_time - self.last_reset)
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)
                self.requests_made = 0
                self.last_reset = asyncio.get_event_loop().time()
        
        self.requests_made += 1
    
    async def analyze_code(self, code: str, context: str = "") -> Dict[str, Any]:
        """Analyze smart contract code for issues and optimizations"""
        await self._rate_limit_check()
        
        prompt = f"""
        {self.system_prompt}
        
        Analyze the following smart contract code for:
        1. Blockchain compatibility issues
        2. Gas optimization opportunities
        3. Security vulnerabilities
        4. Monad-specific considerations
        
        Code to analyze:
        {code}
        
        Additional context:
        {context}
        
        Provide your analysis in JSON format with the following structure:
        {{
            "compatibility_issues": [{{"issue": "...", "severity": "...", "suggestion": "..."}}],
            "optimization_opportunities": [{{"opportunity": "...", "estimated_gas_savings": "..."}}],
            "security_concerns": [{{"concern": "...", "risk_level": "..."}}],
            "monad_recommendations": [{{"recommendation": "...", "rationale": "..."}}]
        }}
        """
        
        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                system=self.system_prompt,
                messages=[{"role": "user", "content": prompt}]
            )
            
            content = response.content[0].text
            # Extract JSON from response
            json_start = content.find('{')
            json_end = content.rfind('}') + 1
            if json_start != -1 and json_end != -1:
                json_content = content[json_start:json_end]
                return json.loads(json_content)
            else:
                return {"error": "Could not parse JSON response", "raw_response": content}
                
        except Exception as e:
            logger.error(f"Code analysis failed: {e}")
            return {"error": str(e)}
    
    async def suggest_transformations(self, original_code: str, target_chain: str = "monad") -> List[Dict[str, Any]]:
        """Suggest specific code transformations for migration"""
        await self._rate_limit_check()
        
        prompt = f"""
        Suggest specific code transformations to migrate this smart contract to {target_chain}.
        
        Original code:
        {original_code}
        
        Provide transformations in JSON format:
        [
            {{
                "type": "function_signature_change|gas_optimization|security_fix|compatibility_update",
                "original": "...",
                "transformed": "...",
                "rationale": "...",
                "complexity": "low|medium|high"
            }}
        ]
        """
        
        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{"role": "user", "content": prompt}]
            )
            
            content = response.content[0].text
            json_start = content.find('[')
            json_end = content.rfind(']') + 1
            if json_start != -1 and json_end != -1:
                json_content = content[json_start:json_end]
                return json.loads(json_content)
            else:
                return []
                
        except Exception as e:
            logger.error(f"Transformation suggestion failed: {e}")
            return []
    
    async def explain_transformations(self, changes: List[Dict], original_code: str, transformed_code: str) -> Dict[str, Any]:
        """Provide detailed explanations for code transformations"""
        await self._rate_limit_check()
        
        prompt = f"""
        Provide detailed explanations for the following code transformations:
        
        Original code:
        {original_code}
        
        Transformed code:
        {transformed_code}
        
        Changes made:
        {json.dumps(changes, indent=2)}
        
        Explain each transformation with:
        1. Technical rationale
        2. Impact on functionality
        3. Gas cost implications
        4. Security considerations
        5. Best practices followed
        
        Format as JSON:
        {{
            "summary": "...",
            "detailed_explanations": [
                {{
                    "change": "...",
                    "technical_rationale": "...",
                    "functionality_impact": "...",
                    "gas_implications": "...",
                    "security_considerations": "...",
                    "best_practices": "..."
                }}
            ]
        }}
        """
        
        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{"role": "user", "content": prompt}]
            )
            
            content = response.content[0].text
            json_start = content.find('{')
            json_end = content.rfind('}') + 1
            if json_start != -1 and json_end != -1:
                json_content = content[json_start:json_end]
                return json.loads(json_content)
            else:
                return {"error": "Could not parse JSON response"}
                
        except Exception as e:
            logger.error(f"Explanation generation failed: {e}")
            return {"error": str(e)}
    
    async def generate_migration_plan(self, repository_analysis: Dict[str, Any], source_chain: str, target_chain: str = "monad") -> Dict[str, Any]:
        """Generate comprehensive migration plan"""
        await self._rate_limit_check()
        
        prompt = f"""
        Generate a comprehensive migration plan based on this repository analysis:
        
        Repository Analysis:
        {json.dumps(repository_analysis, indent=2)}
        
        Migration: {source_chain} -> {target_chain}
        
        Create a detailed plan including:
        1. Migration phases and timeline
        2. Risk assessment
        3. Testing strategy
        4. Rollback procedures
        5. Success criteria
        
        Format as JSON:
        {{
            "phases": [
                {{
                    "name": "...",
                    "duration": "...",
                    "tasks": ["..."],
                    "dependencies": ["..."]
                }}
            ],
            "risk_assessment": {{
                "high_risk_areas": ["..."],
                "mitigation_strategies": ["..."]
            }},
            "testing_strategy": {{
                "unit_tests": ["..."],
                "integration_tests": ["..."],
                "security_audits": ["..."]
            }},
            "success_criteria": ["..."]
        }}
        """
        
        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{"role": "user", "content": prompt}]
            )
            
            content = response.content[0].text
            json_start = content.find('{')
            json_end = content.rfind('}') + 1
            if json_start != -1 and json_end != -1:
                json_content = content[json_start:json_end]
                return json.loads(json_content)
            else:
                return {"error": "Could not parse JSON response"}
                
        except Exception as e:
            logger.error(f"Migration plan generation failed: {e}")
            return {"error": str(e)}