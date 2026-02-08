from typing import Any, Dict, List
from .repo_ingestion import RepositoryIngestion
from .knowledge import KnowledgeBase
from .rules import TransformationRules
from .transform import Transformer
from .explain import ExplanationGenerator


class MigrationPipeline:
    def __init__(self) -> None:
        self.ingestion = RepositoryIngestion()
        self.knowledge = KnowledgeBase()
        self.rules = TransformationRules(self.knowledge.list_patterns())
        self.transformer = Transformer()
        self.explainer = ExplanationGenerator()

    def run(self, repo_path: str) -> Dict[str, Any]:
        files = self.ingestion.ingest(repo_path)
        results: List[Dict[str, Any]] = []
        for f in files:
            r = self.rules.applicable_rules(f["name"])
            t = self.transformer.transform_file(f["path"], r)
            e = self.explainer.for_transformation(t)
            results.append({"file": f["path"], "transformation": t, "explanation": e})
        return {"repo_path": repo_path, "count": len(results), "results": results}
