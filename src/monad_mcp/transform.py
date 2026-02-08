from typing import Dict, List


class Transformer:
    def transform_file(self, path: str, rules: List[Dict[str, str]]) -> Dict[str, str]:
        result: Dict[str, str] = {"path": path, "status": "analyzed"}
        result["rules_applied"] = ",".join(r["rule"] for r in rules) if rules else ""
        result["diff"] = ""
        return result
