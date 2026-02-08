from typing import List, Dict


class KnowledgeBase:
    def __init__(self) -> None:
        self.patterns: List[Dict[str, str]] = [
            {"name": "evm_compatibility", "description": "Review EVM opcode differences for Monad"},
            {"name": "gas_optimization", "description": "Prefer batched state writes and calldata compacting"},
            {"name": "tooling", "description": "Adapt build and test tooling to Monad ecosystem"},
        ]

    def list_patterns(self) -> List[Dict[str, str]]:
        return self.patterns
