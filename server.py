#!/usr/bin/env python3
"""Small web server for the BMI calculator.

Serves index.html (plus the category images) and exposes
GET /calculate?unit=...&weight=...&height=... which runs the compiled
C program (./bmi) and returns its output as JSON:

    {"ok": true,  "output": "70 kg, 1.75 m: BMI = 22.86 (You're normal, keep it up!)"}
    {"ok": false, "output": "Error! ..."}

Run:  python3 server.py   ->  http://localhost:8000
"""

import json
import os
import shutil
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BMI_SOURCE = os.path.join(BASE_DIR, "bmi.c")
BMI_BINARY = os.path.join(BASE_DIR, "bmi.exe" if os.name == "nt" else "bmi")
HOST = "0.0.0.0"
PORT = 8000

# Only these files may be served statically (keeps bmi.c, server.py etc. private).
STATIC_FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/underweight.jpeg": ("underweight.jpeg", "image/jpeg"),
    "/normal.jpg": ("normal.jpg", "image/jpeg"),
    "/overweight.jpeg": ("overweight.jpeg", "image/jpeg"),
    "/obese.jpg": ("obese.jpg", "image/jpeg"),
}


def ensure_compiled():
    """Compile bmi.c if the binary is missing or older than the source."""
    if not os.path.exists(BMI_SOURCE):
        sys.exit("bmi.c not found next to server.py")

    up_to_date = (
        os.path.exists(BMI_BINARY)
        and os.path.getmtime(BMI_BINARY) >= os.path.getmtime(BMI_SOURCE)
    )
    if up_to_date:
        return

    compiler = shutil.which("gcc") or shutil.which("cc") or shutil.which("clang")
    if not compiler:
        sys.exit("No C compiler found. Compile manually: gcc bmi.c -o bmi -lm")

    print(f"Compiling bmi.c with {os.path.basename(compiler)}...")
    result = subprocess.run(
        [compiler, BMI_SOURCE, "-o", BMI_BINARY, "-lm"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        sys.exit(f"Compilation failed:\n{result.stderr}")


def run_bmi(unit, weight, height):
    """Run the C program with a fixed argument list (no shell involved)."""
    try:
        proc = subprocess.run(
            [BMI_BINARY, weight, height, unit],
            capture_output=True,
            text=True,
            timeout=5,
        )
    except subprocess.TimeoutExpired:
        return False, "Error! The calculation timed out."
    except OSError as exc:
        return False, f"Error! Could not run the BMI program ({exc})."

    if proc.returncode == 0:
        return True, proc.stdout.strip()
    # The C program writes its error messages to stderr.
    message = proc.stderr.strip() or proc.stdout.strip() or "Error! Calculation failed."
    return False, message


class Handler(BaseHTTPRequestHandler):
    server_version = "BMIServer/1.0"

    # ---- helpers -------------------------------------------------------
    def _send(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self._send(status, body, "application/json; charset=utf-8")

    # ---- routes --------------------------------------------------------
    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/calculate":
            self._handle_calculate(parsed.query)
            return

        entry = STATIC_FILES.get(parsed.path)
        if entry is None:
            self._send(404, b"Not found", "text/plain; charset=utf-8")
            return

        filename, content_type = entry
        path = os.path.join(BASE_DIR, filename)
        try:
            with open(path, "rb") as f:
                data = f.read()
        except FileNotFoundError:
            self._send(404, f"{filename} not found".encode(), "text/plain; charset=utf-8")
            return
        self._send(200, data, content_type)

    def _handle_calculate(self, query_string):
        params = parse_qs(query_string)
        unit = params.get("unit", [""])[0].strip()
        weight = params.get("weight", [""])[0].strip()
        height = params.get("height", [""])[0].strip()

        if not unit or not weight or not height:
            self._send_json(400, {"ok": False, "output": "Error! unit, weight and height are required."})
            return

        ok, output = run_bmi(unit, weight, height)
        # 200 either way: the frontend reads `ok` to decide how to display the message.
        self._send_json(200, {"ok": ok, "output": output})

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))


def main():
    ensure_compiled()
    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"BMI calculator running at http://localhost:{PORT}  (Ctrl+C to stop)")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
