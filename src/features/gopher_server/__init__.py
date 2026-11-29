"""Path-traversal-proof GopherCrypt selector router and capsule menu renderer."""

from __future__ import annotations

from typing import Mapping

from src.kernel.rfc1436 import GopherItem, encode_gophermap, seal_capsule_leaf


def normalize_selector(selector: str) -> str:
    """Validate and normalize a Gopher selector, rejecting path traversal and null bytes."""
    raw = str(selector or "")
    if "\x00" in raw or "\\" in raw:
        raise ValueError(f"Illegal character in Gopher selector: {raw!r}")
    parts = [seg for seg in raw.split("/") if seg and seg != "."]
    if any(seg == ".." for seg in parts):
        raise ValueError(f"Path traversal blocked in Gopher selector: {raw!r}")
    return "/" + "/".join(parts) if parts else "/"


def route_selector(
    selector: str,
    capsule_leaves: Mapping[str, bytes],
    *,
    host: str = "gophercrypt.local",
    port: int = 70,
) -> bytes:
    """Serve either a sealed root Gophermap directory or a verified leaf document."""
    clean = normalize_selector(selector)
    if clean == "/":
        items = [GopherItem("i", "GopherCrypt RFC 1436 Sealed Capsule", "fake", host, port)]
        for path_key in sorted(capsule_leaves):
            digest = seal_capsule_leaf(capsule_leaves[path_key])[:12]
            items.append(GopherItem("0", f"{path_key} [sha256:{digest}]", path_key, host, port))
        return encode_gophermap(items)
    if clean in capsule_leaves:
        return capsule_leaves[clean]
    return encode_gophermap([GopherItem("3", f"Selector not found: {clean}", clean, host, port)])


__all__ = ["normalize_selector", "route_selector"]
