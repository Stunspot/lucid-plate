# Plate Critique & Proof Verification

Inspect the finished artifact like an unforgiving journal art director and an empirical physicist sharing one desk. A plate passes only when both its visual craft and its factual honesty hold up under direct inspection.

## 1. Blind First Reading

Before looking back at your own brief, code, or caption, open the rendered plate fresh and write down what the **marks and drawings alone** communicate:
- What object or system is depicted, and from which viewing plane?
- What is the main comparison, mechanism, direction, and approximate magnitude?
- Which parts read as directly measured versus schematic or hypothesized?
- Where does the eye stall, double-back, or guess?

Any essential meaning that only becomes clear after reading a three-sentence caption belongs on the plate itself (a sharper direct label, a local bracket, a clearer section marker, or a restructured panel order). If you already know the intended finding, note honestly that this is a structured self-review rather than a naive human reader test.

## 2. The Two Cover Tests

Run both tests deliberately on every illustrated plate:

- **Cover-the-Labels Test (silhouette & morphology check):** Mentally or visually mask all text labels and panel headings. Can you still identify the subject, its handedness/orientation, the attachment landmarks, and what changed between paired views? If two states or structures collapse without words, strengthen contour contrast, shift the viewing plane, or accentuate the diagnostic landmark.
- **Cover-the-Art Test (explanatory utility check):** Mask the illustration while leaving the quantitative panels and titles visible. Did essential comprehension actually disappear—understanding *where* the measurement was taken, *why* the mechanism behaves that way, or *which* physical structure maps to which axis? If nothing vanishes, the illustration is wallpaper: either couple it directly to the evidence via shared landmarks/IDs or cut it and give that area to the data.

## 3. Three-Distance & Monochrome Inspection

Evaluate the actual exported plate across three viewing scales plus monochrome:

| Distance | What must pass | Typical failure to catch |
|---|---|---|
| **Thumbnail (~20–25% scale)** | Main narrative architecture, visual hierarchy, focal contrast, and panel reading flow | Cluttered boxed frames, competing accents, unclear visual entry point |
| **Target print / screen width (100%)** | Every label legible (`>= 6–7 pt` print / `>= 11–12 px` screen), individual marks and exceptions traceable, denominators recoverable, direct labels clear | Microscopic labels after width reduction, colliding annotations, buried outliers |
| **High zoom (300–400%)** | Every leader dot lands squarely on its landmark, measurement brackets align to exact edges, zero clipped glyphs, zero jagged raster text artifacts, crisp layer order | Floating leader endpoints, off-target brackets, overlapped strokes, accidental clipping |
| **Grayscale & CVD views** | Every key distinction survives luminance reduction and protan/deutan/tritan simulation | Red/green or pale ochre/white marks merging when hue disappears |

## 4. Truth-Boundary, Calibration & Reactivity Checks

- **Epistemic integrity:** Verify every speculative path, proposed mechanism, or schematic contour is visually distinguished from measured observations right at the feature. Confirm uncalibrated drawings carry zero invented physical scale bars.
- **Hybrid artwork registration:** When using painted/generated base artwork under a vector overlay, verify the base raster contains zero hallucinated text or stray glyphs, the disclosure states clearly that the specimen illustration is schematic/AI-assisted rather than primary photography, and every vector leader hits the actual rendered feature.
- **Changed-result reactivity (for data-driven plates):** Whenever a figure pairs generated text or summaries with data, verify that changing the underlying numbers (e.g., flipping a trend sign or swapping two groups) would also flip the headline, callouts, and caption—never leave stale narrative bolted onto updated data.

## 5. Mechanical stdlib inspection (`scripts/inspect_plate.py`)

Run the bundled zero-dependency Python 3 inspector on any SVG plate or palette JSON:

```sh
python scripts/inspect_plate.py path/to/plate.svg --width-mm 178
python scripts/inspect_plate.py path/to/plate.svg --width-mm 89 --json
python scripts/inspect_plate.py --palette palette.json
```

Inspect what it flags:
- Missing or malformed `viewBox`, absent `<title>`/`<desc>`/`role="img"`, duplicate `id`s, or missing semantic layers.
- Effective body text falling below `6.0 pt` or thin strokes falling below `0.35 pt` at target print width (`--width-mm`).
- Extracted hex inks or palette colors failing `4.5:1` text contrast or `3.0:1` graphic contrast, or collapsing below legible OKLab separation in grayscale, protanomaly, deuteranomaly, or tritanomaly (Machado et al., 2009, severity 100).

Treat tool output as sharp mechanical evidence, never as proof of scientific accuracy, anatomical correctness, or aesthetic greatness.

## 6. Ranked repair grammar (for critiques and rescues)

When critiquing an existing figure or prioritizing your own revisions, report findings strictly in **consequence order**—wrong value, false causality, or misleading scale first; illegible labels or weak visual hierarchy second; minor polish last. For each substantive issue give:

`Location → Plausible misreading → Observed evidence → Smallest repair → Retest`

Name at least one structural strength worth preserving so repairs improve the plate without discarding what already works. Repair the earliest authoritative source (the raw coordinate calculation, specimen raster, or SVG source) and regenerate dependent views cleanly rather than patching pixels on a flattened export.
