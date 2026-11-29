# Kiro Design: GopherCrypt RFC 1436 Resurrection

## Architecture Overview

GopherCrypt follows a strict vertical-slice layout around a pure standard-library protocol kernel:

```text
+---------------------------------------------------------------+
|  web/index.html (Dark Studio 'noir' UI, createElement/text)   |
|  scripts/serve.py (stdlib HTTP preview + /api/gopher bridge)  |
+-------------------------------+-------------------------------+
                                |
          +---------------------+---------------------+
          |                                           |
          v                                           v
+-----------------------------+   +-----------------------------+
| src/features/gopher_server/ |   | src/features/pbt_verifier/  |
| - normalize_selector()      |   | - run_rfc1436_property_tests|
| - route_selector()          |   |   (100+ seeded menus)       |
+--------------+--------------+   +--------------+--------------+
               |                                 |
               +----------------+----------------+
                                |
                                v
               +---------------------------------+
               | src/kernel/rfc1436.py           |
               | - GopherItem (frozen slots)     |
               | - encode_gophermap()            |
               | - decode_gophermap()            |
               | - seal_capsule_leaf()           |
               +---------------------------------+
```

### Wire Framing Contract

```text
Item Line:   <item_type><display>\t<selector>\t<host>\t<port>\r\n
Terminator:  .\r\n
```

## Components & Interfaces

1. **`src/kernel/rfc1436.py`:** Zero-network stdlib kernel enforcing wire invariants (`_FORBIDDEN_WIRE_CHARS = ("\r", "\n", "\t", "\x00")`), port bounds, item type validation, UTF-8 serialization, and SHA-256 leaf sealing.
2. **`src/features/gopher_server/__init__.py`:** Public slice exporting `normalize_selector` and `route_selector`. Never imports sibling features.
3. **`src/features/pbt_verifier/__init__.py`:** Public slice exporting `run_rfc1436_property_tests(cases=100, seed=20261031)`. Never imports sibling features.
4. **`scripts/serve.py`:** Local HTTP server exposing `web/index.html` and `/api/gopher?selector=...` backed by `route_selector`.
5. **`web/index.html`:** Standalone Dark Studio (`noir`) capsule browser operable offline via GitHub Pages or locally via `scripts/serve.py`.

## Correctness Properties

### Property 1: Round-Trip Wire Serialization
*For any* valid sequence of `GopherItem` records `menu` with printable UTF-8 fields free of `\r`, `\n`, `\t`, and `\x00`, `decode_gophermap(encode_gophermap(menu)) == tuple(menu)`.
**Validates:** `REQ-1`, `REQ-5`.

### Property 2: Control-Character Injection Rejection
*For any* string containing `\r`, `\n`, `\t`, or `\x00` in `display`, `selector`, or `host`, constructing `GopherItem` raises `ValueError` before wire bytes are emitted.
**Validates:** `REQ-2`.

### Property 3: Selector Containment
*For any* selector string containing `..`, `\`, or `\x00`, `normalize_selector` raises `ValueError` and never resolves a capsule leaf.
**Validates:** `REQ-3`.

### Property 4: Deterministic SHA-256 Leaf Sealing
*For any* capsule leaf bytes `b`, the root Gophermap entry embeds `hashlib.sha256(b).hexdigest()[:12]`, matching both server output and `web/index.html` capsule metadata.
**Validates:** `REQ-4`.
