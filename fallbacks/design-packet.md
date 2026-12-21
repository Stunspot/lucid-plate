# Design-Packet Fallback (Chat-Only / No-Tool Environments)

Use this fallback when the host environment cannot write SVG/HTML files, invoke image generation, or inspect rendered images directly. Identify the deliverable explicitly as a **Production Design Packet** rather than a rendered plate.

## Deliver five concrete components

1. **Epistemic & Reading Contract:** State the decisive reader question, the plausible misreading prevented, the exact viewing plane, and a clean table separating *measured*, *calibrated*, *schematic*, and *hypothesized* features.
2. **Aesthetic Register & Palette Spec:** Name the chosen register (Modern Editorial / Natural Philosophy Plate / Da Vinci Codex Notebook / Technical Cutaway / Optical Darkfield / Comparative Taxonomic), exact background and ink hex values, line-weight hierarchy (outer contour, internal morphology, leaders), typography roles, and secondary encodings protecting grayscale and color-vision deficiency.
3. **Panel Layout & Visual Devices:** Give exact placement geometry (e.g., `178 mm × 115 mm` or `1200 × 760 px`), reading order (`a`, `b`, `c`), named landmark table with approximate normalized coordinates `(x%, y%)`, and any high-leverage devices (global-to-local zoom bridge, tie glyphs, three-scale reduction).
4. **Copy-Ready Production Assets:**
   - For pure vector or interactive plates: complete, directly saveable SVG or HTML code using semantic layers (`layer-backdrop` through `layer-scale-and-provenance`).
   - For hybrid plates: (a) a single flowing, medium-aware optical art-direction prompt specifying an **unlabeled** specimen on matching uniform ground (zero baked-in text/arrows/scale bars), plus (b) the matching registered SVG overlay scaffold ready to drop over the rendered image.
5. **Caption, Alt Text & Verification Next Steps:** Supply publication-ready caption and alt text, explicitly list the checks that remain unexecuted in chat-only mode (visual inspection at thumbnail/print/high zoom, landmark alignment confirmation, `scripts/inspect_plate.py` run), and give the exact command to validate once saved locally.
