# Hybrid Production & Medium Honesty

Choose the production medium that actually honors the subject instead of forcing every scientific illustration through one rigid tool. Four production routes cover nearly all scientific and technical plate work; combine them deliberately whenever a subject earns both organic artistry and geometric exactness.

## Choosing the right production route

| Route | When it wins | Deliverable | Key craft invariant |
|---|---|---|---|
| **1. Precision Vector SVG** | Optical ray traces, circuits, mechanical/orthographic cutaways, schematics, phase diagrams, clean editorial figures, infinite print scaling | Editable `plate.svg` (plus optional standalone `plate.html` preview) | Semantic `<g>` layers, explicit `viewBox`, live editable `<text>` (never outlined text paths), `<title>` + `<desc>` + `role="img"`, exact landmark coordinates |
| **2. Hybrid Painted Specimen + Registered Vector Overlay** | Biological anatomy, natural-history plates, botanical/zoological morphology, geological strata, volumetric cutaways where organic light, form, and surface realism elevate understanding | Unlabeled painted raster (`specimen.png`) + registered `plate.svg` / `plate.html` overlay carrying all labels, leaders, brackets, scale bars, and linked data plots | **Hard separation of duties:** image generation paints the clean, unlabeled specimen on a controlled uniform field; vector SVG owns 100% of typography, leaders, arrows, brackets, axes, and quantitative marks |
| **3. Interactive HTML Scientific Plate** | Dense datasets paired with anatomy, multi-scale exploration, toggleable cut layers or model comparisons, educational explorers | Self-contained `plate.html` (inline CSS/SVG/JS, zero external CDN dependencies) | Full comprehension survives in static/print view without hover; keyboard and touch accessible; reduced-motion friendly |
| **4. Quantitative Plotting Code (Matplotlib / R)** | User already works in a reproducible Python/R paper codebase with raw CSV tables and journal PDF specs | Clean runnable script + SVG/PDF/PNG exports | Preserve editable text (`pdf.fonttype = 42`, `svg.fonttype = 'none'`), derive stats and text dynamically from data, never hardcode claims |

## The Hybrid Plate Protocol (Why it beats pure vector and pure AI art)

Procedural vector shapes turn stiff and cartoonish on organic surfaces, muscle fiber, iridescent shells, geological textures, and complex 3D chiaroscuro. Meanwhile, raw raster image generation corrupts scientific typography, misspells Latin binomials, hallucinates jagged scale ticks, and invents impossible plumbing. **Hybrid Plate Craft eliminates both failure modes in four steps:**

### Step 1: Art-direct an *unlabeled* specimen raster with optical precision

Treat the image-generation brief like briefing a master natural-history painter or studio technical photographer—express **medium, substrate, viewing plane, illumination geometry, material physics, framing, and clean negative space** in flowing, concrete sensory language:

- **Lock the exact viewing plane and framing first:** e.g., *"exact orthographic sagittal cross-section of a chambered nautilus shell, viewed squarely from the side with zero perspective distortion, centered cleanly with generous uniform margin on all four sides."*
- **Specify substrate and optical light transport per register:**
  - *Natural Philosophy Plate:* *"rendered in Royal Society monograph and hand-colored copperplate natural-history craft (Hooke / Merian / Banks lineage)—crisp fine sepia intaglio contours and subtle stippling with restrained, luminous translucent mineral watercolor washes and opaque nacre highlights on spotless bright archival cotton rag (`#F8F4E8`), soft raking upper-left studio daylight."*
  - *Da Vinci Codex Notebook:* *"rendered in authentic Renaissance anatomical-engineering codex craft—iron-gall brown-black quill pen contours (`#2B2118`), *sanguigna* red-chalk sculptural shading (`#8B3A2B`), delicate parallel diagonal form-hatching (*tratteggio*), warm pale sepia-bistre washes, and faint compass construction arcs on clean flat warm laid parchment (`#EFE6D2`)."*
- **Reserve clean ground for vector registration:** Specify a clean, uniform backdrop color matching your SVG canvas (`#F8F4E8` archival cotton rag, `#EFE6D2` warm laid parchment, `#FFFFFF` gallery white, or `#0B111A` calibrated darkfield) and generous negative space around the specimen for leader rails and measurement brackets.
- **Keep the raster completely free of text, mirror-writing, labels, numbers, arrows, callout lines, watermarks, or borders.** Explicitly state *"strictly unlabeled specimen study alone on clean uniform ground; pure illustration with zero text, lettering, mirror script, legends, callouts, arrows, scale bars, or decorative frame."*

### Step 2: Inspect the generated raster with real eyes before overlaying a single coordinate

Open the generated image directly. Check three gates before accepting it as the base plate:
1. **Anatomical / physical fidelity:** Are the diagnostic structures present, correctly ordered, and topologically coherent? Reject hallucinated extra joints, merged chambers, impossible cross-sections, or stray garbled lettering; regenerate with sharper structural phrasing before proceeding.
2. **Silhouette & ground cleanliness:** Does the specimen separate crisply from its uniform background so vector overlay registration feels seamless rather than pasted on?
3. **True landmark coordinates:** Locate the exact pixel or normalized `(x, y)` coordinates of each anatomical landmark directly on the accepted image so every vector leader endpoint and measurement bracket lands *on the actual painted feature*—never floating in empty space nearby.

### Step 3: Lock vector typography, leaders, brackets, and data onto the registered SVG overlay

Adapt `assets/hybrid-overlay.template.svg`. Embed or reference the inspected raster inside `<g id="layer-artwork">` with explicit `x`, `y`, `width`, `height`, and `preserveAspectRatio="xMidYMid meet"`, matching the SVG canvas backdrop seamlessly (use a soft radial/edge vignette mask only when blending paper tone subtly, never obscuring specimen contours). Build semantic layers above it in strict z-order:

1. `layer-backdrop` — uniform plate field + subtle divider hairlines
2. `layer-artwork` — painted specimen raster (or vector specimen paths)
3. `layer-data-marks` — quantitative panels, zoom bridges, axes, plots, and tie glyphs
4. `layer-landmarks-and-brackets` — measurement brackets, section planes, dashed schematic flow arrows, and inset loops
5. `layer-labels-and-leaders` — crisp orthogonal/straight leader lines with terminal dots and live editable `<text>` labels
6. `layer-scale-and-provenance` — panel letters (`a`, `b`, `c`), headline, calibrated scale bars (only when calibrated), and explicit schematic/AI-illustration provenance note

### Step 4: Inspect the final composite image

Render or open the assembled composite plate (`plate.svg` / `plate.html` → PNG preview when browser or raster tooling is available) and verify visually that every leader dot lands squarely on its target landmark, text sits cleanly in reserved quiet margins without colliding with artwork edges, and the whole plate reads as one authored object rather than two pasted layers.

## Precision Vector SVG craft discipline

When authoring a pure-vector plate directly in SVG:
- Compute physical coordinates mathematically (e.g., Snell's-law refraction angles, logarithmic spirals, exact data-to-pixel transforms) in a small build helper or clean deterministic equations rather than eyeballing curves that should obey geometry.
- Use explicit `viewBox="0 0 W H"` matched to the intended aspect ratio and print/screen width (`width` and `height` attributes explicit).
- Group each repeating structural component inside a named `<g id="...">` with its own `<title>` so editors and screen readers can navigate the plate cleanly.
- Declare clean system font stacks (`'Georgia', 'Times New Roman', serif` for editorial/naturalist titles; `'Inter', 'Helvetica Neue', 'Arial', sans-serif` for clean callouts; `'JetBrains Mono', 'Consolas', monospace` for aligned numeric tables) so labels remain crisp across platforms without broken external font requests.
- Keep SVG completely self-contained when portable: embed base64 PNGs inside standalone delivery copies when a single portable `.svg`/`.html` file is requested, or keep clean relative links inside a tidy deliverable folder when editing separation matters.
