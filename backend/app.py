import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from backend.detector import analyze


ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"
MAX_MESSAGE_LENGTH = 5000


class ClearSignalHandler(BaseHTTPRequestHandler):
    server_version = "ClearSignal/1.0"

    def do_GET(self):
        path = urlsplit(self.path).path
        requested = "/index.html" if path == "/" else path
        file_path = (FRONTEND / requested.lstrip("/")).resolve()

        if not str(file_path).startswith(str(FRONTEND.resolve())) or not file_path.is_file():
            self.send_error(404)
            return

        content_types = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "text/javascript; charset=utf-8",
            ".svg": "image/svg+xml",
        }
        body = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_types.get(file_path.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if urlsplit(self.path).path != "/api/analyze":
            self._json({"error": "Not found."}, 404)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._json({"error": "Invalid request length."}, 400)
            return

        if length <= 0 or length > MAX_MESSAGE_LENGTH * 4 + 1024:
            self._json({"error": "Request body is too large."}, 413)
            return

        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._json({"error": "Request body must be valid JSON."}, 400)
            return

        if not isinstance(payload, dict) or not isinstance(payload.get("message"), str):
            self._json({"error": "Include a message string."}, 400)
            return

        message = payload["message"].strip()
        if not message:
            self._json({"error": "Paste a message before checking it."}, 400)
            return
        if len(message) > MAX_MESSAGE_LENGTH:
            self._json({"error": "Message must be 5000 characters or fewer."}, 400)
            return

        self._json(analyze(message))

    def _json(self, payload: dict, status: int = 200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        return


def main():
    address = ("127.0.0.1", 8000)
    server = ThreadingHTTPServer(address, ClearSignalHandler)
    print(f"ClearSignal is running at http://{address[0]}:{address[1]}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
