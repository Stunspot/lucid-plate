#!/usr/bin/env python3
"""Unit & adversarial regression tests for Lucid Plate's zero-dependency inspect_plate.py."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "inspect_plate.py"
TEMPLATE_SVG = Path(r"E:\Indranet\Augments\Augment-Development\lucid-plate\product\lucid-plate\assets\hybrid-overlay.template.svg")

sys.path.insert(0, str(SCRIPT.parent))
import inspect_plate as ip  # noqa: E402


class TestInspectPlate(unittest.TestCase):
    def test_template_svg_passes_at_178mm_with_6pt_and_035pt_floors(self):
        report = ip.inspect_svg(TEMPLATE_SVG, width_mm=178.0)
        self.assertEqual(report["findings"], [])
        self.assertEqual(report["viewBox"], [0.0, 0.0, 1200.0, 760.0])
        self.assertGreaterEqual(report["live_text_count"], 6)
        self.assertGreaterEqual(report["effective_font_pt_range"][0], 6.0)
        self.assertGreaterEqual(report["min_effective_stroke_pt"], 0.35)

    def test_template_svg_flags_microscopic_text_at_narrow_width(self):
        report = ip.inspect_svg(TEMPLATE_SVG, width_mm=40.0)
        self.assertTrue(any("Smallest body text scales to" in f for f in report["findings"]))
        self.assertTrue(any("Thinnest visible stroke" in f for f in report["findings"]))

    def test_wcag_and_machado_calibration_matches_published_values(self):
        r = ip.contrast_ratio(ip.hex_to_srgb("#DDAA33"), ip.hex_to_srgb("#FFFFFF"))
        self.assertAlmostEqual(r, 2.13, delta=0.03)
        screen = ip.screen_palette("#FFFFFF", ["#18222F"], ["#041840", "#993052", "#BD820E"])
        self.assertEqual(screen["findings"], [])
        for mode in ip.VIEWS:
            for hx, ratio in screen["views"][mode]["graphic_contrast"].items():
                self.assertGreaterEqual(ratio, 3.0, f"{hx} failed in {mode}: {ratio}")
        rg = ip.screen_palette("#FFFFFF", ["#111111"], ["#C0392B", "#2E7D32"])
        deut_gap = rg["views"]["deuteranomaly"]["min_graphic_oklab_gap"]
        orig_gap = rg["views"]["original"]["min_graphic_oklab_gap"]
        self.assertLess(deut_gap, orig_gap / 3.0)

    def test_regression_c1_f1_no_pre_dedup_truncation_hiding_downstream_data_inks(self):
        # 30 identical gridlines followed by low-contrast + CVD-colliding data curves
        lines = "\n".join(
            f'<line x1="0" y1="{i*10}" x2="800" y2="{i*10}" stroke="#111111" stroke-width="1"/>'
            for i in range(30)
        )
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 400" role="img">
          <title>T</title><desc>D</desc>
          <rect id="plate-bg" x="0" y="0" width="800" height="400" fill="#FFFFFF"/>
          <g id="grid">{lines}</g>
          <g id="data">
            <line x1="10" y1="50" x2="700" y2="50" stroke="#EFEFEF" stroke-width="2"/>
            <line x1="10" y1="80" x2="700" y2="80" stroke="#C0392B" stroke-width="2"/>
            <line x1="10" y1="110" x2="700" y2="110" stroke="#2E7D32" stroke-width="2"/>
          </g>
          <text x="20" y="30" font-size="20" fill="#111111">Label</text>
        </svg>"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "many_lines.svg"
            p.write_text(svg, encoding="utf-8")
            report = ip.inspect_svg(p, width_mm=178.0)
            screened = report["color_screening"]["graphic_inks_screened"]
            self.assertIn("#EFEFEF", screened)
            self.assertIn("#C0392B", screened)
            self.assertIn("#2E7D32", screened)
            self.assertTrue(any("#EFEFEF" in a for a in report["advisories"]))

    def test_regression_c1_f2_same_color_invisible_text_fails_with_exit_1(self):
        pal = {"background": "#FFFFFF", "text": ["#FFFFFF"], "graphics": []}
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "invisible.json"
            p.write_text(json.dumps(pal), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "--palette", str(p), "--json"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 1)
            out = json.loads(proc.stdout)
            self.assertTrue(any("#FFFFFF" in f and "1.00:1" in f for f in out["findings"]))

            svg_p = Path(td) / "inv.svg"
            svg_p.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 400" role="img">'
                '<title>T</title><desc>D</desc>'
                '<rect id="plate-bg" x="0" y="0" width="800" height="400" fill="#FFFFFF"/>'
                '<text x="20" y="40" font-size="20" fill="#FFFFFF">Invisible</text></svg>',
                encoding="utf-8",
            )
            rep = ip.inspect_svg(svg_p, width_mm=178.0)
            self.assertTrue(any("#FFFFFF" in f for f in rep["findings"]))

    def test_regression_c1_f3_tspan_css_selectors_defs_bg_opacity_and_scale_transforms(self):
        # 1) <defs>/<clipPath> rect and tiny translated rect must NOT poison background
        # 2) CSS tag selector (text) & compound selector (text.tiny) must apply
        # 3) <tspan font-size="6" fill="#EEEEEE"> must be caught
        # 4) opacity="0.05" ghost text must be caught after compositing
        # 5) transform="scale(0.3)" shrinking text & strokes must be caught
        svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 400" role="img">
          <title>T</title><desc>D</desc>
          <defs>
            <clipPath id="cp"><rect x="0" y="0" width="50" height="50" fill="#123456"/></clipPath>
            <style>
              text { font-size: 20px; fill: #111111; }
              text.tiny { font-size: 6px; fill: #CCCCCC; }
            </style>
          </defs>
          <rect x="0" y="0" width="800" height="400" fill="#FFFFFF"/>
          <g transform="translate(500,200)"><rect width="10" height="10" fill="#FF0000"/></g>
          <text class="tiny" x="10" y="30">Tiny selector</text>
          <text x="10" y="80">Normal <tspan font-size="6" fill="#EEEEEE">Hidden tspan</tspan></text>
          <text x="10" y="130" opacity="0.05">Ghost text</text>
          <g transform="scale(0.3)">
            <text x="50" y="600">Scaled text</text>
            <line x1="50" y1="620" x2="200" y2="620" stroke="#111111" stroke-width="1"/>
          </g>
        </svg>"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "edge.svg"
            p.write_text(svg, encoding="utf-8")
            rep = ip.inspect_svg(p, width_mm=178.0)
            self.assertEqual(rep["color_screening"]["background"], "#FFFFFF")
            joined = "\n".join(rep["findings"])
            self.assertIn("Smallest body text scales to", joined)
            self.assertIn("Thinnest visible stroke scales to", joined)
            self.assertIn("#CCCCCC", joined)
            self.assertIn("#EEEEEE", joined)
            # opacity="0.05" of #111111 over #FFFFFF composites to ~#F3F3F3 -> must fail contrast!
            self.assertTrue(any("#F3F3F3" in f for f in rep["findings"]))

    def test_adversarial_broken_svg_catches_all_defects(self):
        bad_svg = """<svg xmlns="http://www.w3.org/2000/svg" width="800" height="400">
          <g id="dup"><rect x="0" y="0" width="800" height="400" fill="#FFFFFF"/></g>
          <g id="dup"><line x1="10" y1="10" x2="100" y2="10" stroke="#111111" stroke-width="0.2"/></g>
          <image href="missing-specimen.png" x="10" y="10" width="100" height="100"/>
        </svg>"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.svg"
            p.write_text(bad_svg, encoding="utf-8")
            report = ip.inspect_svg(p, width_mm=178.0)
            joined = "\n".join(report["findings"])
            self.assertIn("Missing or invalid root viewBox", joined)
            self.assertIn("Missing non-empty root <title>", joined)
            self.assertIn("Missing non-empty root <desc>", joined)
            self.assertIn("Duplicate SVG id values found: dup", joined)
            self.assertIn("No live editable <text>", joined)
            self.assertIn("missing-specimen.png", joined)

    def test_regression_c2_css_specificity_and_nested_tspan(self):
        # <style> class rule must override presentation attribute (specificity > 0), and doubly nested <tspan> must be caught
        svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 400" role="img">
          <title>T</title><desc>D</desc>
          <defs><style>.over { fill: #DDDDDD; font-size: 20px; }</style></defs>
          <rect id="plate-bg" x="0" y="0" width="800" height="400" fill="#FFFFFF"/>
          <text class="over" fill="#111111" x="10" y="40">Overridden by CSS</text>
          <text font-size="20" fill="#111111" x="10" y="90">Outer <tspan>Mid <tspan font-size="6" fill="#CCCCCC">Deep</tspan></tspan></text>
        </svg>"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "nested.svg"
            p.write_text(svg, encoding="utf-8")
            rep = ip.inspect_svg(p, width_mm=178.0)
            joined = "\n".join(rep["findings"])
            self.assertIn("#DDDDDD", joined)
            self.assertIn("#CCCCCC", joined)
            self.assertIn("Smallest body text scales to", joined)

    def test_malformed_xml_returns_exit_2(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "broken.svg"
            p.write_text("<svg><unclosed>", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-B", str(SCRIPT), str(p)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
