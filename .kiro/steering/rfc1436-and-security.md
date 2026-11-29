---
inclusion: always
---

# Kiro Steering: RFC 1436 Wire Safety & Vertical-Slice Architecture

- Keep `src/kernel/rfc1436.py` pure stdlib with zero network side effects.
- Enforce zero cross-feature sibling imports across `src/features/*`.
- Never add `.kiro/` to `.gitignore`.
- Render all dynamic directory entries in `web/index.html` using `document.createElement` and `.textContent` (zero `innerHTML` with untrusted strings).
