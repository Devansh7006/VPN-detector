"""Check the popup archive without requiring a browser or a running service."""

import json
import re
import unittest
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from scripts.package_extension import ROOT, package


class ExtensionPackageTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        copytree(ROOT / "frontend", self.root / "frontend")
        for name in ("LICENSE", "manifest.json", "icon16.png", "icon48.png", "icon128.png"):
            (self.root / name).write_bytes((ROOT / name).read_bytes())

    def test_only_manifest_and_current_popup_files_are_included(self):
        (self.root / ".env").write_text("synthetic")
        (self.root / "frontend/assets/stale.js").write_text("synthetic")
        with ZipFile(package(self.root)) as archive:
            manifest = json.loads(archive.read("manifest.json"))
            popup = manifest["action"]["default_popup"]
            self.assertEqual(popup, "frontend/index.html")
            references = re.findall(r'(?:src|href)="\./([^"]+)"', archive.read(popup).decode())
            expected = {
                "LICENSE", "manifest.json", popup, "frontend/Inter-LICENSE.txt",
                *manifest["icons"].values(),
                *(f"frontend/{ref}" for ref in references),
            }
            self.assertCountEqual(archive.namelist(), expected)
            for name in expected:
                self.assertEqual(archive.read(name), (self.root / name).read_bytes())

    def test_missing_asset_prevents_publication(self):
        (self.root / "frontend/index.html").write_text(
            '<link href="./assets/missing.css"><script src="./assets/missing.js"></script>'
        )
        with self.assertRaises(FileNotFoundError):
            package(self.root)
        self.assertFalse((self.root / "dist").exists())

    def test_repeated_builds_are_identical(self):
        first = package(self.root).read_bytes()
        self.assertEqual(first, package(self.root).read_bytes())
