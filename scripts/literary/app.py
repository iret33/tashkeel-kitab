"""Local Arabic writing tool. Run from the extracted bundle."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from diacritize import HERE, load_model, render


class Handler(BaseHTTPRequestHandler):
    def reply(self, data, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.reply((HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/kitab.woff2":
            self.reply((HERE / "Kitab-Regular.woff2").read_bytes(), "font/woff2")
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path not in ("/mark", "/base") or self.headers.get("Origin") != "http://127.0.0.1:8765":
            return self.send_error(403)
        size = int(self.headers.get("Content-Length", 0))
        if not 0 < size <= 48000:
            return self.send_error(413)
        text = self.rfile.read(size).decode("utf8")
        phrases = lexicon if self.path == "/mark" else {}
        result = "".join(render(model, phrases, line) for line in text.splitlines(True))
        self.reply(result.encode("utf8"), "text/plain; charset=utf-8")


if __name__ == "__main__":
    model = load_model(HERE / "shakkelha.onnx")
    lexicon = json.loads((HERE / "literary.json").read_text(encoding="utf8"))
    with HTTPServer(("127.0.0.1", 8765), Handler) as server:
        print("Open http://127.0.0.1:8765", flush=True)
        server.serve_forever()
