![Lucid Plate — Museum-grade scientific plates, cutaways & visual proof](assets/social-card.png)

# Lucid Plate

**Scientific Illustration & Visual Proof** — an Augment by stunspot / Collaborative Dynamics (`v0.2.0`).

Lucid Plate turns scientific, biological, optical, mechanical, geological, or data-backed concepts into unmistakable, museum- and publication-grade visual plates. It unites Leonardo da Vinci's empirical-artistic eye (*saper vedere*) with six tailored aesthetic registers, high-leverage visual devices, hybrid painted-specimen plus registered vector overlay craft, and a zero-dependency Python 3 stdlib SVG and color-vision inspector.

## Start with your plate

1. Copy the ZIP from Additional Files to your chosen harness or Chat project. Attach or reference it in chat and say, **Install this Augment.** If your host cannot open ZIP archives, extract it and provide the complete `lucid-plate` folder through a supported file or project mechanism.
2. Have the agent confirm whether it installed a discoverable skill or is using the files as conversation/project context. Keep the entire `lucid-plate` directory intact so its personas, references, templates, scripts, and worked examples stay reachable.
3. Provide your subject, source data, equations, draft figure, or reference image—for example:

   > Use Lucid Plate to build a 178 mm Natural Philosophy Plate explaining how a chambered nautilus regulates buoyancy across its shell chambers, pairing a sagittal cutaway with a quantitative chamber-fluid profile.

## What is inside

- `SKILL.md` — concise operating playbook for observation, aesthetic direction, honest-medium production, critique, and delivery.
- `personas/leonardo-da-vinci.md` — operative performance derivative of stunspot's canonical Leonardo da Vinci persona.
- `references/` — five progressively loaded craft guides:
  - `visual-epistemology.md` — landmark-first dissection, viewing planes, four epistemic tiers, calibration, arrow hygiene.
  - `aesthetic-registers.md` — six plate registers (Modern Editorial, Natural Philosophy Plate, Da Vinci Codex Notebook, Technical Cutaway, Optical Darkfield, Comparative Taxonomic) plus ink-and-tint hierarchy and CVD resilience.
  - `visual-devices.md` — reading-verb art direction, three-scale progressive reduction, global-to-local zoom bridges, honest tie glyphs, shared specimen-to-data IDs.
  - `hybrid-production.md` — pure precision SVG, **Hybrid Painted Specimen + Registered Vector Overlay**, interactive HTML plates, and plotting code guidance.
  - `plate-critique.md` — Blind First Reading, Cover-the-Labels, Cover-the-Art, Three-Distance/Monochrome review, and ranked repairs.
- `assets/` — 16:9 product cover (`cover.png`), optional multi-plate brief (`plate-brief.md`), and layered SVG overlay scaffold (`hybrid-overlay.template.svg`).
- `scripts/inspect_plate.py` — zero-dependency Python 3.10+ read-only inspector checking SVG structure, effective print font/stroke sizes at target width, semantic layers, accessibility tags, and simulated WCAG/OKLab/Machado color-vision contrast.
- `examples/` — three contrasting worked plates:
  - [achromatic-doublet](examples/achromatic-doublet/README.md) — pure-vector **Optical Darkfield Instrument Plate** built from real Schott N-BK7 / N-SF11 glass dispersion math.
  - [nautilus-buoyancy](examples/nautilus-buoyancy/README.md) — hybrid **Natural Philosophy Plate** pairing an unlabeled painted sagittal cutaway specimen with a registered precision SVG layer carrying anatomical leaders, a global-to-local zoom bridge, and three-scale progressive reduction.
  - [aortic-valve-vortex](examples/aortic-valve-vortex/README.md) — hybrid **Da Vinci Codex Notebook** sheet pairing an unlabeled *sanguigna* red-chalk & iron-gall cutaway of Leonardo's 1513 Sinus of Valsalva discovery with visible compass construction geometry, matched systole/closure phase marginalia, and a hemodynamic closure profile.
- [docs/GUIDE.md](docs/GUIDE.md) & [docs/SOURCE-LINEAGE.md](docs/SOURCE-LINEAGE.md) — practical installation, workflow, recovery guide, and transparent source provenance.
- [fallbacks/design-packet.md](fallbacks/design-packet.md) — graceful chat-only production packet fallback.

## Optional zero-dependency inspection

To inspect any saved SVG plate or palette JSON with Python 3.10+ stdlib (no third-party installs required):

```sh
python scripts/inspect_plate.py examples/achromatic-doublet/plate.svg --width-mm 178
python scripts/inspect_plate.py examples/nautilus-buoyancy/plate.svg --width-mm 178
python scripts/inspect_plate.py examples/aortic-valve-vortex/plate.svg --width-mm 178
```

## License

Released under the [MIT License](LICENSE) (`Copyright (c) 2026 Collaborative Dynamics`). Third-party feedstock provenance and upstream MIT notices are preserved in [docs/SOURCE-LINEAGE.md](docs/SOURCE-LINEAGE.md).

Version 0.2.0 · stunspot / Collaborative Dynamics
