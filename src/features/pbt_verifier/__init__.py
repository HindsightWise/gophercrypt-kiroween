"""Deterministic property-based tester for RFC 1436 wire round-trip invariants."""

from __future__ import annotations

import random
import string

from src.kernel.rfc1436 import VALID_ITEM_TYPES, GopherItem, decode_gophermap, encode_gophermap

_SAFE_ALPHABET = string.ascii_letters + string.digits + " -_.:/[]"


def run_rfc1436_property_tests(*, cases: int = 100, seed: int = 20261031) -> int:
    """Verify decode(encode(menu)) == menu across randomized Gophermap menus."""
    rng = random.Random(seed)
    type_list = sorted(VALID_ITEM_TYPES)
    for _ in range(cases):
        count = rng.randint(0, 12)
        menu: list[GopherItem] = []
        for _ in range(count):
            itype = rng.choice(type_list)
            disp = "".join(rng.choice(_SAFE_ALPHABET) for _ in range(rng.randint(1, 24)))
            sel = "/" + "".join(rng.choice(string.ascii_lowercase + string.digits + "/_-") for _ in range(rng.randint(0, 18)))
            host = "capsule-" + str(rng.randint(1, 99)) + ".local"
            port = rng.choice((70, 7070, 8070))
            menu.append(GopherItem(itype, disp, sel, host, port))
        wire = encode_gophermap(menu)
        decoded = decode_gophermap(wire)
        if tuple(menu) != decoded:
            raise AssertionError(f"RFC 1436 round-trip mismatch: {menu!r} != {decoded!r}")
    return cases


__all__ = ["run_rfc1436_property_tests"]
