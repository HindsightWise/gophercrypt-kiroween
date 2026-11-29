"""Local HTTP preview server and RFC 1436 Gopher bridge for GopherCrypt."""

from __future__ import annotations

import argparse
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.features.gopher_server import route_selector
from src.kernel.rfc1436 import GopherItem, encode_gophermap

DEFAULT_CAPSULE_LEAVES: dict[str, bytes] = {
    "/manifesto.txt": (
        b"RFC 1436 (1991) proved distributed hypertext needs 4 TAB-delimited fields and zero tracking.\n"
        b"GopherCrypt seals every leaf with SHA-256 and verifies wire framing via 100-case PBT."
    ),
    "/kiro-workflow.txt": (
        b"Built with .kiro/specs, .kiro/steering, and .kiro/hooks/on-save-pbt-verify.kiro.hook.\n"
        b"Every selector is normalized to block path traversal (..) and CR/LF/TAB/NUL injection."
    ),
    "/security-audit.txt": (
        b"Strict wire validation: CR, LF, TAB, and NUL rejected.\n"
        b"Strict selector validation: '..' and backslashes blocked.\n"
        b"Browser DOM: createElement + textContent only."
    ),
}


class GopherCryptHandler(BaseHTTPRequestHandler):
    """Serve the static Dark Studio browser and live RFC 1436 selector responses."""

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path in {"/", "/index.html", "/web/", "/web/index.html"}:
            html_bytes = (PROJECT_ROOT / "web" / "index.html").read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html_bytes)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(html_bytes)
            return

        if parsed.path == "/api/gopher":
            params = parse_qs(parsed.query)
            selector = (params.get("selector") or ["/"])[0]
            try:
                payload = route_selector(selector, DEFAULT_CAPSULE_LEAVES)
                status = HTTPStatus.OK
            except ValueError as exc:
                safe_msg = str(exc).replace("\r", " ").replace("\n", " ").replace("\t", " ").replace("\x00", "")
                payload = encode_gophermap([GopherItem("3", safe_msg, "/error", "gophercrypt.local", 70)])
                status = HTTPStatus.BAD_REQUEST
            self.send_response(status)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Not Found")

    def log_message(self, format: str, *args: object) -> None:
        return


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run local GopherCrypt preview server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8070)
    args = parser.parse_args(argv)

    server = ThreadingHTTPServer((args.host, args.port), GopherCryptHandler)
    print(f"GopherCrypt preview server listening at http://{args.host}:{args.port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
