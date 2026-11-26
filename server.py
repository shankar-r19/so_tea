#!/usr/bin/env python3
import json
import os
import smtplib
from email.message import EmailMessage
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EMAIL_TO = os.environ.get("PREORDER_EMAIL_TO", "shankar@sotea.co.uk")
SMTP_HOST = os.environ.get("SMTP_HOST")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
SMTP_USER = os.environ.get("SMTP_USER")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD")


def send_preorder_email(payload):
    if not SMTP_HOST or not SMTP_USER or not SMTP_PASSWORD:
        print(f"Email not sent: SMTP config missing. Payload: {payload}")
        return True

    message = EmailMessage()
    message["Subject"] = "New so tea preorder"
    message["From"] = SMTP_USER
    message["To"] = EMAIL_TO
    message.set_content(
        "\n".join([
            "New so tea preorder received.",
            "",
            f"Name: {payload.get('name') or 'N/A'}",
            f"Email: {payload.get('email') or 'N/A'}",
            f"Colour: {payload.get('colour') or 'N/A'}",
            f"Product: {payload.get('product') or 'N/A'}",
            f"Size: {payload.get('size') or 'N/A'}",
            f"Source: {payload.get('source') or 'N/A'}",
            f"Preorder price: {payload.get('preorder_price') or 'N/A'}",
        ])
    )

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(message)
        return True
    except Exception as exc:  # pragma: no cover - runtime safeguard
        print(f"Email send failed: {exc}")
        return False


class PreorderHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/api/preorder", "/api/preorder.php"):
            self._send_json({"status": "ok", "message": "Use POST to submit a preorder."})
            return
        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/api/preorder", "/api/preorder.php"):
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length else b"{}"
            try:
                payload = json.loads(raw.decode("utf-8"))
            except json.JSONDecodeError:
                payload = {}

            name = (payload.get("name") or "").strip()
            email = (payload.get("email") or "").strip()
            colour = (payload.get("colour") or "").strip()
            product = (payload.get("product") or "").strip()
            size = (payload.get("size") or "").strip()
            source = (payload.get("source") or "").strip()
            preorder_price = (payload.get("preorder_price") or "").strip()

            if not email or not product:
                self._send_json({"status": "error", "message": "Email and product are required."}, status=400)
                return

            send_preorder_email(payload)
            self._send_json({"status": "success", "message": "Preorder saved."}, status=201)
            return

        self.send_error(404, "Not found")

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def log_message(self, format, *args):
        return

    def _send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    handler = lambda *args, **kwargs: PreorderHandler(*args, directory=BASE_DIR, **kwargs)
    with ThreadingHTTPServer(("0.0.0.0", port), handler) as httpd:
        print(f"Serving so tea on http://localhost:{port}")
        httpd.serve_forever()
