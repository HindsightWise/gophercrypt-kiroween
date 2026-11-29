# GopherCrypt — RFC 1436 Resurrection (`Kiroween 2026`)

**Category:** Resurrection (`$100,000` Kiroween 2026) | **License:** Apache-2.0 (`LICENSE`)

## Overview

**GopherCrypt** resurrects the 1991 **RFC 1436 Gopher protocol** as a zero-tracker, SHA-256 content-addressed knowledge server paired with a Dark Studio (`noir`) interactive web capsule browser.

- **Live Capsule Browser (GitHub Pages):** https://hindsightwise.github.io/gophercrypt-kiroween/web/index.html

## Kiro Spec-Driven Development & `.kiro/` Artifacts

| Artifact | Purpose |
| :--- | :--- |
| `.kiro/specs/gopher-resurrection/requirements.md` | EARS-notation user stories and acceptance criteria (`REQ-1`..`REQ-6`) covering RFC 1436 framing, injection prevention, traversal isolation, SHA-256 sealing, PBT, and DOM safety. |
| `.kiro/specs/gopher-resurrection/design.md` | Vertical-slice architecture diagram, wire framing contract, and formal Correctness Properties (`Property 1`..`Property 4`). |
| `.kiro/specs/gopher-resurrection/tasks.md` | Wave-by-wave implementation checklist tracking every requirement and property. |
| `.kiro/steering/{rfc1436-and-security,product,tech,structure}.md` | Always-included Kiro steering rules enforcing stdlib kernel purity, zero sibling feature imports, tracked `/.kiro`, and `createElement`/`textContent` DOM rendering. |
| `.kiro/hooks/{on-save-pbt-verify.kiro.hook,post-save-pbt.json}` | Automated save hooks running the unittest and 100-case property-based test suite on every Python edit. |

## Vertical-Slice Code Map

- `src/kernel/rfc1436.py`: Pure stdlib RFC 1436 encoder/decoder rejecting `\r`, `\n`, `\t`, and `\x00` wire injection plus `seal_capsule_leaf()`.
- `src/features/gopher_server/__init__.py`: Path-traversal-proof selector normalizer (`..`, `\`, `\x00` blocked) and SHA-256-sealed Gophermap router.
- `src/features/pbt_verifier/__init__.py`: Deterministic 100-case property-based tester asserting `decode_gophermap(encode_gophermap(menu)) == tuple(menu)`.
- `web/index.html`: Standalone Dark Studio (`noir`) interactive capsule browser using `createElement` + `textContent` exclusively.
- `scripts/serve.py`: Local stdlib HTTP server (`http://127.0.0.1:8070/`) serving `web/index.html` and `/api/gopher?selector=...`.
- `scripts/negative_control.py`: Mutation tripwires verifying that disabling traversal or CRLF guards fails the test suite immediately.

## Quickstart & Verification

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 scripts/negative_control.py --corrupt-path-traversal
python3 scripts/serve.py --port 8070
```

Open `http://127.0.0.1:8070/` in your browser or visit the live GitHub Pages deployment directly.

## License

Licensed under the **Apache License, Version 2.0**. See [LICENSE](./LICENSE).
