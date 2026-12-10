"""Check source SBOM generation and freshness against real Git fixtures."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/ci"))
import sbom


class SourceSbomTests(unittest.TestCase):
    """Exercise tracked manifest boundaries and incomplete resolution."""

    def setUp(self):
        """Create a repository with a tracked requirements file."""
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.manifest = self.root / "requirements.txt"
        self.manifest.write_text("pip-audit>=2.10.1\n", encoding="utf-8")
        subprocess.run(["git", "add", "requirements.txt"], cwd=self.root, check=True)
        self.path = self.root / "sbom.cdx.json"

    def test_inventory_and_current_manifest(self):
        """The inventory includes an unresolved direct requirement and verifies."""
        data = sbom.enrich(self.root, {"bomFormat": "CycloneDX", "specVersion": "1.7", "components": []})
        self.path.write_text(json.dumps(data), encoding="utf-8")
        sbom.verify(self.root, self.path)
        component = data["components"][0]
        self.assertEqual(component["purl"], "pkg:pypi/pip-audit")
        self.assertNotIn("version", component)
        self.assertEqual(component["properties"][0]["value"], "pip-audit>=2.10.1")

    def test_stale_missing_or_invalid_inventory_fails(self):
        """Missing, malformed, modified and newly tracked manifests fail closed."""
        with self.assertRaises(FileNotFoundError):
            sbom.verify(self.root, self.path)
        self.path.write_text('{}', encoding="utf-8")
        with self.assertRaises(ValueError):
            sbom.verify(self.root, self.path)
        data = sbom.enrich(self.root, {"bomFormat": "CycloneDX", "specVersion": "1.7", "components": []})
        self.path.write_text(json.dumps(data), encoding="utf-8")
        self.manifest.write_text("pip-audit>=2.11\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            sbom.verify(self.root, self.path)
        self.manifest.write_text("pip-audit>=2.10.1\n", encoding="utf-8")
        (self.root / "requirements-dev.txt").write_text("build==1.0\n", encoding="utf-8")
        subprocess.run(["git", "add", "requirements-dev.txt"], cwd=self.root, check=True)
        with self.assertRaises(ValueError):
            sbom.verify(self.root, self.path)
