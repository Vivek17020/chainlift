import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any, Dict, Optional
from .pipeline import MigrationPipeline


class _RequestHandler(BaseHTTPRequestHandler):
    pipeline: Optional[MigrationPipeline] = None

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8") if length > 0 else ""
        data = json.loads(body) if body else {}
        if self.path == "/analyze":
            repo_path = data.get("repo_path")
            result = self.pipeline.run(repo_path) if self.pipeline else {}
            payload = json.dumps(result).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return
        self.send_response(404)
        self.end_headers()


class MCPServer:
    def __init__(self, host: str = "127.0.0.1", port: int = 8080) -> None:
        self.host = host
        self.port = port
        self.pipeline = MigrationPipeline()

    def start(self) -> None:
        handler = _RequestHandler
        handler.pipeline = self.pipeline
        server = HTTPServer((self.host, self.port), handler)
        server.serve_forever()
