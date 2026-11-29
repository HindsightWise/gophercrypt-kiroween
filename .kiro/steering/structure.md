---
inclusion: always
---

# Repository Structure Steering

- `.kiro/` holds specs, steering, and hooks at repository root and stays committed.
- `src/kernel/` holds shared pure protocol primitives (`rfc1436.py`).
- `src/features/<slice>/` exposes public interfaces via `__init__.py` with zero sibling cross-imports.
- `web/index.html` provides the static Dark Studio (`noir`) capsule browser for GitHub Pages and local preview.
- `tests/` and `scripts/` hold unittest suites, mutation tripwires, and the local HTTP preview server.
