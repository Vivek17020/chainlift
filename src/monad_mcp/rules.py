from typing import List, Dict


class TransformationRules:
    def __init__(self, patterns: List[Dict[str, str]]) -> None:
        self.patterns = patterns

    def applicable_rules(self, filename: str) -> List[Dict[str, str]]:
        rules: List[Dict[str, str]] = []
        if filename.endswith(".sol"):
            rules.append({"rule": "evm_compatibility"})
            rules.append({"rule": "gas_optimization"})
        return rules
