# Kiro Requirements: GopherCrypt RFC 1436 Resurrection

## Introduction

GopherCrypt resurrects the 1991 RFC 1436 Gopher protocol as a content-addressed, SHA-256-sealed knowledge server paired with a Dark Studio (`noir`) interactive web capsule browser.

## Requirements

### REQ-1: RFC 1436 Wire Conformance
**User Story:** As a Gopher client operator, I want directory menus serialized strictly per RFC 1436 wire framing so legacy clients and web bridges parse every record deterministically.

**Acceptance Criteria:**
1. WHEN encoding a sequence of `GopherItem` records, THE SYSTEM SHALL emit each line as `<item_type><display>\t<selector>\t<host>\t<port>\r\n` using UTF-8 encoding.
2. WHEN concluding a Gophermap response, THE SYSTEM SHALL append the canonical `.\r\n` terminator.
3. IF a wire stream lacks the trailing `.\r\n` terminator or a line lacks four TAB-delimited fields, THEN THE SYSTEM SHALL raise `ValueError`.

### REQ-2: Control-Character & CRLF Injection Prevention
**User Story:** As a protocol maintainer, I want all untrusted display strings, selectors, and hostnames sanitized before wire serialization so attackers cannot inject forged Gopher menu lines.

**Acceptance Criteria:**
1. IF `display`, `selector`, or `host` contains `\r`, `\n`, `\t`, or `\x00`, THEN THE SYSTEM SHALL raise `ValueError` during `GopherItem` construction.
2. IF `item_type` is outside the supported RFC 1436 set (`0`, `1`, `3`, `7`, `9`, `g`, `I`, `h`, `i`) or `port` is outside `1..65535`, THEN THE SYSTEM SHALL raise `ValueError`.

### REQ-3: Path-Traversal Isolation
**User Story:** As a capsule host, I want selector routing confined strictly within the capsule namespace so traversal payloads never escape to the host filesystem.

**Acceptance Criteria:**
1. IF a selector contains `..`, `\`, or `\x00`, THEN THE SYSTEM SHALL raise `ValueError` in `normalize_selector`.
2. WHEN a normalized selector does not match any registered capsule leaf, THE SYSTEM SHALL return an RFC 1436 item-type `3` error menu without exposing internal file paths.

### REQ-4: Content-Addressed Capsule Integrity
**User Story:** As a reader, I want every Gopher leaf sealed with a cryptographic digest so I can verify document integrity before inspection.

**Acceptance Criteria:**
1. WHEN routing the root selector `/`, THE SYSTEM SHALL compute `SHA-256` over each leaf payload and embed the `[sha256:<12-hex-chars>]` digest in the item's display string.
2. WHEN serving the static browser bundle in `web/index.html`, THE SYSTEM SHALL display exact 12-character `SHA-256` digests matching each leaf body.

### REQ-5: Property-Based Round-Trip Verification
**User Story:** As a systems engineer, I want randomized menu corpora verified continuously so serialization edge cases cannot regress silently.

**Acceptance Criteria:**
1. WHEN executing `run_rfc1436_property_tests(cases=100, seed=20261031)`, THE SYSTEM SHALL satisfy `decode_gophermap(encode_gophermap(menu)) == tuple(menu)` across all generated menus.

### REQ-6: Safe Dark Studio Capsule Browser
**User Story:** As a judge or user, I want an interactive browser interface that renders sealed Gophermaps safely without DOM XSS vectors.

**Acceptance Criteria:**
1. WHEN rendering dynamic directory entries, wire frames, or error banners in `web/index.html`, THE SYSTEM SHALL use `document.createElement` and `.textContent` exclusively, with zero `innerHTML` interpolation.
2. WHEN pressing `Enter` inside the selector input or clicking a directory item, THE SYSTEM SHALL resolve the selector immediately and update the status pill and wire output pane.
