# Kiro Implementation Tasks: GopherCrypt RFC 1436 Resurrection

## Wave 1: Protocol Kernel (`src/kernel/rfc1436.py`)
- [x] 1.1 Define immutable `GopherItem` dataclass with `VALID_ITEM_TYPES`, port bounds (`1..65535`), and CR/LF/TAB/NUL control-character rejection (`REQ-1`, `REQ-2`, `Property 2`).
- [x] 1.2 Implement `encode_gophermap`, `decode_gophermap`, and `seal_capsule_leaf` using SHA-256 (`REQ-1`, `REQ-4`, `Property 1`, `Property 4`).

## Wave 2: Vertical-Slice Features (`src/features/`)
- [x] 2.1 Implement `src/features/gopher_server` with `normalize_selector` path-traversal rejection and `route_selector` sealed menu/leaf routing (`REQ-3`, `REQ-4`, `Property 3`).
- [x] 2.2 Implement `src/features/pbt_verifier` with deterministic 100-case property-based round-trip verification (`REQ-5`, `Property 1`).

## Wave 3: Dark Studio Browser & Local Preview Server
- [x] 3.1 Build `web/index.html` using `noir` theme tokens, `document.createElement` + `.textContent` DOM rendering, `Enter` key selector submission, 1-click traversal demo, and exact SHA-256 leaf prefixes (`REQ-4`, `REQ-6`).
- [x] 3.2 Implement `scripts/serve.py` stdlib HTTP server bridging `/api/gopher?selector=...` to `route_selector` (`REQ-1`, `REQ-3`).

## Wave 4: Verification, Hooks & Public Release Hygiene
- [x] 4.1 Verify unit, PBT, security, `.kiro/` presence, `.gitignore`, Apache-2.0 `LICENSE`, and AST sibling-import isolation tests in `tests/test_gophercrypt.py`.
- [x] 4.2 Verify mutation tripwires (`scripts/negative_control.py`), Kiro save hooks (`.kiro/hooks/`), and clean public export (`scripts/export_public_repo.py`).
