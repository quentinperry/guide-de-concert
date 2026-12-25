import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class BuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="guides-test-")
        cls.output = Path(cls.temporary.name) / "site"
        subprocess.run(
            [sys.executable, str(ROOT / "scripts/build.py"), "--output", str(cls.output)],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        cls.configs = {}
        for path in (ROOT / "sites").glob("*/site.json"):
            if not path.parent.name.startswith("_"):
                config = json.loads(path.read_text(encoding="utf-8"))
                cls.configs[config["name"]] = config

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def page(self, name):
        config = self.configs[name]
        relative = config["urlPath"].strip("/")
        return self.output / relative / "index.html" if relative else self.output / "index.html"

    def test_pages_redirects_and_manifests_exist(self):
        for name, config in self.configs.items():
            page = self.page(name)
            self.assertTrue(page.is_file(), name)
            self.assertTrue((page.parent / "en/index.html").is_file(), name)
            self.assertTrue((page.parent / "manifest.webmanifest").is_file(), name)

    def test_referenced_assets_are_copied(self):
        for name, config in self.configs.items():
            page = self.page(name)
            required = {
                "favicon.ico",
                "icones/favicon-32.png",
                "icones/apple-touch-icon.png",
                "icones/icon-192.png",
                "icones/icon-512.png",
                "icones/icon-maskable-512.png",
                config["hero"]["image"]["src"],
                config["meta"]["fr"]["image"],
                config["meta"]["en"]["image"],
            }
            hero_srcset = config["hero"]["image"]["srcset"]
            required.update(candidate.strip().split()[0] for candidate in hero_srcset.split(","))
            for asset in required:
                self.assertTrue((page.parent / asset).is_file(), f"{name}: {asset}")
        self.assertTrue((self.output / "rameau-la-nuit-partition.pdf").is_file())

    def test_title_is_in_head_and_scripts_are_configured(self):
        for name, config in self.configs.items():
            text = self.page(name).read_text(encoding="utf-8")
            head = re.search(r"<head>(.*?)</head>", text, re.S).group(1)
            body = re.search(r"<body>(.*?)</body>", text, re.S).group(1)
            self.assertIn("<title>", head)
            self.assertNotIn("<title>", body)
            self.assertEqual(text.count("<style>"), 1)
            self.assertIn("window.GUIDE_CONFIG =", text)
            self.assertIn("var CONFIG = window.GUIDE_CONFIG;", text)
            self.assertIn(json.dumps(config["js"]["storagePrefix"]), text)

    def test_no_unresolved_template_placeholder(self):
        for name in self.configs:
            text = self.page(name).read_text(encoding="utf-8")
            self.assertNotIn("{{playlist:", text)
            self.assertNotRegex(text, r"\{\{(?:title|description|hero|nav|content|footer|dock|styles|js)\}\}")

    def test_manifest_matches_configuration(self):
        for name, config in self.configs.items():
            page = self.page(name)
            manifest = json.loads((page.parent / "manifest.webmanifest").read_text(encoding="utf-8"))
            expected = config["manifest"]
            self.assertEqual(manifest["name"], expected["name"])
            self.assertEqual(manifest["short_name"], expected["short_name"])
            self.assertEqual(manifest["theme_color"], config["themeColor"])
            self.assertEqual(manifest["start_url"], "./")
            self.assertEqual(len(manifest["icons"]), 3)

    def test_urls_are_unique(self):
        paths = [config["urlPath"] for config in self.configs.values()]
        self.assertEqual(len(paths), len(set(paths)))
        self.assertIn("/", paths)
        self.assertIn("/lobgesang/", paths)

    def test_javascript_syntax(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("Node.js non disponible")
        subprocess.run([node, "--check", str(ROOT / "shared/js/guide.js")], check=True)


if __name__ == "__main__":
    unittest.main()
