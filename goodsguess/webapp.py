import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .quiz import QuizService


class GoodsGuessRequestHandler(BaseHTTPRequestHandler):
    quiz_service = None
    static_dir = None

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/":
            self._serve_file("index.html", "text/html; charset=utf-8")
            return

        if path == "/api/health":
            self._send_json({"ok": True})
            return

        if path == "/api/config":
            self._send_json({"default_quiz_mode": self.quiz_service.default_mode})
            return

        if path.startswith("/api/quizzes/"):
            quiz_id = self._extract_quiz_id(path)
            if not quiz_id:
                self._send_json({"error": "Not Found"}, status=404)
                return

            try:
                query = parse_qs(parsed.query)
                hint_level = query.get("hint_level")
                payload = self.quiz_service.get_quiz(
                    quiz_id=quiz_id,
                    hint_level=int(hint_level[0]) if hint_level else None,
                )
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=400)
                return

            self._send_json(payload)
            return

        self._send_json({"error": "Not Found"}, status=404)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            payload = self._read_json_body()
        except ValueError as exc:
            self._send_json({"error": str(exc)}, status=400)
            return

        if path == "/api/quizzes":
            try:
                result = self.quiz_service.create_quiz(
                    question_count=int(payload.get("question_count", 5)),
                    hint_level=int(payload.get("hint_level", 0)),
                    mode=payload.get("mode"),
                )
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=400)
                return

            self._send_json(
                result,
                status=201,
                headers={"Location": f"/api/quizzes/{result['id']}"},
            )
            return

        if path.startswith("/api/quizzes/") and path.endswith("/submissions"):
            quiz_id = self._extract_quiz_id(path, suffix="/submissions")
            if not quiz_id:
                self._send_json({"error": "Not Found"}, status=404)
                return

            try:
                result = self.quiz_service.grade_quiz(
                    quiz_id=quiz_id,
                    answers=payload.get("answers", []),
                )
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=400)
                return

            self._send_json(result)
            return

        self._send_json({"error": "Not Found"}, status=404)

    def log_message(self, format, *args):
        return

    def _extract_quiz_id(self, path, suffix=""):
        if suffix and not path.endswith(suffix):
            return None

        resource_path = path[: -len(suffix)] if suffix else path
        parts = resource_path.strip("/").split("/")
        if len(parts) != 3 or parts[:2] != ["api", "quizzes"]:
            return None
        return parts[2]

    def _read_json_body(self):
        content_length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(content_length)
        if not body:
            return {}

        try:
            return json.loads(body.decode("utf-8"))
        except Exception as exc:
            raise ValueError("Invalid JSON body") from exc

    def _serve_file(self, filename, content_type):
        file_path = self.static_dir / filename
        if not file_path.exists():
            self._send_json({"error": "Static file not found"}, status=404)
            return

        content = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _send_json(self, payload, status=200, headers=None):
        content = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        if headers:
            for key, value in headers.items():
                self.send_header(key, value)
        self.end_headers()
        self.wfile.write(content)


def run_server(
    host="127.0.0.1",
    port=8000,
    data_file="data.json",
    quiz_mode="home",
    open_browser=True,
):
    static_dir = Path(__file__).resolve().parent / "static"
    quiz_service = QuizService(latest_data_file=data_file, default_mode=quiz_mode)

    GoodsGuessRequestHandler.quiz_service = quiz_service
    GoodsGuessRequestHandler.static_dir = static_dir

    server = ThreadingHTTPServer((host, port), GoodsGuessRequestHandler)
    url = f"http://{host}:{port}/"
    print(f"GoodsGuess quiz server running at {url}")

    if open_browser:
        webbrowser.open(url)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()
