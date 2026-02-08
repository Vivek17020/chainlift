import os
from typing import List, Dict


class RepositoryIngestion:
    def ingest(self, path: str) -> List[Dict[str, str]]:
        files: List[Dict[str, str]] = []
        for root, _, filenames in os.walk(path):
            for name in filenames:
                full = os.path.join(root, name)
                files.append({"path": full, "name": name})
        return files
