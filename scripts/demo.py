import sys
import json
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))
from monad_mcp import MigrationPipeline, MCPServer


def run_pipeline(path: str) -> None:
    pipeline = MigrationPipeline()
    result = pipeline.run(path)
    print(json.dumps(result, indent=2))


def run_server() -> None:
    server = MCPServer()
    server.start()


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 0:
        run_pipeline(str(Path.cwd()))
    elif args[0] == "serve":
        run_server()
    else:
        run_pipeline(args[0])
