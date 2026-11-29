---
inclusion: always
---

# Technology Steering: Zero-Dependency Python & Vanilla Web

- Backend kernel and feature slices use Python 3.11+ standard library only (`dataclasses`, `hashlib`, `random`, `http.server`, `unittest`, `ast`).
- Frontend UI in `web/index.html` uses standalone HTML/CSS/JS with no external build toolchain or CDN runtime scripts.
- All numeric telemetry and hex digests use `font-variant-numeric: tabular-nums`.
