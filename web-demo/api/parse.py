"""Vercel serverless function: run the real ``roman_urdu`` library.

POST /api/parse  {"text": "kal shaam 7 baje appointment chahiye"}
GET  /api/parse?text=kal+shaam+7+baje+appointment+chahiye

The deployed bundle places the ``roman_urdu`` package next to ``api/``
(see web-demo/README.md). Locally, the package is found in the repo root,
one level above ``web-demo/``.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
from zoneinfo import ZoneInfo

_here = os.path.dirname(os.path.abspath(__file__))
for _candidate in (
    os.path.dirname(_here),  # bundle root (Vercel) / web-demo (local)
    os.path.dirname(os.path.dirname(_here)),  # repo root (local)
    os.getcwd(),
):
    if _candidate not in sys.path:
        sys.path.insert(0, _candidate)

from roman_urdu import (  # noqa: E402
    __version__,
    detect_intent,
    extract_date,
    extract_datetime,
    extract_time,
    find_numbers,
    normalize,
    parse_message,
    parse_number_words,
)

MAX_TEXT_LENGTH = 500


def analyze(text: str) -> dict:
    """Run every public function of the library on one message."""
    today = datetime.now(ZoneInfo("Asia/Karachi")).date()
    date_value = extract_date(text, today=today)
    time_value = extract_time(text)
    datetime_value = extract_datetime(text, today=today)
    return {
        "library": "roman-urdu-toolkit",
        "version": __version__,
        "input": text,
        "today_asia_karachi": today.isoformat(),
        "normalize": normalize(text),
        "detect_intent": detect_intent(text),
        "extract_date": date_value.isoformat() if date_value else None,
        "extract_time": time_value.isoformat() if time_value else None,
        "extract_datetime": (
            datetime_value.isoformat() if datetime_value else None
        ),
        "find_numbers": find_numbers(normalize(text)),
        "parse_number_words": parse_number_words(text),
        "parse_message": parse_message(text, today=today).to_dict(),
    }


class handler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _handle(self, text: str | None) -> None:
        if not text or not text.strip():
            self._send_json(
                {"error": "Provide a non-empty 'text' value."}, status=400
            )
            return
        if len(text) > MAX_TEXT_LENGTH:
            self._send_json(
                {"error": f"Text is limited to {MAX_TEXT_LENGTH} characters."},
                status=400,
            )
            return
        self._send_json(analyze(text.strip()))

    def do_GET(self) -> None:
        params = parse_qs(urlparse(self.path).query)
        values = params.get("text") or [None]
        self._handle(values[0])

    def do_POST(self) -> None:
        try:
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length) if length > 0 else b"{}"
            payload = json.loads(raw.decode("utf-8") or "{}")
        except (ValueError, UnicodeDecodeError):
            self._send_json({"error": "Request body must be JSON."}, status=400)
            return
        text = payload.get("text") if isinstance(payload, dict) else None
        self._handle(text if isinstance(text, str) else None)
