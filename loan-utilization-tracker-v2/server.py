#!/usr/bin/env python3
"""
Loan Utilization Tracker - Local Server
Double-click START_APP.bat (Windows) or run: python3 server.py
Opens the app in your browser automatically.
"""

import json
import os
import threading
import urllib.request
import urllib.error
import webbrowser
from http.server import HTTPServer, SimpleHTTPRequestHandler

# ── Config ─────────────────────────────────────────────────────────
GEMINI_API_KEY  = "AIzaSyDm39Qa6aE4vBWpznxEyjsJxn0W4dFbs9Y"
GEMINI_MODEL   = "gemini-2.5-flash-lite"
GEMINI_URL     = (
    f"https://generativelanguage.googleapis.com/v1beta/models/"
    f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
)
PORT = 8080
HTML_FILE = "app.html"

# ── Request Handler ────────────────────────────────────────────────
class Handler(SimpleHTTPRequestHandler):

    # Serve static files (HTML, images, etc.)
    def do_GET(self):
        if self.path == "/" or self.path == "":
            self.path = f"/{HTML_FILE}"
        super().do_GET()

    # Handle preflight CORS
    def do_OPTIONS(self):
        self.send_response(200)
        self._send_cors_headers()
        self.end_headers()

    # Handle Gemini proxy calls from the browser
    def do_POST(self):
        if self.path != "/gemini":
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'{"error":{"message":"Not found"}}')
            return

        try:
            length = int(self.headers.get("Content-Length", 0))
            body   = self.rfile.read(length)

            req = urllib.request.Request(
                GEMINI_URL,
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            with urllib.request.urlopen(req, timeout=120) as resp:
                result = resp.read()

            self._respond(200, result)

        except urllib.error.HTTPError as e:
            self._respond(e.code, e.read())

        except urllib.error.URLError as e:
            msg = json.dumps({"error": {"message": f"Network error: {e.reason}"}})
            self._respond(500, msg.encode())

        except Exception as e:
            msg = json.dumps({"error": {"message": str(e)}})
            self._respond(500, msg.encode())

    def _respond(self, code, body_bytes):
        self.send_response(code)
        self._send_cors_headers()
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body_bytes)))
        self.end_headers()
        self.wfile.write(body_bytes)

    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin",  "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    # Silence request logs
    def log_message(self, fmt, *args):
        pass


# ── Launch ─────────────────────────────────────────────────────────
def _open_browser():
    import time
    time.sleep(1.5)
    webbrowser.open(f"http://localhost:{PORT}/{HTML_FILE}")


if __name__ == "__main__":
    # Always run from the folder this script lives in
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    if not os.path.exists(HTML_FILE):
        print(f"ERROR: {HTML_FILE} not found in {os.getcwd()}")
        input("Press Enter to exit...")
        raise SystemExit(1)

    print()
    print("  ╔══════════════════════════════════════╗")
    print("  ║   🔍 Loan Utilization Tracker         ║")
    print("  ╠══════════════════════════════════════╣")
    print(f"  ║  Server  →  http://localhost:{PORT}    ║")
    print("  ║  Opening browser automatically...    ║")
    print("  ║  Press Ctrl+C to stop                ║")
    print("  ╚══════════════════════════════════════╝")
    print()

    threading.Thread(target=_open_browser, daemon=True).start()

    try:
        HTTPServer(("", PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped. Goodbye!")
