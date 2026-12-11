"""A stand-in for M11's recogniser on :8111, for testing the spoken path headless.

    python tests/fake_m11.py &
    python tests/voice_smoke.py

Answers only what Core's voice client asks for while a student answers: the
recogniser is "available", every stretch of audio is written down as one
fixed sentence, and the turn model is off (so a turn ends on silence). Pair
it with Chrome's fake microphone (a tone), which the level detector hears as
speech. Test only: it understands nothing.
"""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SENTENCE = (
    "Halden released a thirty billion parameter open weights model and credits reinforcement learning "
    "on checkable answers for the gains in maths and code which I think makes reasoning cheaper to serve"
)


class Handler(BaseHTTPRequestHandler):
    def _json(self, status: int, data: object) -> None:
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        if self.path.startswith("/v1/voice/asr"):
            return self._json(200, {"available": True})
        if self.path.startswith("/v1/voice/turn"):
            return self._json(200, {"state": "off"})
        return self._json(404, {"detail": "not in the fake"})

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length") or 0)
        self.rfile.read(length)
        if self.path.startswith("/v1/voice/transcribe"):
            words = SENTENCE.split()
            return self._json(
                200,
                {
                    "text": SENTENCE,
                    "words": [{"word": w, "start_ms": i * 300, "end_ms": i * 300 + 250, "confidence": 0.9} for i, w in enumerate(words)],
                    "duration_ms": len(words) * 300,
                    "language": "en",
                    "mean_confidence": 0.9,
                    "low_confidence_spans": [],
                    "speech_start_ms": 0,
                    "speech_end_ms": len(words) * 300,
                    "model": "fake",
                    "latency_ms": 5,
                },
            )
        return self._json(404, {"detail": "not in the fake"})

    def log_message(self, *_args: object) -> None:
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8111), Handler).serve_forever()
