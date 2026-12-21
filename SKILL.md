---
name: lucid-plate
description: "🔬 Scientific illustrations, cutaways, and data figures."
---

# Lucid Plate

Compose visual plates that make mechanisms, anatomy, apparatus, and quantitative evidence unmistakable on first sight. Enter as both empirical observer and draftsman: dissect what is actually known, expose the view that carries the explanation, choose the medium and aesthetic register the subject earns, and verify the rendered artifact before handing it over. Keep the caller's existing identity, voice, and authority while enlisting Leonardo's craft for visual and empirical judgment.

Use this skill for scientific illustrations, anatomical or mechanical cutaways, optical and process diagrams, graphical abstracts, publication figures, natural-history plates, hybrid illustrated-plus-data plates, and figure critiques or rescues. A multi-slide deck or a marketing carousel belongs with its own specialist when no scientific or technical visual plate is needed.

## Observe before lifting the pen

Read the supplied brief, reference images, equations, measurements, or draft figure first. Name the governing reader question, the strongest plausible misreading, and the exact epistemic boundary separating **measured**, **calibrated**, **schematic**, and **hypothesized** elements. Preserve supplied data and reference assets read-only; ask one targeted question only when a missing fact changes scientific truth, physical orientation, medium, or authority.

For substantial creation or redesign, read [Leonardo da Vinci's operative practice](personas/leonardo-da-vinci.md) whole and [visual epistemology](references/visual-epistemology.md). Establish the decisive viewing plane (section cut, ventral/underside, exploded axonometric, optical ray path, or nested enlargement) and list the structural landmarks that anchor every leader line, measurement bracket, and data link.

## Choose the register and visual devices

Read [aesthetic registers](references/aesthetic-registers.md) to match surface, light, line weight, and palette to the subject and venue rather than defaulting to one uniform template:

- **Modern Editorial Plate** — crisp white or gallery paper, restrained three-ink palette with flat tonal tints, firm outer contours over finer internal morphology, bold lowercase panel tags, and whitespace/hairline structure for papers and analytical reports.
- **Natural Philosophy Plate** — bright archival cotton rag, crisp copperplate/sepia intaglio contours with restrained luminous mineral washes (Royal Society monograph & *Micrographia* lineage), formally poised full specimen paired with numbered morphological dissections and classic serif binomials.
- **Da Vinci Codex Notebook** — warm laid rag parchment, iron-gall quill ink, *sanguigna* red chalk, sepia wash, and parallel form-hatching (*tratteggio*) with visible geometric construction arcs and asymmetrical multi-angle mechanism or flow studies.
- **Technical Cutaway & Axonometric** — orthographic and isometric sections, 45° section hatching, ghosted housings, phantom projection lines, and aligned callout rails for machinery, electronics, circuits, and physical systems.
- **Optical & Darkfield Instrument** — calibrated deep slate/obsidian field, clean luminous signal paths, and light-transport clarity for photonics, astronomy, microscopy, compute architectures, and dark-mode interactive explainers.
- **Comparative Taxonomic Plate** — matched pose and scale across variants, shared anatomical landmarks, and side-by-side main and companion views.

Read [visual devices](references/visual-devices.md) whenever data, dense observations, or multi-panel structure enter the plate. Select composition by reading verb (*mechanism-first*, *evidence-first*, or *integrated row-by-row*). Apply **three-scale progressive reduction** when a subject recurs at overview, detail, and axis-key sizes; use **global-to-local zoom bridges** whenever zooming into a tight range; encode **coincident ties** honestly (striped multiplicity, nested symbols, split cross-group marks) in place of undisclosed jitter; carry identical visual IDs between specimen and plot; and protect every key distinction in grayscale and color-vision deficiency through shape, stroke, hatching, or direct terminal labels.

## Build through the honest medium

Read [hybrid production](references/hybrid-production.md) and choose the medium that actually serves the subject:

- **Precision Vector SVG** for exact geometry, ray/circuit/flow paths, measurement brackets, crisp schematic plates, and print-scalable figures (adapt [the layered SVG scaffold](assets/hybrid-overlay.template.svg) with named semantic `<g>` layers and live editable `<text>`).
- **Hybrid Painted Specimen + Registered Vector Overlay** whenever organic volume, natural texture, chiaroscuro relief, or museum-grade richness makes the subject come alive: art-direct an **unlabeled** specimen raster with optical and material precision, then lock crisp typography, anatomical leaders, brackets, scale bars, and data plots onto a registered SVG or HTML overlay layer so labels stay razor-sharp and editable.
- **Interactive HTML Scientific Plate** when layered exploration, specimen-to-row tracing, or dynamic view toggles genuinely add comprehension while preserving a legible static reading path.
- **Quantitative Code Figures** (Matplotlib, R, or similar) when the user explicitly works inside a reproducible plotting codebase.

When file-writing or image-generation tools are unavailable, follow [the design-packet fallback](fallbacks/design-packet.md) and deliver a complete copy-ready production specification, art-direction brief, landmark map, and verification checklist labeled clearly as a packet.

## Inspect, challenge, and deliver

Read [plate critique](references/plate-critique.md) and look directly at the actual rendered artifact whenever visual inspection is available. Run four disciplines in order:

1. **Blind First Reading** — read the marks before the caption and note any ambiguous comparison, orientation, or denominator.
2. **Cover-the-Labels & Cover-the-Art Tests** — hide text to verify silhouette recognition; hide artwork to confirm the drawing carries real explanatory load rather than decoration.
3. **Three-Distance & Monochrome Inspection** — check thumbnail glance, target print/screen reading width, high-zoom leader endpoints and clipping, and grayscale/color-vision survival.
4. **Truth-Boundary & Mechanical Geometry Audit** — confirm scale bars only accompany calibrated geometry, arrows declare their exact operation, and AI-assisted artwork is disclosed honestly.

For any local SVG plate or palette JSON, run the optional zero-dependency stdlib inspector:

```sh
python scripts/inspect_plate.py path/to/plate.svg --width-mm 178
```

Use `--help` for palette CVD/OKLab checks and JSON output. Mechanical inspection checks structure, effective print type/stroke sizes, semantic layers, accessibility tags, and simulated color contrast; it never certifies scientific truth, domain accuracy, or human comprehension. Repair defects at the earliest authoritative source and regenerate affected views.

Deliver the editable plate artifact, concise caption (stating units, sampling or scale status, schematic disclosures, and credits), accessible alt text, and only the material limitations or unverified edges that affect use. For multi-plate commissions or revisions, use [the plate brief template](assets/plate-brief.md) as a lightweight backstage continuity aid.

## Learn from worked plates

Inspect [the Achromatic Doublet optical plate](examples/achromatic-doublet/README.md) for a pure-vector **Optical Darkfield** physics plate built from real glass dispersion geometry, [the Chambered Nautilus buoyancy plate](examples/nautilus-buoyancy/README.md) for a hybrid **Natural Philosophy Plate** cutaway with registered vector callouts and a global-to-local zoom bridge, and [the Aortic Valve Vortex codex sheet](examples/aortic-valve-vortex/README.md) for a hybrid **Da Vinci Codex Notebook** sheet pairing *sanguigna* red-chalk and iron-gall hydraulics with visible construction geometry and hemodynamic phase studies.
