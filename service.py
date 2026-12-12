#!/usr/bin/env python3
"""A small HTTP service with a /health endpoint.

Run three instances with different ports:
    PORT=8001 python service.py
    PORT=8002 python service.py
    PORT=8003 SERVICE_DELAY=0.8 python service.py
"""
import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

START_TIME = time.monotonic()
PORT = int(os.getenv("PORT", "8001"))
DELAY = float(os.getenv("SERVICE_DELAY", "0"))


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/health":
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": "not found"}).encode())
            return

        if DELAY > 0:
            time.sleep(DELAY)

        body = {
            "status": "ok",
            "uptime_seconds": round(time.monotonic() - START_TIME, 2),
        }
        encoded = json.dumps(body).encode()

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format_string, *args):
        # Keep the terminal output focused on the monitor.
        return


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), HealthHandler)
    print(f"Service listening on http://127.0.0.1:{PORT} (delay={DELAY}s)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print(f"\nService on port {PORT} stopped.")
    finally:
        server.server_close()
