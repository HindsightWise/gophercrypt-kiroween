"""Unit, property-based, security, .kiro presence, and AST boundary tests for GopherCrypt."""

from __future__ import annotations

import ast
import hashlib
import json
import re
import unittest
from pathlib import Path

from src.features.gopher_server import normalize_selector, route_selector
from src.features.pbt_verifier import run_rfc1436_property_tests
from src.kernel.rfc1436 import GopherItem, decode_gophermap

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class TestGopherCrypt(unittest.TestCase):
    def test_kiro_root_artifacts_exist_and_are_not_gitignored(self) -> None:
        required_kiro_files = (
            ".kiro/specs/gopher-resurrection/requirements.md",
            ".kiro/specs/gopher-resurrection/design.md",
            ".kiro/specs/gopher-resurrection/tasks.md",
            ".kiro/steering/rfc1436-and-security.md",
            ".kiro/steering/product.md",
            ".kiro/steering/tech.md",
            ".kiro/steering/structure.md",
            ".kiro/hooks/on-save-pbt-verify.kiro.hook",
            ".kiro/hooks/post-save-pbt.json",
        )
        for rel in required_kiro_files:
            self.assertTrue((PROJECT_ROOT / rel).is_file(), f"Missing {rel}")

        gitignore_path = PROJECT_ROOT / ".gitignore"
        self.assertTrue(gitignore_path.is_file(), "Missing .gitignore")
        for raw_line in gitignore_path.read_text(encoding="utf-8").splitlines():
            stripped = raw_line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            self.assertNotIn(".kiro", stripped, ".kiro must never be ignored in .gitignore")

        license_text = (PROJECT_ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("Apache License", license_text)
        self.assertIn("9. Accepting Warranty or Additional Liability.", license_text)

    def test_web_capsule_sha256_digests_match_bodies(self) -> None:
        html = (PROJECT_ROOT / "web" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("innerHTML", html)
        pattern = re.compile(
            r'"(/[^"]+)":\s*\{\s*sha:\s*"([0-9a-f]{12})",\s*body:\s*("(?:[^"\\]|\\.)*")\s*\}',
            re.DOTALL,
        )
        matches = pattern.findall(html)
        self.assertGreaterEqual(len(matches), 3)
        for selector, sha_hex, body_json in matches:
            body_text = json.loads(body_json)
            expected = hashlib.sha256(body_text.encode("utf-8")).hexdigest()[:12]
            self.assertEqual(sha_hex, expected, f"Digest mismatch for {selector}")

    def test_rfc1436_property_based_100_cases(self) -> None:
        verified = run_rfc1436_property_tests(cases=100, seed=20261031)
        self.assertEqual(verified, 100)

    def test_crlf_and_tab_injection_blocked(self) -> None:
        with self.assertRaises(ValueError):
            GopherItem("0", "Bad\r\nInjected", "/ok", "gophercrypt.local", 70)
        with self.assertRaises(ValueError):
            GopherItem("0", "Bad\tTab", "/ok", "gophercrypt.local", 70)

    def test_path_traversal_blocked_and_sealed_capsule_served(self) -> None:
        with self.assertRaises(ValueError):
            normalize_selector("/../../etc/passwd")
        with self.assertRaises(ValueError):
            normalize_selector("/ok\x00evil")

        leaves = {"/manifesto.txt": b"Long live RFC 1436.\n"}
        menu_wire = route_selector("/", leaves)
        items = decode_gophermap(menu_wire)
        self.assertEqual(len(items), 2)
        self.assertIn("[sha256:", items[1].display)
        self.assertEqual(route_selector("/manifesto.txt", leaves), b"Long live RFC 1436.\n")

    def test_zero_cross_feature_sibling_imports(self) -> None:
        features_root = PROJECT_ROOT / "src" / "features"
        bricks = [p for p in features_root.iterdir() if p.is_dir() and not p.name.startswith("__")]
        names = {p.name for p in bricks}
        for brick in bricks:
            for py_file in brick.rglob("*.py"):
                tree = ast.parse(py_file.read_text(encoding="utf-8"))
                for node in ast.walk(tree):
                    if isinstance(node, ast.ImportFrom) and node.module:
                        parts = node.module.split(".")
                        if len(parts) >= 3 and parts[0] == "src" and parts[1] == "features":
                            self.assertNotIn(parts[2], names - {brick.name})


if __name__ == "__main__":
    unittest.main()
