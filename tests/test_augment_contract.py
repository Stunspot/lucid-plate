#!/usr/bin/env python3
"""TestForge structural, portability, and runtime contract suite for Lucid Plate v0.2.0."""

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSPECTOR = ROOT / "scripts" / "inspect_plate.py"
TEXT_EXTS = {".md", ".yaml", ".yml", ".json", ".py", ".svg", ".html", ".txt", ".csv"}


class TestLucidPlateContract(unittest.TestCase):
    def test_catalog_metadata_parity_and_glyph_rules(self):
        skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        yaml_text = (ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
        m_name = re.search(r'^name:\s*(.+)$', skill_text, re.M)
        m_desc = re.search(r'^description:\s*"(.+)"$', skill_text, re.M)
        m_short = re.search(r'^\s*short_description:\s*"(.+)"$', yaml_text, re.M)
        self.assertIsNotNone(m_name)
        self.assertIsNotNone(m_desc)
        self.assertIsNotNone(m_short)
        name = m_name.group(1).strip()
        desc = m_desc.group(1)
        short_desc = m_short.group(1)
        self.assertEqual(name, "lucid-plate")
        self.assertEqual(desc, short_desc, "SKILL.md description and openai.yaml short_description must match identically")
        self.assertTrue(30 <= len(desc) <= 65, f"Description code-point length out of target range: {len(desc)}")
        # Do not repeat injection-name tokens unnecessarily
        self.assertNotIn("lucid", desc.lower())
        self.assertNotIn("plate", desc.lower())

    def test_augment_json_and_eval_cases_valid(self):
        aug = json.loads((ROOT / "augment.json").read_text(encoding="utf-8"))
        self.assertEqual(aug["schema"], "collaborative-dynamics-augment/v1")
        self.assertEqual(aug["id"], "lucid-plate")
        self.assertEqual(aug["version"], "0.2.0")
        self.assertEqual(aug["skill"], "lucid-plate")
        self.assertEqual(aug["required_sibling_skills"], [])
        self.assertTrue((ROOT / aug["entrypoint"]).is_file())
        self.assertTrue((ROOT / aug["customer_guide"]).is_file())

        ev = json.loads((ROOT / "evals" / "evaluation-cases.json").read_text(encoding="utf-8"))
        self.assertEqual(ev["augment_id"], "lucid-plate")
        self.assertEqual(ev["version"], "0.2.0")
        self.assertGreaterEqual(len(ev["cases"]), 7)

    def test_all_relative_markdown_links_resolve(self):
        link_re = re.compile(r'\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)')
        broken = []
        for md in ROOT.rglob("*.md"):
            text = md.read_text(encoding="utf-8")
            for target in link_re.findall(text):
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                resolved = (md.parent / target).resolve()
                if not resolved.exists():
                    broken.append(f"{md.relative_to(ROOT)} -> {target}")
        self.assertEqual(broken, [], f"Broken relative links found: {broken}")

    def test_customer_untethering_no_local_paths_or_crlf(self):
        forbidden = [r"E:\\", r"C:\\", "Users/user", "Users\\user", "RIG01", "file:///"]
        leaks = []
        crlf_files = []
        long_paths = []
        for p in ROOT.rglob("*"):
            if not p.is_file() or ".git" in p.parts:
                continue
            rel = p.relative_to(ROOT).as_posix()
            if len(rel) >= 120:
                long_paths.append(rel)
            if p.suffix.lower() in TEXT_EXTS:
                raw = p.read_bytes()
                if b"\r\n" in raw:
                    crlf_files.append(rel)
                if rel == "tests/test_augment_contract.py":
                    continue
                text = raw.decode("utf-8")
                for tok in forbidden:
                    if tok in text:
                        leaks.append(f"{rel} contains {tok!r}")
        self.assertEqual(leaks, [], f"Private/host path leaks found: {leaks}")
        self.assertEqual(crlf_files, [], f"CRLF files found: {crlf_files}")
        self.assertEqual(long_paths, [], f"Paths >= 120 chars found: {long_paths}")

    def test_all_packaged_svgs_pass_zero_dep_inspector(self):
        svgs = [
            ROOT / "assets" / "hybrid-overlay.template.svg",
            ROOT / "examples" / "achromatic-doublet" / "plate.svg",
            ROOT / "examples" / "nautilus-buoyancy" / "plate.svg",
            ROOT / "examples" / "aortic-valve-vortex" / "plate.svg",
        ]
        for svg in svgs:
            proc = subprocess.run(
                [sys.executable, "-B", str(INSPECTOR), str(svg), "--width-mm", "178", "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, f"{svg.name} failed inspector: {proc.stdout}\n{proc.stderr}")
            data = json.loads(proc.stdout)
            self.assertEqual(data["findings"], [])
            self.assertTrue(data["accessibility"]["title"])
            self.assertTrue(data["accessibility"]["desc"])
            self.assertEqual(data["duplicate_ids"], [])
            screened = data["color_screening"]["graphic_inks_screened"]
            if svg.parent.name == "nautilus-buoyancy":
                self.assertIn("#1C3A56", screened)
            elif svg.parent.name == "achromatic-doublet":
                self.assertIn("#F0B85A", screened)
            elif svg.parent.name == "aortic-valve-vortex":
                self.assertIn("#852F21", screened)

    def test_html_wrappers_are_valid_html5_without_xml_prolog_in_body(self):
        for ex in ("achromatic-doublet", "nautilus-buoyancy", "aortic-valve-vortex"):
            html_text = (ROOT / "examples" / ex / "plate.html").read_text(encoding="utf-8")
            self.assertNotIn("<?xml", html_text, f"{ex}/plate.html embeds <?xml?> inside HTML5")

    def test_worked_examples_complete_and_previewed(self):
        cover = ROOT / "assets" / "cover.png"
        self.assertTrue(cover.is_file() and cover.stat().st_size > 0, "Missing assets/cover.png")
        self.assertEqual(cover.read_bytes()[:8], b"\x89PNG\r\n\x1a\n", "assets/cover.png is not a valid PNG")
        for ex, extra in [
            ("achromatic-doublet", ["build_optics.py", "dispersion.csv"]),
            ("nautilus-buoyancy", ["build_nautilus.py", "buoyancy_profile.csv", "specimen.png"]),
            ("aortic-valve-vortex", ["build_aortic.py", "hemodynamic_cycle.csv", "specimen.png"]),
        ]:
            d = ROOT / "examples" / ex
            for req in ["plate.svg", "plate.html", "preview.png", "caption.txt", "alt.txt", "README.md", *extra]:
                f = d / req
                self.assertTrue(f.is_file() and f.stat().st_size > 0, f"Missing or empty example file: {f}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
