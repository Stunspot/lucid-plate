# Lucid Plate — Practical User Guide

Lucid Plate builds scientific illustrations, anatomical and mechanical cutaways, optical and process plates, graphical abstracts, and data-coupled figures that earn visual authority through structural truth and refined craft.

## Use Lucid Plate in your host

Download the product ZIP from Additional Files and keep the complete `lucid-plate` folder together. `SKILL.md` is the skill entry point; the sibling folders supply the persona, craft guides, templates, worked examples, and optional Python inspector it loads as needed. No sibling skill or paid account is required by the Augment itself.

**For conversation or project use**, attach or reference the ZIP in chat and say, **Install this Augment.** If your host cannot open ZIP archives, extract the ZIP and upload or supply the complete `lucid-plate` folder through the host's supported context mechanism. Ask the agent to read `lucid-plate/SKILL.md` and apply its references to your figure. Context access may apply only to that conversation or project and does not establish persistent skill installation.

**For persistent skill installation**, on a harness that supports local skill folders:

1. Ask your agent to identify that harness's supported skill-installation directory on your system.
2. Copy the complete `lucid-plate` folder there, preserving internal paths so the installed entry point is `lucid-plate/SKILL.md`. If replacing an existing installation is within your request, retain a recoverable backup first.
3. Reload or start a fresh session if the harness requires it, confirm `lucid-plate` appears through the host's normal skill discovery route, and run a small first figure or critique. A copied folder alone does not prove activation until discovery is observed.

## When to reach for Lucid Plate

- **New scientific or technical plate:** Explain a physical mechanism, anatomical structure, optical system, circuit/device cutaway, geological formation, or experimental comparison in one cohesive plate.
- **Hybrid artwork + precision annotation:** Generate rich, museum-grade painted Natural Philosophy or Da Vinci Codex artwork with zero garbled AI text, then lock crisp vector leaders, measurement brackets, scale bars, and data plots onto a registered SVG overlay.
- **Figure critique or rescue:** Audit a cluttered, misleading, or colorblind-hostile figure and rebuild it while keeping underlying measurements, units, and scientific meaning intact.
- **Multi-panel or companion series:** Coordinate visual identity, scale alignment, and three-scale progressive keys across a main plate and detailed companion views.

## Give the agent a useful brief

Bring what you have: a rough description, paper excerpt, equation, CSV table, reference photo, or flawed draft, plus any target placement width (such as `89 mm` single column, `178 mm` full page, or `1200 px` web essay).

> Use Lucid Plate to build a 178 mm Da Vinci Codex Notebook study showing how Sinus of Valsalva vortices close the aortic valve before blood reverses. Pair a sagittal cutaway with matched systole/closure phase marginalia and a hemodynamic reference curve.

From there, Lucid Plate:

1. **Observes and anchors** the decisive viewing plane, anatomical or mechanical landmarks, epistemic tier (measured vs. calibrated vs. schematic vs. hypothesized), and best-fitting register across its six defined styles (`Modern Editorial`, `Natural Philosophy Plate`, `Da Vinci Codex Notebook`, `Technical Cutaway`, `Optical Darkfield`, `Comparative Taxonomic`).
2. **Produces in the honest medium** — pure precision SVG for exact geometric/optical/cutaway craft, hybrid painted raster + registered SVG overlay for lush organic specimens, interactive HTML when live inspection earns its keep, or runnable plotting code when requested.
3. **Inspects and refines** the real output via Blind First Reading, Cover-the-Labels, Cover-the-Art, Three-Distance & Grayscale review, and optional stdlib `scripts/inspect_plate.py` verification before delivering the editable plate, caption, and accessible alt text.

## Running the optional stdlib inspector

Ordinary use of Lucid Plate does not require Python. When Python 3.10+ is available, `scripts/inspect_plate.py` runs with zero external packages (`pip install` is unnecessary):

```sh
# Check an SVG plate at intended print width (in mm)
python scripts/inspect_plate.py path/to/plate.svg --width-mm 178

# Emit machine-readable JSON
python scripts/inspect_plate.py path/to/plate.svg --width-mm 89 --json

# Check a custom palette JSON against WCAG luminance, OKLab spacing, and CVD simulations
python scripts/inspect_plate.py --palette path/to/palette.json
```

`inspect_plate.py` checks XML well-formedness, `viewBox` geometry, effective font and stroke weights at print width, accessibility tags (`<title>`, `<desc>`, `role="img"`), semantic layer IDs, and simulated grayscale/protan/deutan/tritan contrast. Mechanical screening never certifies scientific accuracy, anatomical fidelity, or human comprehension—always inspect the rendered figure visually against your primary sources.

## Recover from a problem

- **Missing reference or broken relative link:** Verify the entire `lucid-plate` directory was copied rather than `SKILL.md` alone, restore missing files from the ZIP, and retry.
- **No image-generation tool available for a hybrid specimen:** Lucid Plate can switch cleanly to pure precision SVG, or deliver the unlabeled optical art-direction prompt alongside the registered SVG overlay so you can render and drop in `specimen.png`.
- **Chat-only environment with no file writes:** Lucid Plate automatically uses [fallbacks/design-packet.md](../fallbacks/design-packet.md) and delivers a complete copy-ready production packet (epistemic map, register/palette spec, saveable SVG/HTML code, caption, alt text, and validation commands).
- **Garbled labels inside generated artwork:** Never keep AI-baked text inside raster specimen art. Regenerate the specimen strictly unlabeled on a clean matching field and place all callouts, leaders, and numbers in the editable vector overlay.

## Explore the worked plates

- [Achromatic Doublet](../examples/achromatic-doublet/README.md) — pure-vector Optical Darkfield plate computed from real Schott Sellmeier glass physics.
- [Nautilus Buoyancy](../examples/nautilus-buoyancy/README.md) — hybrid Natural Philosophy Plate (Royal Society monograph craft) with registered SVG leaders and zoom bridge.
- [Aortic Valve Vortex](../examples/aortic-valve-vortex/README.md) — hybrid Da Vinci Codex Notebook sheet with *sanguigna* red-chalk cutaway, matched phase marginalia, and hemodynamic profile.

Version 0.2.0 · Maintained by stunspot / Collaborative Dynamics. Method provenance is documented in [Source lineage](SOURCE-LINEAGE.md). For support, ask stunspot in the Collaborative Dynamics Discord, email `contact@collaborative-dynamics.com`, or message Collaborative Dynamics through Patreon.
