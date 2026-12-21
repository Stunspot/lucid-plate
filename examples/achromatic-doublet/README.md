# Worked Example 1 — Achromatic Doublet Dispersion (Optical Darkfield Plate)

Demonstrates **Lucid Plate** in the **Optical & Darkfield Instrument** register using pure precision SVG backed by exact optical physics (zero external Python dependencies).

## What this plate proves

- **Beyond white-paper biology:** A deep calibrated slate-obsidian optical field (`#0B111A`) with luminous Fraunhofer ray paths, dark glass cross-sections, and hairline instrument graticules.
- **Computed physical geometry:** `build_optics.py` evaluates published Schott Sellmeier dispersion constants for **N-BK7 crown glass** (`V_d = 64.2`) and **N-SF11 flint glass** (`V_d = 25.7`) across `420–700 nm`, writing every plotted coordinate to `dispersion.csv`.
- **Visual-epistemology devices:**
  - Honest truth-boundary disclosure separating schematic ray-fan angles (panels **a–b**, exaggerated for legibility) from exact thin-lens Sellmeier calculations (panels **c–d**).
  - Triple redundancy across color vision views: every Fraunhofer line carries distinct hue, distinct dash pattern, and distinct focal marker shape (`◆ F 486 nm`, `● d 588 nm`, `■ C 656 nm`).
  - **Global-to-local zoom bridge** connecting the main `420–700 nm` curve to an unobstructed ~21× vertically magnified secondary-spectrum window isolating the remaining `0.063 mm` total parabolic secondary bow (`0.054 mm` F/C minus d-line offset).

## Files

- `plate.svg` — authoritative layered vector plate (6 semantic `<g>` layers, live editable `<text>`)
- `plate.html` — self-contained browser preview wrapper
- `dispersion.csv` — computed wavelength/index/focal-shift table
- `build_optics.py` — stdlib-only generator script
- `caption.txt` & `alt.txt` — publication caption and accessible description

## Re-run & inspect

```sh
python examples/achromatic-doublet/build_optics.py
python scripts/inspect_plate.py examples/achromatic-doublet/plate.svg --width-mm 178
```
