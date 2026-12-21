#!/usr/bin/env python3
"""Generate Lucid Plate Example 2: Chambered Nautilus Hydrostatic Buoyancy (Hybrid Plate).

Combines an unlabeled museum-grade painted sagittal cutaway specimen (specimen.png)
with a registered precision SVG overlay carrying:
  - Panel a: Exact landmark-anchored anatomical leaders and schematic osmotic transport arrows
  - Panel b: Stylized physiological buoyancy profile (after Denton & Gilpin-Brown 1966; Ward 1987)
             with a Global-to-Local Zoom Bridge from all 30 chambers into active chambers 22-30
             and operative minimal chamber state glyphs on the master ruler
  - Panel c: Three-scale progressive reduction strip (overview glyph -> siphuncle osmotic detail -> axis key)

Pure Python 3 stdlib (zero external dependencies).
"""

from __future__ import annotations

import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent

# Stylized physiological reference profile across 30 chambers (1 = oldest inner whorl,
# 30 = newest freshly sealed chamber adjacent to body chamber).
# Grounded qualitatively in Denton & Gilpin-Brown (1966) and Ward (1987); explicitly
# disclosed as a stylized physiological reference profile, not primary specimen data.
PROFILE_ROWS = [
    (1, 2, 86, "mature"), (2, 2, 86, "mature"), (3, 2, 86, "mature"), (4, 2, 86, "mature"),
    (5, 2, 86, "mature"), (6, 2, 86, "mature"), (7, 3, 86, "mature"), (8, 3, 86, "mature"),
    (9, 3, 86, "mature"), (10, 3, 85, "mature"), (11, 3, 85, "mature"), (12, 3, 85, "mature"),
    (13, 4, 85, "mature"), (14, 4, 85, "mature"), (15, 4, 85, "mature"), (16, 4, 85, "mature"),
    (17, 4, 85, "mature"), (18, 5, 84, "mature"), (19, 5, 84, "mature"), (20, 5, 84, "mature"),
    (21, 6, 84, "mature"),
    # Active emptying window (chambers 22-30)
    (22, 6, 84, "active"),
    (23, 8, 83, "active"),
    (24, 11, 82, "active"),
    (25, 16, 80, "active"),
    (26, 24, 77, "active"),
    (27, 37, 72, "active"),
    (28, 53, 64, "active_meniscus"),
    (29, 75, 48, "active_meniscus"),
    (30, 92, 28, "active_meniscus"),
]


def build_svg() -> str:
    # Canvas: 1440 x 940 user units (at 178 mm print width -> 1 unit = 0.3504 pt;
    # minimum body text = 17.5px = 6.13 pt >= 6.0 pt; minimum effective stroke >= 0.38 pt >= 0.35 pt).
    # Background #F8F4E8 matches specimen.png corner pixels identically for seamless plate fusion.
    W, H = 1440, 940

    # Specimen image placement inside Panel a (exact 1:1 square)
    img_x, img_y, img_s = 116.0, 206.0, 492.0

    def lm(u_pct: float, v_pct: float) -> tuple[float, float]:
        """Convert normalized (u%, v%) landmark measured on nautilus_v3_grid.png to SVG coords."""
        return (img_x + (u_pct / 100.0) * img_s, img_y + (v_pct / 100.0) * img_s)

    # Exact anatomical landmarks measured on 5% calibration grid of v3 specimen
    pt_dorsal = lm(47.0, 11.2)      # dorsal aragonite shell ridge
    pt_septum = lm(35.1, 20.5)      # centered directly on bright curved septum wall
    pt_siphuncle = lm(48.5, 22.8)   # centered directly inside pale-ivory siphuncle tube
    pt_meniscus = lm(64.5, 35.5)    # center of luminous middle liquid meniscus (Ch. 29)
    pt_body = lm(74.5, 68.0)        # open living body chamber
    pt_dry = lm(20.5, 51.0)         # dry mature gas chamber (left outer whorl)
    pt_whorl = lm(42.0, 52.2)       # tight inner juvenile whorls
    pt_siph_out = lm(76.2, 50.6)    # siphuncle tube emerging into body chamber

    # --- Panel b: Global-to-Local Zoom Bridge (Chambers 1-30 -> zoomed 22-30) ---
    mx0, mx1, my = 808.0, 1372.0, 212.0
    m_span_x0 = mx0 + (22 - 1) / (30 - 1) * (mx1 - mx0)
    m_span_x1 = mx1

    px0, py0, pw, ph = 808.0, 264.0, 564.0, 224.0
    ch_min, ch_max = 22.0, 30.0

    def map_cx(ch: float) -> float:
        return px0 + (ch - ch_min) / (ch_max - ch_min) * pw

    def map_cy(pct: float) -> float:
        return py0 + ph - (pct / 100.0) * ph

    active_rows = [r for r in PROFILE_ROWS if r[0] >= 22]
    liq_pts = " ".join(f"{map_cx(r[0]):.1f},{map_cy(r[1]):.1f}" for r in active_rows)
    gas_pts = " ".join(f"{map_cx(r[0]):.1f},{map_cy(r[2]):.1f}" for r in active_rows)

    # Shaded active band extends generously past Ch. 30's highlight halo so nothing overhangs
    band_x0 = map_cx(27.55)
    band_x1 = map_cx(30.0) + 16.0

    grid_svg = []
    for yt in (0, 25, 50, 75, 100):
        yy = map_cy(float(yt))
        cls = "axis-ref" if yt == 100 else "grid-line"
        grid_svg.append(f'<line class="{cls}" x1="{px0:.1f}" y1="{yy:.1f}" x2="{band_x1:.1f}" y2="{yy:.1f}"/>')
        grid_svg.append(
            f'<text class="tick-text" x="{px0-10:.1f}" y="{yy+5:.1f}" text-anchor="end">{yt}%</text>'
        )
    for ch in range(22, 31):
        xx = map_cx(float(ch))
        grid_svg.append(f'<line class="tick-mark" x1="{xx:.1f}" y1="{py0+ph:.1f}" x2="{xx:.1f}" y2="{py0+ph+6:.1f}"/>')
        grid_svg.append(
            f'<text class="tick-text" x="{xx:.1f}" y="{py0+ph+24:.1f}" text-anchor="middle">{ch}</text>'
        )

    marks_svg = []
    for ch, liq, gas, zone in active_rows:
        cx = map_cx(float(ch))
        yl = map_cy(float(liq))
        yg = map_cy(float(gas))
        # At Ch. 28: liq=53% (y=369.3, halo top=360.8), gas=64% (y=344.6, sq bot=349.1) -> >11px crisp gap!
        # At Ch. 30: liq=92% (y=281.9, halo top=273.4 vs 100% line y=264.0) -> >9px crisp gap!
        if zone == "active_meniscus":
            marks_svg.append(
                f'<circle cx="{cx:.1f}" cy="{yl:.1f}" r="8.5" fill="none" stroke="#A86F0A" stroke-width="1.8"/>'
            )
        marks_svg.append(
            f'<circle cx="{cx:.1f}" cy="{yl:.1f}" r="5.0" fill="#1C3A56" stroke="#F8F4E8" stroke-width="1.4"/>'
        )
        marks_svg.append(
            f'<rect x="{cx-4.4:.1f}" y="{yg-4.4:.1f}" width="8.8" height="8.8" fill="#993052" stroke="#F8F4E8" stroke-width="1.4"/>'
        )

    def leader(pt: tuple[float, float], elbow: tuple[float, float], end: tuple[float, float]) -> str:
        return (
            f'<polyline class="leader-line" points="{pt[0]:.1f},{pt[1]:.1f} {elbow[0]:.1f},{elbow[1]:.1f} {end[0]:.1f},{end[1]:.1f}"/>'
            f'<circle class="leader-dot" cx="{pt[0]:.1f}" cy="{pt[1]:.1f}" r="4.0"/>'
        )

    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     xmlns:xlink="http://www.w3.org/1999/xlink"
     viewBox="0 0 {W} {H}"
     width="{W}"
     height="{H}"
     role="img"
     aria-labelledby="plate-title plate-desc">
  <title id="plate-title">Chambered Nautilus Regulates Buoyancy by Osmotic Salt Pumping in Newest Chambers</title>
  <desc id="plate-desc">Hybrid naturalist and editorial scientific plate of Nautilus pompilius in three panels. Panel a pairs an unlabeled painted sagittal shell cutaway with registered vector leaders identifying the dorsal aragonite shell, curved nacreous septum, continuous central siphuncle cord, three newest chambers holding progressive cameral liquid menisci (Ch. 28 to 30), dry mature gas chambers, juvenile whorls, and open living body chamber, plus dashed carmine schematic osmotic transport arrows. Panel b shows a stylized physiological buoyancy profile (after Denton and Gilpin-Brown 1966; Ward 1987) using a global-to-local zoom bridge from all 30 chambers into active chambers 22 to 30, where cameral liquid drops from 92% to 6% while internal gas diffuses passively to a sub-atmospheric 84% of 1 atm. Panel c illustrates three-scale progressive reduction from an overview shell icon to a schematic siphuncle-septum osmotic cross-section and minimal axis key glyphs echoed on Panel b.</desc>

  <defs>
    <style>
      .plate-bg {{ fill: #F8F4E8; }}
      .rule-hairline {{ stroke: #C9C0AC; stroke-width: 1.15; fill: none; }}
      .grid-line {{ stroke: #E2DAC9; stroke-width: 1.1; fill: none; }}
      .axis-ref {{ stroke: #8F8571; stroke-width: 1.25; stroke-dasharray: 5 4; fill: none; }}
      .axis-spine {{ stroke: #3A3127; stroke-width: 1.45; fill: none; }}
      .tick-mark {{ stroke: #3A3127; stroke-width: 1.25; fill: none; }}
      .title-text {{ font-family: Georgia, "Times New Roman", serif; font-size: 35px; font-weight: 700; fill: #231C16; }}
      .subtitle-text {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17.5px; fill: #4E453B; }}
      .panel-tag {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 21px; font-weight: 700; fill: #231C16; }}
      .panel-head {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 19px; font-weight: 600; fill: #231C16; }}
      .label-primary {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17.5px; font-weight: 600; fill: #231C16; }}
      .label-navy {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17.5px; font-weight: 700; fill: #1C3A56; }}
      .label-carmine {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17.5px; font-weight: 700; fill: #993052; }}
      .label-ochre {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17.5px; font-weight: 700; fill: #7E5004; }}
      .label-muted {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17.5px; fill: #4E453B; }}
      .tick-text {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17.5px; fill: #3E352C; }}
      .provenance-text {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17.5px; fill: #4A4137; }}
      .leader-line {{ stroke: #2C221A; stroke-width: 1.3; fill: none; }}
      .leader-carmine {{ stroke: #993052; stroke-width: 1.25; fill: none; }}
      .leader-dot {{ fill: #2C221A; stroke: #F8F4E8; stroke-width: 1.6; }}
      .curve-liquid {{ stroke: #1C3A56; stroke-width: 2.8; fill: none; }}
      .curve-gas {{ stroke: #993052; stroke-width: 2.6; stroke-dasharray: 8 4; fill: none; }}
      .zoom-bridge {{ stroke: #7C7260; stroke-width: 1.2; fill: none; }}
      .master-bar {{ stroke: #8F8571; stroke-width: 2.2; fill: none; }}
      .master-span {{ stroke: #1C3A56; stroke-width: 5.2; fill: none; }}
      .active-band {{ fill: #A86F0A; fill-opacity: 0.10; }}
      .schematic-flow {{ stroke: #993052; stroke-width: 2.1; stroke-dasharray: 5 3; fill: none; }}
      .vec-inner {{ stroke: #695B4D; stroke-width: 1.45; fill: none; }}
    </style>
    <marker id="arrow-carmine" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="#993052"/>
    </marker>
  </defs>

  <!-- 1. Seamless archival cotton-rag backdrop and hairline structure -->
  <g id="layer-backdrop">
    <rect id="plate-bg" class="plate-bg" x="0" y="0" width="{W}" height="{H}"/>
    <line class="rule-hairline" x1="48" y1="106" x2="1392" y2="106"/>
    <line class="rule-hairline" x1="726" y1="128" x2="726" y2="856"/>
    <line class="rule-hairline" x1="758" y1="564" x2="1392" y2="564"/>
    <line class="rule-hairline" x1="48" y1="876" x2="1392" y2="876"/>
  </g>

  <!-- 2. Unlabeled painted natural-history cutaway + Panel c schematic vector drawings -->
  <g id="layer-artwork">
    <title>Painted Nautilus pompilius sagittal cutaway and three-scale schematic drawings</title>
    <image id="nautilus-specimen" href="specimen.png" x="{img_x:.1f}" y="{img_y:.1f}" width="{img_s:.1f}" height="{img_s:.1f}" preserveAspectRatio="xMidYMid meet"/>

    <!-- Panel c · Scale 1: Overview orientation silhouette (scaled stroke clears 0.35 pt) -->
    <g id="scale-1-overview" transform="translate(848, 692) scale(0.84)">
      <title>Overview orientation glyph</title>
      <path d="M 48,18 C 48,-24 14,-54 -28,-50 C -64,-46 -88,-16 -86,20 C -84,54 -56,78 -20,76 C 4,74 18,62 24,52 C 34,64 52,78 72,82 C 80,54 74,26 48,18 Z"
            fill="#EDE6D6" stroke="#2C221A" stroke-width="2.2"/>
      <path d="M -22,12 C -22,2 -14,-6 -4,-4 C 6,-2 12,8 8,20 C 4,34 -12,42 -28,38 C -48,34 -58,14 -52,-8 C -46,-28 -22,-38 2,-32 C 26,-26 42,-4 44,18"
            class="vec-inner"/>
      <circle cx="14" cy="-16" r="15" fill="#A86F0A" fill-opacity="0.22" stroke="#A86F0A" stroke-width="2.2"/>
    </g>

    <!-- Panel c · Scale 2: Isolated siphuncle-septum osmotic mechanism (schematic cross-section) -->
    <g id="scale-2-siphuncle" transform="translate(1098, 696)">
      <title>Schematic siphuncle osmotic transport detail</title>
      <rect x="-112" y="-58" width="224" height="116" rx="4" fill="#EFE9DB" stroke="#B7AD99" stroke-width="1.3"/>
      <path d="M -112,-58 L -14,-58 Q 10,0 -14,58 L -112,58 Z" fill="#C9DCE0" fill-opacity="0.65"/>
      <path d="M -18,-58 Q 2,-32 -2,-16 L 10,-16 Q 14,-32 -6,-58 Z" fill="#D9CCB4" stroke="#2C221A" stroke-width="1.6"/>
      <path d="M -2,16 Q 2,32 -18,58 L -6,58 Q 14,32 10,16 Z" fill="#D9CCB4" stroke="#2C221A" stroke-width="1.6"/>
      <rect x="-112" y="-12" width="224" height="24" fill="#E6D2C6" stroke="#2C221A" stroke-width="1.7"/>
      <line x1="-112" y1="-6" x2="112" y2="-6" stroke="#993052" stroke-width="1.2" stroke-dasharray="3 3"/>
      <line x1="-112" y1="6" x2="112" y2="6" stroke="#993052" stroke-width="1.2" stroke-dasharray="3 3"/>
      <path class="schematic-flow" d="M -66,-33 L -66,-16" marker-end="url(#arrow-carmine)"/>
      <path class="schematic-flow" d="M -66,42 L -66,18" marker-end="url(#arrow-carmine)"/>
      <path class="schematic-flow" d="M -38,0 L 74,0" marker-end="url(#arrow-carmine)"/>
      <line class="leader-carmine" x1="56" y1="28" x2="56" y2="12"/>
    </g>

    <!-- Panel c · Scale 3: Stripped minimal axis/row glyph keys (echoed operatively on Panel b) -->
    <g id="scale-3-glyphs" transform="translate(1272, 650)">
      <title>Minimal chamber state key glyphs</title>
      <path d="M 0,0 C 18,-10 36,-10 54,0 L 46,34 C 32,26 22,26 8,34 Z" fill="#BFD6DC" stroke="#1C3A56" stroke-width="1.9"/>
      <path d="M 5,15 Q 27,22 49,15" fill="none" stroke="#1C3A56" stroke-width="1.5"/>
      <path d="M 0,68 C 18,58 36,58 54,68 L 46,102 C 32,94 22,94 8,102 Z" fill="#FAF7EE" stroke="#2C221A" stroke-width="1.9"/>
    </g>
  </g>

  <!-- 3. Quantitative buoyancy profile with Global-to-Local Zoom Bridge & operative key glyphs -->
  <g id="layer-data-marks">
    <title>Chambered nautilus liquid fraction and gas pressure profile</title>

    <!-- Global master ruler: all 30 chambers (1 -> 30) with operative Dry & Liquid axis glyphs -->
    <line class="master-bar" x1="{mx0:.1f}" y1="{my:.1f}" x2="{mx1:.1f}" y2="{my:.1f}"/>
    <line class="master-span" x1="{m_span_x0:.1f}" y1="{my:.1f}" x2="{m_span_x1:.1f}" y2="{my:.1f}"/>
    <line class="tick-mark" x1="{mx0:.1f}" y1="{my-5:.1f}" x2="{mx0:.1f}" y2="{my+5:.1f}"/>
    <line class="tick-mark" x1="{m_span_x0:.1f}" y1="{my-6:.1f}" x2="{m_span_x0:.1f}" y2="{my+6:.1f}"/>
    <line class="tick-mark" x1="{mx1:.1f}" y1="{my-6:.1f}" x2="{mx1:.1f}" y2="{my+6:.1f}"/>

    <!-- Operative minimal Dry glyph beside Ch. 1 and Liquid glyph beside Ch. 30 -->
    <g id="axis-key-dry" transform="translate(778, 203)">
      <path d="M 0,2 C 7,-2 14,-2 21,2 L 18,15 C 12,12 9,12 3,15 Z" fill="#FAF7EE" stroke="#2C221A" stroke-width="1.4"/>
    </g>
    <g id="axis-key-liquid" transform="translate(1379, 203)">
      <path d="M 0,2 C 7,-2 14,-2 21,2 L 18,15 C 12,12 9,12 3,15 Z" fill="#BFD6DC" stroke="#1C3A56" stroke-width="1.4"/>
      <path d="M 2,8 Q 10.5,11 19,8" fill="none" stroke="#1C3A56" stroke-width="1.2"/>
    </g>

    <!-- Hairline zoom bridge fanning down to local axis (Ch. 22-30) -->
    <line class="zoom-bridge" x1="{m_span_x0:.1f}" y1="{my+5:.1f}" x2="{px0:.1f}" y2="{py0:.1f}"/>
    <line class="zoom-bridge" x1="{m_span_x1:.1f}" y1="{my+5:.1f}" x2="{px0+pw:.1f}" y2="{py0:.1f}"/>

    <!-- Highlight band for active meniscus chambers 28-30 -->
    <rect class="active-band" x="{band_x0:.1f}" y="{py0:.1f}" width="{band_x1-band_x0:.1f}" height="{ph:.1f}"/>

    <!-- Local plot grid & axes -->
    {''.join(grid_svg)}
    <line class="axis-spine" x1="{px0:.1f}" y1="{py0:.1f}" x2="{px0:.1f}" y2="{py0+ph:.1f}"/>
    <line class="axis-spine" x1="{px0:.1f}" y1="{py0+ph:.1f}" x2="{band_x1:.1f}" y2="{py0+ph:.1f}"/>

    <!-- Curves beneath marks -->
    <polyline id="curve-liquid" class="curve-liquid" points="{liq_pts}"/>
    <polyline id="curve-gas" class="curve-gas" points="{gas_pts}"/>
    {''.join(marks_svg)}
  </g>

  <!-- 4. Landmark leaders, ochre continuity highlight, and schematic flow arrows -->
  <g id="layer-landmarks-and-brackets">
    <title>Anatomical leaders and schematic osmotic extraction arrows</title>

    <!-- Soft ochre highlight ellipse framing all three blue-teal liquid chambers (Ch. 28-30) -->
    <ellipse cx="{lm(66.5, 39.2)[0]:.1f}" cy="{lm(66.5, 39.2)[1]:.1f}" rx="86" ry="52"
             transform="rotate(36 {lm(66.5, 39.2)[0]:.1f} {lm(66.5, 39.2)[1]:.1f})"
             fill="none" stroke="#A86F0A" stroke-width="1.8" stroke-dasharray="6 4"/>

    <!-- Dashed carmine schematic arrow following the central siphuncle out into the body chamber -->
    <path class="schematic-flow"
          d="M {lm(68.2, 31.8)[0]:.1f},{lm(68.2, 31.8)[1]:.1f} Q {lm(75.2, 40.5)[0]:.1f},{lm(75.2, 40.5)[1]:.1f} {pt_siph_out[0]+6:.1f},{pt_siph_out[1]+16:.1f}"
          marker-end="url(#arrow-carmine)"/>
    <polyline class="leader-carmine" points="{pt_siph_out[0]+10:.1f},{pt_siph_out[1]+10:.1f} 574.0,466.0 582.0,466.0"/>

    <!-- Surgical landmark leaders (tiny terminal dots anchored squarely on measured painted features) -->
    {leader(pt_dorsal, (pt_dorsal[0], 208.0), (426.0, 208.0))}
    {leader(pt_septum, (212.0, pt_septum[1]), (170.0, pt_septum[1]))}
    {leader(pt_siphuncle, (pt_siphuncle[0]+18, 250.0), (528.0, 250.0))}
    {leader(pt_meniscus, (538.0, 344.0), (570.0, 344.0))}
    {leader(pt_body, (562.0, 566.0), (586.0, 566.0))}
    {leader(pt_dry, (162.0, pt_dry[1]), (140.0, pt_dry[1]))}
    {leader(pt_whorl, (323.0, 672.0), (250.0, 672.0))}
  </g>

  <!-- 5. Crisp editable typography -->
  <g id="layer-labels-and-leaders">
    <title>Editable headings, anatomical callouts, and direct data labels</title>

    <text class="title-text" x="48" y="54">Nautilus regulates buoyancy by pumping salt from newest chambers</text>
    <text class="subtitle-text" x="48" y="86"><tspan font-style="italic">Nautilus pompilius</tspan> sagittal cutaway · Sub-atmospheric gas enters passively after osmotic liquid drainage</text>

    <!-- Panel a header & anatomical labels -->
    <text class="panel-tag" x="48" y="146">a</text>
    <text class="panel-head" x="72" y="146">Sagittal shell cutaway &amp; active emptying zone</text>
    <text class="label-muted" x="698" y="146" text-anchor="end">Schematic plate</text>

    <text class="label-primary" x="434" y="214">Dorsal aragonite shell</text>
    <text class="label-primary" x="162" y="304" text-anchor="end">Curved</text>
    <text class="label-primary" x="162" y="324" text-anchor="end">septum</text>
    <text class="label-primary" x="536" y="256">Siphuncle cord</text>
    <text class="label-ochre" x="578" y="342">Cameral liquid</text>
    <text class="label-muted" x="578" y="362">Ch. 28–30</text>
    <text class="label-carmine" x="590" y="464">Osmotic pump</text>
    <text class="label-muted" x="590" y="484">(schematic)</text>
    <text class="label-primary" x="594" y="564">Living body</text>
    <text class="label-primary" x="594" y="584">chamber</text>
    <text class="label-primary" x="132" y="458" text-anchor="end">Dry gas</text>
    <text class="label-muted" x="132" y="478" text-anchor="end">chambers</text>
    <text class="label-muted" x="132" y="498" text-anchor="end">(~0.85 atm)</text>
    <text class="label-primary" x="242" y="678" text-anchor="end">Juvenile whorls</text>
    <text class="label-muted" x="48" y="838">AI-assisted watercolor base with registered vector callouts; not to physical scale.</text>

    <!-- Panel b header, zoom bridge labels, and direct series tags -->
    <text class="panel-tag" x="758" y="146">b</text>
    <text class="panel-head" x="782" y="146">Active liquid removal vs. passive gas diffusion</text>
    <text class="label-muted" x="1392" y="146" text-anchor="end">Reference profile</text>

    <text class="label-muted" x="{mx0:.1f}" y="196">Ch. 1 (oldest, &lt;6% liquid)</text>
    <text class="label-navy" x="{mx1:.1f}" y="196" text-anchor="end">Ch. 22–30 zoom</text>

    <text class="label-muted" x="{px0+pw/2:.1f}" y="538" text-anchor="middle">Chamber number (oldest → newest sealed chamber)</text>
    <text class="label-muted" x="{px0+12:.1f}" y="{py0+22:.1f}">100% = full vol. / 1 atm surface</text>
    <text class="label-ochre" x="{(band_x0+band_x1)/2 - 4:.1f}" y="{py0+22:.1f}" text-anchor="middle">Ch. 28–30</text>

    <text class="label-carmine" x="{map_cx(22.2):.1f}" y="{map_cy(59.0):.1f}">Cameral gas pressure (% of 1 atm)</text>
    <text class="label-navy" x="{map_cx(23.1):.1f}" y="{map_cy(25.0):.1f}">Cameral liquid (% vol.)</text>

    <!-- Panel c header & three-scale reduction labels -->
    <text class="panel-tag" x="758" y="600">c</text>
    <text class="panel-head" x="782" y="600">Three-scale reduction &amp; siphuncle pumping schematic</text>

    <text class="label-primary" x="846" y="798" text-anchor="middle">1 · Overview glyph</text>
    <text class="label-muted" x="846" y="820" text-anchor="middle">orientation &amp; active locus</text>

    <text class="label-primary" x="1098" y="798" text-anchor="middle">2 · Siphuncle detail (schematic)</text>
    <text class="label-muted" x="1098" y="820" text-anchor="middle">Na⁺/Cl⁻ pump draws water out</text>
    <text class="label-muted" x="1002" y="655">Liquid</text>
    <text class="label-muted" x="1132" y="655">Gas void</text>
    <text class="label-carmine" x="1156" y="742" text-anchor="middle">Siphuncle</text>

    <text class="label-primary" x="1316" y="798" text-anchor="middle">3 · Axis keys</text>
    <text class="label-muted" x="1336" y="672">Liquid</text>
    <text class="label-muted" x="1336" y="740">Dry</text>
  </g>

  <!-- 6. Provenance & epistemic disclosure footer -->
  <g id="layer-scale-and-provenance">
    <title>Epistemic disclosures and references</title>
    <text class="provenance-text" x="48" y="910">Epistemic status: Schematic cutaway &amp; osmotic arrows (a, c); stylized physiological reference profile (b).</text>
    <text class="provenance-text" x="1392" y="910" text-anchor="end">Denton &amp; Gilpin-Brown (1966); Ward (1987) · Lucid Plate</text>
  </g>
</svg>
"""
    return svg


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "buoyancy_profile.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["chamber", "cameral_liquid_pct", "cameral_gas_pct_of_1atm", "zone"])
        w.writerows(PROFILE_ROWS)

    svg = build_svg()
    (OUT / "plate.svg").write_text(svg, encoding="utf-8", newline="\n")

    # Strip XML declaration for valid HTML5 inline SVG embedding
    svg_html = svg.split("\n", 1)[1] if svg.startswith("<?xml") else svg
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lucid Plate · Chambered Nautilus Buoyancy</title>
<style>
  body {{ margin: 0; background: #EBE4D4; display: grid; place-items: center; min-height: 100vh; padding: 20px; box-sizing: border-box; }}
  svg {{ width: 100%; max-width: 1440px; height: auto; box-shadow: 0 18px 54px rgba(35,28,22,0.18); border-radius: 6px; }}
</style>
</head>
<body>
{svg_html}
</body>
</html>
"""
    (OUT / "plate.html").write_text(html, encoding="utf-8", newline="\n")

    (OUT / "caption.txt").write_text(
        "Hydrostatic buoyancy regulation in the chambered nautilus (Nautilus pompilius). "
        "(a) Hybrid sagittal shell cutaway pairing an unlabeled AI-assisted watercolor-and-sepia specimen study with "
        "registered vector leaders identifying the dorsal aragonite shell, curved nacreous septum, continuous central "
        "siphuncle cord, dry mature gas chambers, juvenile whorls, open living body chamber, and progressive cameral "
        "liquid menisci in the three newest sealed chambers (Ch. 28–30); dashed carmine arrow indicates schematic osmotic "
        "fluid extraction. "
        "(b) Stylized physiological buoyancy profile (after Denton & Gilpin-Brown 1966; Ward 1987; reference values rather than "
        "primary measurements) using a global-to-local zoom bridge from chambers 1–30 into the active emptying zone (Ch. 22–30) "
        "with operative dry/liquid chamber axis keys: as the siphuncle pumps salts out of newly sealed chambers, liquid drops "
        "from ~92% to 6% while dissolved gases diffuse passively to a sub-atmospheric equilibrium (~84% of 1 atm). "
        "(c) Three-scale progressive reduction illustrating overview orientation, schematic siphuncle-septum osmotic detail, "
        "and stripped axis key glyphs echoed on Panel b. Cutaway artwork is schematic and carries no physical scale bar.\n",
        encoding="utf-8",
        newline="\n",
    )
    (OUT / "alt.txt").write_text(
        "Warm cream-paper three-panel hybrid scientific plate explaining chambered nautilus buoyancy. "
        "Left panel displays a painted sepia-and-watercolor sagittal cross-section of a nautilus shell with crisp vector leaders "
        "pointing to the dorsal shell, curved septum, continuous central siphuncle cord, three newest sealed chambers containing "
        "progressive blue-teal liquid menisci (highlighted in an ochre ellipse), dry inner gas chambers, and the open body chamber. "
        "Upper-right panel connects a 30-chamber master bar (flanked by minimal dry and liquid chamber glyphs) via zoom-bridge lines "
        "to chambers 22 through 30, plotting cameral liquid dropping from 92% to 6% (solid navy line with circles) while internal gas "
        "pressure rises passively toward 84% of 1 atm (dashed carmine line with squares). Lower-right panel shows three progressive "
        "drawing scales from an overview silhouette to a schematic siphuncle osmotic-pump cross-section and minimal axis keys.\n",
        encoding="utf-8",
        newline="\n",
    )
    print("Built C2 nautilus-buoyancy hybrid plate cleanly.")


if __name__ == "__main__":
    main()
