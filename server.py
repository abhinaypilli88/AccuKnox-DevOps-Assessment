import html
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class WisecowHandler(BaseHTTPRequestHandler):

    def do_GET(self):

        if self.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return

        if self.path == "/health":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")
            return

        try:
            fortune = subprocess.check_output(
                ["fortune"], text=True, timeout=5
            )

            cow = subprocess.check_output(
                ["cowsay"],
                input=fortune,
                text=True,
                timeout=5
            )

            body = (
                f"<pre>{html.escape(cow)}</pre>"
            ).encode("utf-8")

            self.send_response(200)
            self.send_header(
                "Content-Type", "text/html; charset=utf-8"
            )
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        except (subprocess.SubprocessError, OSError):
            self.send_error(500, "Wisecow generation failed")


if __name__ == "__main__":
    server = ThreadingHTTPServer(
        ("0.0.0.0", 4499), WisecowHandler
    )

    print("Wisdom served on port=4499...", flush=True)
    server.serve_forever()
