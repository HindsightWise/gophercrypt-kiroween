"""Pure RFC 1436 Gophermap encoder/decoder with CRLF/TAB/NUL injection prevention."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Iterable

VALID_ITEM_TYPES = frozenset({"0", "1", "3", "7", "9", "g", "I", "h", "i"})
_FORBIDDEN_WIRE_CHARS = ("\r", "\n", "\t", "\x00")


def _validate_wire_field(field_name: str, value: str) -> str:
    if any(ch in value for ch in _FORBIDDEN_WIRE_CHARS):
        raise ValueError(f"RFC 1436 wire field {field_name!r} contains forbidden control character (CR/LF/TAB/NUL)")
    return value


@dataclass(frozen=True, slots=True)
class GopherItem:
    item_type: str
    display: str
    selector: str
    host: str
    port: int = 70

    def __post_init__(self) -> None:
        if self.item_type not in VALID_ITEM_TYPES:
            raise ValueError(f"Unsupported RFC 1436 item_type {self.item_type!r}")
        _validate_wire_field("display", self.display)
        _validate_wire_field("selector", self.selector)
        _validate_wire_field("host", self.host)
        if not (1 <= int(self.port) <= 65535):
            raise ValueError(f"Invalid TCP port {self.port}")


def encode_gophermap(items: Iterable[GopherItem]) -> bytes:
    """Serialize GopherItem sequence into strict CRLF-terminated RFC 1436 bytes."""
    lines: list[str] = []
    for item in items:
        if not isinstance(item, GopherItem):
            raise TypeError(f"Expected GopherItem, got {type(item).__name__}")
        lines.append(f"{item.item_type}{item.display}\t{item.selector}\t{item.host}\t{item.port}\r\n")
    lines.append(".\r\n")
    return "".join(lines).encode("utf-8")


def decode_gophermap(wire_bytes: bytes) -> tuple[GopherItem, ...]:
    """Parse RFC 1436 Gophermap wire bytes back into immutable GopherItem records."""
    text = wire_bytes.decode("utf-8")
    if not text.endswith(".\r\n"):
        raise ValueError("Malformed RFC 1436 stream: missing .CRLF terminator")
    body = text[:-3]
    if not body:
        return ()
    items: list[GopherItem] = []
    for raw_line in body.split("\r\n"):
        if not raw_line:
            continue
        item_type = raw_line[0]
        parts = raw_line[1:].split("\t")
        if len(parts) != 4:
            raise ValueError(f"Malformed RFC 1436 line (expected 4 TAB fields): {raw_line!r}")
        display, selector, host, port_str = parts
        items.append(GopherItem(item_type, display, selector, host, int(port_str)))
    return tuple(items)


def seal_capsule_leaf(content: bytes) -> str:
    """Return canonical SHA-256 hex digest sealing a GopherCrypt leaf document."""
    if not isinstance(content, (bytes, bytearray, memoryview)):
        raise TypeError(f"Expected bytes-like content, got {type(content).__name__}")
    return hashlib.sha256(content).hexdigest()
