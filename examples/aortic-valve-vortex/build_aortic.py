#!/usr/bin/env python3
"""Generate Lucid Plate Example 3: Aortic Valve Sinus Vortex (Da Vinci Codex Notebook).

Demonstrates the Da Vinci Codex Notebook register:
  - Warm laid rag parchment (#ECE0C9), iron-gall brown-black ink (#2B2118),
    sanguigna red chalk (#852F21), warm sepia-bistre washes, parallel tratteggio
    hatching, and deliberately visible geometric compass construction arcs.
  - Panel a: Unlabeled sanguigna/iron-gall sagittal cutaway of the aortic root
    and Sinuses of Valsalva (specimen.png) seamlessly fused onto the parchment
    sheet with surgical vector landmark leaders and schematic vortex torque arrow.
  - Panel b: Matched-pose Renaissance marginalia phase studies comparing
    1. Peak systole (vortices keep leaflets clear of the wall) vs.
    2. Late-systolic closure (vortices sweep leaflets shut before flow reverses).
  - Panel c: Stylized hemodynamic reference profile (after Leonardo 1513;
    Bellhouse & Talbot 1969; Kvitting et al. 2004) showing ~80% valve closure
    achieved during systolic deceleration before aortic flow crosses zero.

Pure Python 3 stdlib (zero external dependencies).
"""

from __future__ import annotations

import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent

# Stylized single-beat systolic-to-early-diastolic reference profile (0-400 ms).
# Qualitative physiological reference grounded in Bellhouse & Talbot (1969) and
# 4D flow MRI studies (Kvitting et al., 2004); explicitly disclosed as a stylized
# reference profile rather than primary clinical patient measurements.
CYCLE_ROWS = [
    # time_ms, flow_pct_peak, opening_pct_max, phase
    (0, 0, 0, "onset"),
    (25, 38, 68, "opening"),
    (50, 78, 96, "opening"),
    (75, 96, 100, "peak_systole"),
    (100, 100, 100, "peak_systole"),
    (125, 94, 98, "peak_systole"),
    (150, 84, 94, "early_decel"),
    (175, 72, 86, "vortex_closure"),
    (200, 58, 72, "vortex_closure"),
    (225, 42, 54, "vortex_closure"),
    (250, 26, 36, "vortex_closure"),
    (275, 11, 20, "vortex_closure"),
    (300, 0, 4, "closure"),
    (320, -5, 0, "seal_rebound"),
    (350, 0, 0, "diastole"),
    (400, 0, 0, "diastole"),
]


def build_svg() -> str:
    # Canvas: 1440 x 940 user units (at 178 mm print width -> 1 unit = 0.3504 pt;
    # minimum body text = 17.5px = 6.13 pt >= 6.0 pt; minimum stroke = 1.1px = 0.385 pt >= 0.35 pt).
    W, H = 1440, 940

    # Specimen image placement inside Panel a (feathered seamlessly into #ECE0C9 laid parchment)
    img_x, img_y, img_s = 104.0, 184.0, 540.0

    def lm(u_pct: float, v_pct: float) -> tuple[float, float]:
        """Convert normalized (u%, v%) landmark measured on aortic_grid.png to SVG coords."""
        return (img_x + (u_pct / 100.0) * img_s, img_y + (v_pct / 100.0) * img_s)

    # Exact landmarks measured on 5% calibration grid of specimen.png
    pt_aorta = lm(61.4, 18.5)     # ascending aorta elastic wall
    pt_jet = lm(50.0, 34.0)       # central laminar systolic jet
    pt_vortex = lm(63.0, 46.8)    # center of swirling right sinus vortex
    pt_sinus = lm(73.0, 51.0)     # curved right Sinus of Valsalva outer pouch wall
    pt_cusp = lm(43.2, 55.4)      # lower pale belly of left semilunar valve cusp leaflet
    pt_annulus = lm(39.0, 62.0)   # basal cusp attachment hinge (annulus)
    pt_lvot = lm(50.0, 79.0)      # left ventricular outflow tract

    # Dashed sanguigna closing-torque cubic Bezier curling cleanly inside the left eddy
    # pocket above the semilunar cusp leader (>= 27 SVG-unit separation from curve & arrowhead).
    tq_p0 = lm(38.0, 42.6)
    tq_p1 = lm(32.8, 45.2)
    tq_p2 = lm(33.4, 51.0)
    tq_p3 = lm(40.8, 50.8)

    def cubic_bezier(
        p0: tuple[float, float],
        p1: tuple[float, float],
        p2: tuple[float, float],
        p3: tuple[float, float],
        t: float,
    ) -> tuple[float, float]:
        mt = 1.0 - t
        return (
            mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0],
            mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1],
        )

    # Exact leftmost belly point of the closing-torque arc so leader-sanguigna meets the curve with 0.00 gap
    tq_attach = min(
        (cubic_bezier(tq_p0, tq_p1, tq_p2, tq_p3, i / 1000.0) for i in range(1001)),
        key=lambda pt: pt[0],
    )

    # --- Panel c: Hemodynamic closure profile coordinates (0..400 ms, -10..105%) ---
    px0, py0, pw, ph = 816.0, 608.0, 560.0, 202.0
    t_min, t_max = 0.0, 400.0
    v_min, v_max = -10.0, 105.0

    def map_tx(t: float) -> float:
        return px0 + (t - t_min) / (t_max - t_min) * pw

    def map_vy(v: float) -> float:
        return py0 + ph - (v - v_min) / (v_max - v_min) * ph

    flow_pts = " ".join(f"{map_tx(r[0]):.1f},{map_vy(r[1]):.1f}" for r in CYCLE_ROWS)
    open_pts = " ".join(f"{map_tx(r[0]):.1f},{map_vy(r[2]):.1f}" for r in CYCLE_ROWS)

    # Vortex-driven early closure window (160 ms to 300 ms, while aortic flow is still > 0!)
    win_x0 = map_tx(160.0)
    win_x1 = map_tx(300.0)

    grid_svg = []
    for yt in (0, 25, 50, 75, 100):
        yy = map_vy(float(yt))
        cls = "axis-zero" if yt == 0 else "grid-line"
        grid_svg.append(f'<line class="{cls}" x1="{px0:.1f}" y1="{yy:.1f}" x2="{px0+pw:.1f}" y2="{yy:.1f}"/>')
        grid_svg.append(
            f'<text class="tick-text" x="{px0-10:.1f}" y="{yy+5:.1f}" text-anchor="end">{yt}%</text>'
        )
    for xt in (0, 100, 200, 300, 400):
        xx = map_tx(float(xt))
        grid_svg.append(f'<line class="tick-mark" x1="{xx:.1f}" y1="{py0+ph:.1f}" x2="{xx:.1f}" y2="{py0+ph+6:.1f}"/>')
        grid_svg.append(
            f'<text class="tick-text" x="{xx:.1f}" y="{py0+ph+24:.1f}" text-anchor="middle">{xt}</text>'
        )

    # Selected clean markers every 50 ms plus key closure transition points (avoid crowding)
    marker_times = {0, 50, 100, 150, 200, 250, 275, 300, 350, 400}
    marks_svg = []
    for t, fl, op, _ in CYCLE_ROWS:
        if t not in marker_times:
            continue
        cx = map_tx(float(t))
        yf = map_vy(float(fl))
        yo = map_vy(float(op))
        marks_svg.append(
            f'<circle cx="{cx:.1f}" cy="{yf:.1f}" r="4.8" fill="#2B2118" stroke="#ECE0C9" stroke-width="1.4"/>'
        )
        marks_svg.append(
            f'<rect x="{cx-4.3:.1f}" y="{yo-4.3:.1f}" width="8.6" height="8.6" fill="#852F21" stroke="#ECE0C9" stroke-width="1.3"/>'
        )

    def leader(pt: tuple[float, float], elbow: tuple[float, float], end: tuple[float, float]) -> str:
        return (
            f'<polyline class="leader-line" points="{pt[0]:.1f},{pt[1]:.1f} {elbow[0]:.1f},{elbow[1]:.1f} {end[0]:.1f},{end[1]:.1f}"/>'
            f'<circle class="leader-dot" cx="{pt[0]:.1f}" cy="{pt[1]:.1f}" r="4.0"/>'
        )

    # Helper for Panel b Renaissance parallel tratteggio hatching inside schematic vessel walls
    def wall_hatch(x_left: float, x_right: float, y_top: float, y_bot: float, step: float = 9.0) -> str:
        segs = []
        y = y_top + 4.0
        while y < y_bot - 4.0:
            segs.append(f'<line class="hatch-line" x1="{x_left:.1f}" y1="{y:.1f}" x2="{x_right:.1f}" y2="{y-5.0:.1f}"/>')
            y += step
        return "".join(segs)

    # Panel b two matched schematic phase diagrams (centered at x=910 and x=1230, y=338)
    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     xmlns:xlink="http://www.w3.org/1999/xlink"
     viewBox="0 0 {W} {H}"
     width="{W}"
     height="{H}"
     role="img"
     aria-labelledby="plate-title plate-desc">
  <title id="plate-title">Aortic Sinus Vortices Close the Valve Before Blood Flow Reverses</title>
  <desc id="plate-desc">Da Vinci Codex Notebook scientific sheet on warm laid parchment illustrating Leonardo da Vinci's 1513 Sinus of Valsalva discovery in three panels. Panel a pairs an unlabeled sanguigna red-chalk and iron-gall sagittal cutaway of the aortic root with registered vector leaders identifying the ascending aorta, central systolic jet, Sinus of Valsalva pouch, toroidal eddy vortex, semilunar valve cusp, basal cusp attachment, and left ventricular outflow tract, plus a dashed sanguigna schematic arrow showing closing torque behind the leaflet. Panel b presents matched-pose marginalia cross-sections comparing peak systole (where vortices hold cusps off the sinus wall) against late-systolic closure (where expanding sinus vortices sweep leaflets shut before backflow). Panel c plots a stylized cardiac-cycle hemodynamic reference profile across 0 to 400 ms showing valve aperture (dashed sanguigna squares) already roughly 80% closed at 275 ms while forward aortic velocity (solid iron-gall circles) remains positive.</desc>

  <defs>
    <style>
      .plate-bg {{ fill: #ECE0C9; }}
      .rule-hairline {{ stroke: #B8A487; stroke-width: 1.15; fill: none; }}
      .grid-line {{ stroke: #D8C9AD; stroke-width: 1.1; fill: none; }}
      .axis-zero {{ stroke: #7C674E; stroke-width: 1.35; stroke-dasharray: 5 4; fill: none; }}
      .axis-spine {{ stroke: #2B2118; stroke-width: 1.45; fill: none; }}
      .tick-mark {{ stroke: #2B2118; stroke-width: 1.25; fill: none; }}
      .title-text {{ font-family: Georgia, "Times New Roman", serif; font-size: 35px; font-weight: 700; fill: #2B2118; }}
      .folio-tag {{ font-family: Georgia, "Times New Roman", serif; font-size: 17.5px; font-style: italic; fill: #5A4735; }}
      .subtitle-text {{ font-family: Georgia, "Times New Roman", serif; font-size: 17.5px; font-style: italic; fill: #4A3A2B; }}
      .panel-tag {{ font-family: Georgia, "Times New Roman", serif; font-size: 22px; font-weight: 700; fill: #2B2118; }}
      .panel-head {{ font-family: Georgia, "Times New Roman", serif; font-size: 19.5px; font-weight: 700; fill: #2B2118; }}
      .label-primary {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17.5px; font-weight: 600; fill: #2B2118; }}
      .label-sanguigna {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17.5px; font-weight: 700; fill: #852F21; }}
      .label-muted {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17.5px; fill: #4A3A2B; }}
      .tick-text {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17.5px; fill: #3A2C20; }}
      .provenance-text {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17.5px; fill: #4A3A2B; }}
      .leader-line {{ stroke: #2B2118; stroke-width: 1.3; fill: none; }}
      .leader-sanguigna {{ stroke: #852F21; stroke-width: 1.3; fill: none; }}
      .leader-dot {{ fill: #2B2118; stroke: #ECE0C9; stroke-width: 1.6; }}
      .leader-dot-sanguigna {{ fill: #852F21; stroke: #ECE0C9; stroke-width: 1.5; }}
      .compass-arc {{ stroke: #9E8869; stroke-width: 1.1; stroke-dasharray: 4 4; fill: none; }}
      .vessel-wall {{ fill: #DECBA9; stroke: #2B2118; stroke-width: 1.85; }}
      .vessel-lumen {{ fill: #F4ECDC; stroke: none; }}
      .cusp-stroke {{ fill: #F5EEDD; stroke: #2B2118; stroke-width: 2.0; }}
      .hatch-line {{ stroke: #9A7D5E; stroke-width: 1.1; fill: none; }}
      .flow-jet {{ stroke: #2B2118; stroke-width: 1.9; fill: none; }}
      .vortex-arrow {{ stroke: #852F21; stroke-width: 2.1; stroke-dasharray: 5 3; fill: none; }}
      .curve-flow {{ stroke: #2B2118; stroke-width: 2.8; fill: none; }}
      .curve-open {{ stroke: #852F21; stroke-width: 2.7; stroke-dasharray: 8 4; fill: none; }}
      .closure-band {{ fill: #852F21; fill-opacity: 0.11; }}
      .bracket {{ stroke: #852F21; stroke-width: 1.6; fill: none; }}
    </style>
    <marker id="arrow-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.2" markerHeight="6.2" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="#2B2118"/>
    </marker>
    <marker id="arrow-sanguigna" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="#852F21"/>
    </marker>
    <!-- Soft border feather mask blending specimen parchment edges imperceptibly into #ECE0C9 -->
    <radialGradient id="parchment-feather" cx="50%" cy="50%" r="50%">
      <stop offset="82%" stop-color="#FFFFFF" stop-opacity="1"/>
      <stop offset="96%" stop-color="#FFFFFF" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </radialGradient>
    <mask id="specimen-mask">
      <rect x="{img_x:.1f}" y="{img_y:.1f}" width="{img_s:.1f}" height="{img_s:.1f}" fill="url(#parchment-feather)"/>
    </mask>
  </defs>

  <!-- 1. Continuous warm laid parchment field and quiet folio rules -->
  <g id="layer-backdrop">
    <rect id="plate-bg" class="plate-bg" x="0" y="0" width="{W}" height="{H}"/>
    <line class="rule-hairline" x1="48" y1="106" x2="1392" y2="106"/>
    <line class="rule-hairline" x1="736" y1="128" x2="736" y2="858"/>
    <line class="rule-hairline" x1="766" y1="528" x2="1392" y2="528"/>
    <line class="rule-hairline" x1="48" y1="876" x2="1392" y2="876"/>
  </g>

  <!-- 2. Unlabeled sanguigna & iron-gall aortic cutaway + Panel b matched marginalia phase studies -->
  <g id="layer-artwork">
    <title>Sanguigna and iron-gall aortic root cutaway plus matched phase marginalia</title>

    <!-- Primary Leonardo-style cutaway specimen fused seamlessly onto parchment -->
    <image id="aortic-specimen" href="specimen.png" x="{img_x:.1f}" y="{img_y:.1f}" width="{img_s:.1f}" height="{img_s:.1f}"
           preserveAspectRatio="xMidYMid meet" mask="url(#specimen-mask)"/>

    <!-- Panel b · Study 1: Peak Systole (matched vertical pose, leaflets held off wall by twin vortices) -->
    <g id="phase-1-systole" transform="translate(918, 336)">
      <title>Schematic phase 1: peak systole open valve with sinus vortices</title>
      <!-- Faint compass construction circle & vertical centerline (authentic Codex geometry) -->
      <circle class="compass-arc" cx="0" cy="-4" r="76"/>
      <line class="compass-arc" x1="0" y1="-116" x2="0" y2="112"/>
      <!-- Outer cut vessel wall + rounded Sinus of Valsalva pouches -->
      <path class="vessel-wall" d="M -46,-106 L -46,-62 C -84,-42 -84,26 -46,48 L -46,104 L -32,104 L -32,44 C -68,24 -68,-38 -32,-56 L -32,-106 Z"/>
      <path class="vessel-wall" d="M 46,-106 L 46,-62 C 84,-42 84,26 46,48 L 46,104 L 32,104 L 32,44 C 68,24 68,-38 32,-56 L 32,-106 Z"/>
      <!-- Interior lumen wash -->
      <path class="vessel-lumen" d="M -31,-105 L -31,-56 C -67,-38 -67,24 -31,44 L -31,103 L 31,103 L 31,44 C 67,24 67,-38 31,-56 L 31,-105 Z"/>
      {wall_hatch(-45, -33, -102, -62)}
      {wall_hatch(33, 45, -102, -62)}
      {wall_hatch(-45, -33, 52, 100)}
      {wall_hatch(33, 45, 52, 100)}
      <!-- Open semilunar cusps curving upward, held clearly away from sinus wall by eddies -->
      <path class="cusp-stroke" d="M -31,42 Q -22,6 -24,-34 Q -32,-6 -31,42 Z"/>
      <path class="cusp-stroke" d="M 31,42 Q 22,6 24,-34 Q 32,-6 31,42 Z"/>
      <!-- Central upward systolic jet arrows -->
      <path class="flow-jet" d="M -8,86 L -8,-84" marker-end="url(#arrow-ink)"/>
      <path class="flow-jet" d="M 8,86 L 8,-84" marker-end="url(#arrow-ink)"/>
      <!-- Twin schematic sanguigna vortices spinning cleanly inside left & right sinus pockets -->
      <path class="vortex-arrow" d="M -36,-38 C -58,-32 -60,8 -40,14 C -34,15 -34,4 -41,-5" marker-end="url(#arrow-sanguigna)"/>
      <path class="vortex-arrow" d="M 36,-38 C 58,-32 60,8 40,14 C 34,15 34,4 41,-5" marker-end="url(#arrow-sanguigna)"/>
    </g>

    <!-- Panel b · Study 2: Late-Systolic Vortex Closure (exact same geometry, cusps swept smoothly shut) -->
    <g id="phase-2-closure" transform="translate(1232, 336)">
      <title>Schematic phase 2: late-systolic vortex-driven smooth valve closure</title>
      <circle class="compass-arc" cx="0" cy="-4" r="76"/>
      <line class="compass-arc" x1="0" y1="-116" x2="0" y2="112"/>
      <path class="vessel-wall" d="M -46,-106 L -46,-62 C -84,-42 -84,26 -46,48 L -46,104 L -32,104 L -32,44 C -68,24 -68,-38 -32,-56 L -32,-106 Z"/>
      <path class="vessel-wall" d="M 46,-106 L 46,-62 C 84,-42 84,26 46,48 L 46,104 L 32,104 L 32,44 C 68,24 68,-38 32,-56 L 32,-106 Z"/>
      <path class="vessel-lumen" d="M -31,-105 L -31,-56 C -67,-38 -67,24 -31,44 L -31,103 L 31,103 L 31,44 C 67,24 67,-38 31,-56 L 31,-105 Z"/>
      {wall_hatch(-45, -33, -102, -62)}
      {wall_hatch(33, 45, -102, -62)}
      {wall_hatch(-45, -33, 52, 100)}
      {wall_hatch(33, 45, 52, 100)}
      <!-- Closed/coapting semilunar cusps swept cleanly together at centerline -->
      <path class="cusp-stroke" d="M -31,42 Q -12,18 -2,-16 Q -18,8 -31,42 Z"/>
      <path class="cusp-stroke" d="M 31,42 Q 12,18 2,-16 Q 18,8 31,42 Z"/>
      <!-- Weakening residual upward flow above closed cusps -->
      <path class="flow-jet" d="M 0,-42 L 0,-84" marker-end="url(#arrow-ink)"/>
      <!-- Expanding vortices sweeping inward behind both leaflets to seal cleanly -->
      <path class="vortex-arrow" d="M -34,-44 C -58,-30 -56,14 -18,10" marker-end="url(#arrow-sanguigna)"/>
      <path class="vortex-arrow" d="M 34,-44 C 58,-30 56,14 18,10" marker-end="url(#arrow-sanguigna)"/>
    </g>
  </g>

  <!-- 3. Panel c: Quantitative hemodynamic reference profile -->
  <g id="layer-data-marks">
    <title>Stylized cardiac-cycle flow velocity and valve opening profile</title>

    <!-- Highlighted vortex-driven early closure window (160-300 ms while forward flow > 0) -->
    <rect class="closure-band" x="{win_x0:.1f}" y="{py0:.1f}" width="{win_x1-win_x0:.1f}" height="{ph:.1f}"/>

    {''.join(grid_svg)}
    <line class="axis-spine" x1="{px0:.1f}" y1="{py0:.1f}" x2="{px0:.1f}" y2="{py0+ph:.1f}"/>
    <line class="axis-spine" x1="{px0:.1f}" y1="{py0+ph:.1f}" x2="{px0+pw:.1f}" y2="{py0+ph:.1f}"/>

    <!-- Vertical dashed marker at 275 ms illustrating ~80% closure while forward flow is still positive (+11%) -->
    <line stroke="#852F21" stroke-width="1.2" stroke-dasharray="3 3" x1="{map_tx(275.0):.1f}" y1="{py0:.1f}" x2="{map_tx(275.0):.1f}" y2="{map_vy(0.0):.1f}"/>

    <polyline id="curve-flow" class="curve-flow" points="{flow_pts}"/>
    <polyline id="curve-open" class="curve-open" points="{open_pts}"/>
    {''.join(marks_svg)}
  </g>

  <!-- 4. Landmark leaders and schematic closing-torque indicator on Panel a -->
  <g id="layer-landmarks-and-brackets">
    <title>Anatomical leaders and schematic vortex closing torque</title>

    <!-- Dashed sanguigna closing-torque vector curling behind the left cusp -->
    <path class="vortex-arrow"
          d="M {tq_p0[0]:.1f},{tq_p0[1]:.1f} C {tq_p1[0]:.1f},{tq_p1[1]:.1f} {tq_p2[0]:.1f},{tq_p2[1]:.1f} {tq_p3[0]:.1f},{tq_p3[1]:.1f}"
          marker-end="url(#arrow-sanguigna)"/>
    <polyline class="leader-sanguigna" points="{tq_attach[0]:.1f},{tq_attach[1]:.1f} 194.0,{tq_attach[1]:.1f}"/>
    <circle class="leader-dot-sanguigna" cx="{tq_attach[0]:.1f}" cy="{tq_attach[1]:.1f}" r="3.6"/>

    <!-- Surgical iron-gall leaders anchored cleanly on measured landmarks -->
    {leader(pt_aorta, (486.0, pt_aorta[1]), (516.0, pt_aorta[1]))}
    {leader(pt_jet, (242.0, pt_jet[1]), (214.0, pt_jet[1]))}
    {leader(pt_vortex, (518.0, 410.0), (546.0, 410.0))}
    {leader(pt_sinus, (532.0, 478.0), (558.0, 478.0))}
    {leader(pt_cusp, (246.0, 534.0), (218.0, 534.0))}
    {leader(pt_annulus, (254.0, 608.0), (222.0, 608.0))}
    {leader(pt_lvot, (486.0, pt_lvot[1]), (522.0, pt_lvot[1]))}

    <!-- Panel c orthogonal bracket showing ~80% aperture closed before flow hits zero (275 ms) -->
    <path class="bracket" d="M {map_tx(275.0)+8:.1f},{map_vy(100.0):.1f} L {map_tx(275.0)+18:.1f},{map_vy(100.0):.1f} L {map_tx(275.0)+18:.1f},{map_vy(20.0):.1f} L {map_tx(275.0)+8:.1f},{map_vy(20.0):.1f}"/>
  </g>

  <!-- 5. Crisp modern readable typography (zero illegible mirror-script) -->
  <g id="layer-labels-and-leaders">
    <title>Editable folio headings, anatomical leaders, and direct data labels</title>

    <text class="title-text" x="48" y="54">Aortic sinus vortices close the valve before blood reverses</text>
    <text class="folio-tag" x="1392" y="52" text-anchor="end">Codex Study · RL 19082r lineage</text>
    <text class="subtitle-text" x="48" y="86">Leonardo da Vinci's 1513 Sinus of Valsalva hydraulic mechanism · Sanguigna &amp; iron-gall cutaway with phase study</text>

    <!-- Panel a header & anatomical callouts -->
    <text class="panel-tag" x="48" y="146">a</text>
    <text class="panel-head" x="72" y="146">Sagittal cutaway of aortic root &amp; eddy pockets</text>
    <text class="label-muted" x="708" y="146" text-anchor="end">Schematic folio</text>

    <text class="label-primary" x="524" y="290">Ascending aorta</text>
    <text class="label-muted" x="524" y="310">elastic vessel wall</text>

    <text class="label-primary" x="206" y="366" text-anchor="end">Central</text>
    <text class="label-primary" x="206" y="386" text-anchor="end">systolic jet</text>

    <text class="label-sanguigna" x="186" y="{tq_attach[1]-2.0:.1f}" text-anchor="end">Closing torque</text>
    <text class="label-muted" x="186" y="{tq_attach[1]+18.0:.1f}" text-anchor="end">(schematic eddy)</text>

    <text class="label-primary" x="210" y="532" text-anchor="end">Semilunar</text>
    <text class="label-primary" x="210" y="552" text-anchor="end">valve cusp</text>

    <text class="label-primary" x="214" y="606" text-anchor="end">Cusp hinge</text>
    <text class="label-muted" x="214" y="626" text-anchor="end">(annulus base)</text>

    <text class="label-sanguigna" x="554" y="408">Toroidal vortex</text>
    <text class="label-muted" x="554" y="428">recirculating eddy</text>

    <text class="label-primary" x="566" y="476">Sinus of Valsalva</text>
    <text class="label-muted" x="566" y="496">bulbous root pouch</text>

    <text class="label-primary" x="530" y="610">Ventricular</text>
    <text class="label-primary" x="530" y="630">outflow tract</text>

    <text class="label-muted" x="48" y="838">AI-assisted red-chalk &amp; ink base with registered vector callouts; not to physical scale.</text>

    <!-- Panel b marginalia phase headings & annotations -->
    <text class="panel-tag" x="766" y="146">b</text>
    <text class="panel-head" x="790" y="146">Matched phase marginalia (schematic section)</text>

    <text class="label-primary" x="918" y="474" text-anchor="middle">1 · Peak systole (open)</text>
    <text class="label-muted" x="918" y="496" text-anchor="middle">Eddies hold cusps off wall</text>

    <text class="label-primary" x="1232" y="474" text-anchor="middle">2 · Late systole (closing)</text>
    <text class="label-muted" x="1232" y="496" text-anchor="middle">Vortices sweep cusps shut</text>

    <!-- Panel c hemodynamic curve labels -->
    <text class="panel-tag" x="766" y="566">c</text>
    <text class="panel-head" x="790" y="566">Early valve closure during forward flow</text>
    <text class="label-muted" x="1392" y="566" text-anchor="end">Reference profile</text>

    <text class="label-muted" x="{px0+pw/2:.1f}" y="854" text-anchor="middle">Time from systolic onset (ms)</text>
    <text class="label-sanguigna" x="{(win_x0+win_x1)/2:.1f}" y="{py0-10:.1f}" text-anchor="middle">Vortex closure window</text>

    <circle cx="{map_tx(108.0)+5:.1f}" cy="{map_vy(52.0)-6:.1f}" r="4.8" fill="#2B2118" stroke="#ECE0C9" stroke-width="1.2"/>
    <text class="label-primary" x="{map_tx(108.0)+16:.1f}" y="{map_vy(52.0):.1f}">Aortic flow</text>
    <text class="label-muted" x="{map_tx(108.0)+16:.1f}" y="{map_vy(38.0):.1f}">(% peak vel.)</text>

    <text class="label-sanguigna" x="{map_tx(306.0):.1f}" y="{map_vy(66.0):.1f}">~80% closed</text>
    <text class="label-muted" x="{map_tx(306.0):.1f}" y="{map_vy(52.0):.1f}">while flow &gt; 0</text>
    <rect x="{map_tx(306.0):.1f}" y="{map_vy(22.0)-10:.1f}" width="8.6" height="8.6" fill="#852F21" stroke="#ECE0C9" stroke-width="1.1"/>
    <text class="label-sanguigna" x="{map_tx(306.0)+15:.1f}" y="{map_vy(22.0):.1f}">Valve aperture</text>
  </g>

  <!-- 6. Provenance & epistemic disclosure footer -->
  <g id="layer-scale-and-provenance">
    <title>Epistemic disclosures and historical references</title>
    <text class="provenance-text" x="48" y="910">Epistemic status: Schematic cutaway &amp; vortex arrows (a–b); stylized physiological reference cycle (c).</text>
    <text class="provenance-text" x="1392" y="910" text-anchor="end">Leonardo (1513); Bellhouse &amp; Talbot (1969) · Lucid Plate</text>
  </g>
</svg>
"""
    return svg


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "hemodynamic_cycle.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["time_ms", "aortic_flow_pct_peak", "valve_opening_pct_max", "phase"])
        w.writerows(CYCLE_ROWS)

    svg = build_svg()
    (OUT / "plate.svg").write_text(svg, encoding="utf-8", newline="\n")

    # Strip XML declaration for valid HTML5 inline SVG embedding
    svg_html = svg.split("\n", 1)[1] if svg.startswith("<?xml") else svg
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lucid Plate · Aortic Sinus Vortex (Da Vinci Codex Notebook)</title>
<style>
  body {{ margin: 0; background: #DFD1B5; display: grid; place-items: center; min-height: 100vh; padding: 20px; box-sizing: border-box; }}
  svg {{ width: 100%; max-width: 1440px; height: auto; box-shadow: 0 18px 54px rgba(43,33,24,0.22); border-radius: 6px; }}
</style>
</head>
<body>
{svg_html}
</body>
</html>
"""
    (OUT / "plate.html").write_text(html, encoding="utf-8", newline="\n")

    (OUT / "caption.txt").write_text(
        "Aortic valve closure driven by Sinus of Valsalva vortices (Leonardo da Vinci, 1513). "
        "(a) Hybrid Da Vinci Codex Notebook sagittal cutaway of the human aortic root pairing an unlabeled AI-assisted "
        "sanguigna red-chalk and iron-gall pen drawing with registered vector leaders identifying the ascending aorta, "
        "central systolic jet, bulbous Sinuses of Valsalva, recirculating toroidal eddy vortices, semilunar valve cusps, "
        "basal cusp hinge, and ventricular outflow tract; dashed sanguigna arrow marks schematic inward closing torque. "
        "(b) Matched-pose schematic marginalia contrasting peak systole (where vortices hold open leaflets clear of the "
        "aortic wall) with late-systolic closure (where expanding vortices sweep cusps smoothly shut). "
        "(c) Stylized single-beat hemodynamic reference profile (after Bellhouse & Talbot 1969; Kvitting et al. 2004; "
        "reference curves rather than primary clinical recordings) showing valve opening (dashed sanguigna squares) already "
        "~80% closed by 275 ms while forward aortic velocity (solid iron-gall circles) remains positive. "
        "Cutaway artwork is schematic and carries no physical scale bar.\n",
        encoding="utf-8",
        newline="\n",
    )
    (OUT / "alt.txt").write_text(
        "Warm laid-parchment three-panel Da Vinci Codex Notebook scientific sheet explaining how Sinuses of Valsalva vortices "
        "close the aortic valve smoothly. Left panel shows a vertical red-chalk and iron-gall sagittal cutaway of the aortic "
        "root with swirling vortex streamlines inside two rounded pouches behind thin valve cusps, annotated by crisp vector "
        "leaders. Upper-right panel displays two matched schematic phase cross-sections with faint compass circles and parallel "
        "wall hatching: peak systole on the left with open cusps and spinning sinus eddies, and late systole on the right with "
        "expanding eddies sweeping both leaflets shut. Lower-right panel plots a stylized 0 to 400 millisecond cardiac cycle "
        "showing valve aperture dropping roughly 80 percent closed by 275 milliseconds while forward aortic flow is still positive.\n",
        encoding="utf-8",
        newline="\n",
    )
    print("Built aortic-valve-vortex Da Vinci Codex Notebook plate cleanly.")


if __name__ == "__main__":
    main()
