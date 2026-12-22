import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from backend.link_checker import analyse

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
MAX_MESSAGE_LENGTH = 5000


class ScamDetectorHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND_DIR), **kwargs)

    def do_POST(self):
        if urlsplit(self.path).path != "/api/analyze":
            self._send_json({"error": "Not found."}, status=404)
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json({"error": "Invalid request length."}, status=400)
            return

        if content_length <= 0 or content_length > MAX_MESSAGE_LENGTH * 4 + 1000:
            self._send_json({"error": "Request must contain a message under 5000 characters."}, status=400)
            return

        try:
            payload = json.loads(self.rfile.read(content_length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json({"error": "Request body must be valid JSON."}, status=400)
            return

        if not isinstance(payload, dict) or not isinstance(payload.get("message"), str):
            self._send_json({"error": "Request must include a message string."}, status=400)
            return

        message = payload["message"].strip()
        if not message:
            self._send_json({"error": "Paste a message before checking it."}, status=400)
            return
        if len(message) > MAX_MESSAGE_LENGTH:
            self._send_json({"error": "Message must be 5000 characters or fewer."}, status=400)
            return

        self._send_json(analyse(message))

    def _send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def main():
    address = ("127.0.0.1", 8000)
    server = ThreadingHTTPServer(address, ScamDetectorHandler)
    print(f"ClearSignal is running at http://{address[0]}:{address[1]}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping ClearSignal.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()