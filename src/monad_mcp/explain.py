from typing import Dict


class ExplanationGenerator:
    def for_transformation(self, transformed: Dict[str, str]) -> Dict[str, str]:
        path = transformed.get("path", "")
        rules = transformed.get("rules_applied", "")
        rationale = "Applied " + rules + " to " + path if rules else "No rules applied"
        return {"path": path, "rationale": rationale}
