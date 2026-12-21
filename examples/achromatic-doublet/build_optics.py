#!/usr/bin/env python3
"""Generate Lucid Plate Example 1: Achromatic Doublet vs. Single Convex Lens.

Pure Python 3 stdlib physics + precision SVG generator (zero external dependencies).
Computes exact Sellmeier refractive indices for Schott N-BK7 (crown) and N-SF11 (flint)
glass across 420-700 nm, solves the exact thin-lens achromatic doublet powers for
f_d = 100.0 mm at Fraunhofer d-line (587.56 nm) with exact F/C chromatic convergence
(486.13 nm and 656.27 nm), and writes:
  - plate.svg (pure-vector Optical Darkfield Instrument plate)
  - plate.html (valid HTML5 standalone preview wrapper)
  - dispersion.csv (computed source table backing every plotted coordinate)
  - caption.txt & alt.txt (all numerical values dynamically derived from computed physics)
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent

# Published Schott optical glass Sellmeier dispersion constants (wavelength in micrometers)
SCHOTT_NBK7 = (
    (1.03961212, 0.00600069867),
    (0.231792344, 0.0200179144),
    (1.01046945, 103.560653),
)
SCHOTT_NSF11 = (
    (1.73759695, 0.013188707),
    (0.313747346, 0.0623068142),
    (1.89878101, 155.23629),
)

LAM_F = 486.13  # Hydrogen F-line (blue-cyan), nm
LAM_D = 587.56  # Helium d-line (yellow), nm
LAM_C = 656.27  # Hydrogen C-line (red), nm
F_TARGET = 100.0  # mm at d-line


def sellmeier_n(lam_nm: float, coeffs: tuple[tuple[float, float], ...]) -> float:
    lam_um = lam_nm / 1000.0
    l2 = lam_um * lam_um
    s = sum((b * l2) / (l2 - c) for b, c in coeffs)
    return math.sqrt(1.0 + s)


def quad_bezier_x_at_y(x0: float, y0: float, xc: float, yc: float, x2: float, y2: float, y: float) -> float:
    """Exact x on a symmetric quadratic Bezier curve with yc = (y0 + y2)/2 at height y."""
    t = (y - y0) / (y2 - y0)
    return (1.0 - t) ** 2 * x0 + 2.0 * (1.0 - t) * t * xc + t * t * x2


def compute_dispersion():
    n1_F, n1_d, n1_C = (sellmeier_n(x, SCHOTT_NBK7) for x in (LAM_F, LAM_D, LAM_C))
    n2_F, n2_d, n2_C = (sellmeier_n(x, SCHOTT_NSF11) for x in (LAM_F, LAM_D, LAM_C))

    v1 = (n1_d - 1.0) / (n1_F - n1_C)
    v2 = (n2_d - 1.0) / (n2_F - n2_C)

    phi_target = 1.0 / F_TARGET
    k_singlet = phi_target / (n1_d - 1.0)

    phi1_d = phi_target * (v1 / (v1 - v2))
    phi2_d = -phi_target * (v2 / (v1 - v2))
    k1 = phi1_d / (n1_d - 1.0)
    k2 = phi2_d / (n2_d - 1.0)

    def f_singlet(lam: float) -> float:
        return 1.0 / ((sellmeier_n(lam, SCHOTT_NBK7) - 1.0) * k_singlet)

    def f_doublet(lam: float) -> float:
        p1 = (sellmeier_n(lam, SCHOTT_NBK7) - 1.0) * k1
        p2 = (sellmeier_n(lam, SCHOTT_NSF11) - 1.0) * k2
        return 1.0 / (p1 + p2)

    rows = []
    for lam in range(420, 701, 5):
        fs = f_singlet(float(lam))
        fd = f_doublet(float(lam))
        rows.append(
            {
                "wavelength_nm": lam,
                "n_NBK7": round(sellmeier_n(float(lam), SCHOTT_NBK7), 6),
                "n_NSF11": round(sellmeier_n(float(lam), SCHOTT_NSF11), 6),
                "f_singlet_mm": round(fs, 4),
                "df_singlet_mm": round(fs - F_TARGET, 4),
                "f_doublet_mm": round(fd, 4),
                "df_doublet_mm": round(fd - F_TARGET, 4),
            }
        )

    # Locate exact doublet focal minimum between F and C to 0.1 nm precision
    fine_lams = [486.0 + 0.1 * i for i in range(1701)]
    min_lam = min(fine_lams, key=f_doublet)
    min_f = f_doublet(min_lam)

    singlet_spread = f_singlet(LAM_C) - f_singlet(LAM_F)
    doublet_fc_minus_d = f_doublet(LAM_F) - f_doublet(LAM_D)
    doublet_total_bow = f_doublet(LAM_F) - min_f
    pct_reduction_total = (1.0 - abs(doublet_total_bow) / abs(singlet_spread)) * 100.0

    key = {
        "v1": v1,
        "v2": v2,
        "n1_d": n1_d,
        "n2_d": n2_d,
        "singlet_F": f_singlet(LAM_F),
        "singlet_d": f_singlet(LAM_D),
        "singlet_C": f_singlet(LAM_C),
        "doublet_F": f_doublet(LAM_F),
        "doublet_d": f_doublet(LAM_D),
        "doublet_C": f_doublet(LAM_C),
        "singlet_spread": singlet_spread,
        "doublet_FC_spread": f_doublet(LAM_C) - f_doublet(LAM_F),
        "doublet_fc_minus_d": doublet_fc_minus_d,
        "doublet_min_lam": min_lam,
        "doublet_min_df": min_f - F_TARGET,
        "doublet_total_bow": doublet_total_bow,
        "pct_reduction_total": pct_reduction_total,
    }
    return rows, key, f_singlet, f_doublet


def fmt_minus(val: float, decimals: int = 2, plus: bool = False) -> str:
    sign = "−" if val < -1e-9 else ("+" if plus and val > 1e-9 else "")
    return f"{sign}{abs(val):.{decimals}f}"


def build_svg(rows, key, f_singlet, f_doublet) -> tuple[str, float]:
    # Canvas: 1400 x 920 -> at 178 mm target width, 1 px = 0.3604 pt
    # Minimum body text = 17px (6.13 pt >= 6.0 pt), subscript = 14px (5.05 pt >= 4.8 pt), min stroke = 1.0px (0.36 pt >= 0.35 pt)
    W, H = 1400, 920

    # --- Panel c: Main dispersion plot coordinates ---
    px0, py0, pw, ph = 104.0, 562.0, 774.0, 236.0
    lam_min, lam_max = 420.0, 700.0
    df_min, df_max = -2.2, 1.0

    def map_x(lam: float) -> float:
        return px0 + (lam - lam_min) / (lam_max - lam_min) * pw

    def map_y(df: float) -> float:
        return py0 + ph - (df - df_min) / (df_max - df_min) * ph

    singlet_pts = " ".join(f"{map_x(r['wavelength_nm']):.1f},{map_y(r['df_singlet_mm']):.1f}" for r in rows)
    doublet_pts = " ".join(f"{map_x(r['wavelength_nm']):.1f},{map_y(r['df_doublet_mm']):.1f}" for r in rows)

    # --- Panel d: Zoomed secondary spectrum inset (470-670 nm, df in [-0.04, +0.10] mm) ---
    # Y-axis tick labels sit cleanly on the RIGHT spine so zoom-bridge lines enter the left spine unobstructed!
    zx0, zy0, zw, zh = 958.0, 586.0, 336.0, 212.0
    z_lam_min, z_lam_max = 470.0, 670.0
    z_df_min, z_df_max = -0.04, 0.10

    vert_zoom = (zh / (z_df_max - z_df_min)) / (ph / (df_max - df_min))

    def zmap_x(lam: float) -> float:
        return zx0 + (lam - z_lam_min) / (z_lam_max - z_lam_min) * zw

    def zmap_y(df: float) -> float:
        return zy0 + zh - (df - z_df_min) / (z_df_max - z_df_min) * zh

    zoom_doublet_pts = " ".join(
        f"{zmap_x(float(lam)):.1f},{zmap_y(f_doublet(float(lam)) - F_TARGET):.1f}"
        for lam in range(470, 671, 2)
    )

    bx0, bx1 = map_x(z_lam_min), map_x(z_lam_max)
    by_top, by_bot = map_y(z_df_max), map_y(z_df_min)

    s_F_y, s_d_y, s_C_y = (map_y(key[k] - F_TARGET) for k in ("singlet_F", "singlet_d", "singlet_C"))
    d_F_y, d_d_y, d_C_y = (map_y(key[k] - F_TARGET) for k in ("doublet_F", "doublet_d", "doublet_C"))
    x_F, x_d, x_C = map_x(LAM_F), map_x(LAM_D), map_x(LAM_C)

    zd_F_y = zmap_y(key["doublet_F"] - F_TARGET)
    zd_d_y = zmap_y(key["doublet_d"] - F_TARGET)
    zd_C_y = zmap_y(key["doublet_C"] - F_TARGET)
    zx_F, zx_d, zx_C = zmap_x(LAM_F), zmap_x(LAM_D), zmap_x(LAM_C)

    # Exact parabola trough coordinates in Panel d for total secondary bow bracket
    zx_min = zmap_x(key["doublet_min_lam"])
    zy_min = zmap_y(key["doublet_min_df"])

    # --- Panel a & b optical rails with EXACT lens-surface intersections ---
    rail_y = 286.0
    lens_y0, lens_y2 = 198.0, 374.0
    ray_y_top, ray_y_bot = 224.0, 348.0

    # Panel a singlet crown geometry
    ax_lens = 248.0
    a_left_x = quad_bezier_x_at_y(ax_lens, lens_y0, ax_lens - 32.0, rail_y, ax_lens, lens_y2, ray_y_top)
    a_right_x = quad_bezier_x_at_y(ax_lens, lens_y0, ax_lens + 32.0, rail_y, ax_lens, lens_y2, ray_y_top)
    af_F, af_d, af_C = 508.0, 552.0, 588.0

    # Panel b cemented doublet geometry (Crown front curve, Cemented crown/flint interface, Flint rear curve)
    bx_lens = 918.0
    b_crown_tip = bx_lens - 4.0  # 914.0
    b_flint_edge = bx_lens + 26.0  # 944.0
    b_front_x = quad_bezier_x_at_y(b_crown_tip, lens_y0, bx_lens - 36.0, rail_y, b_crown_tip, lens_y2, ray_y_top)
    b_mid_x = quad_bezier_x_at_y(b_crown_tip, lens_y0, bx_lens + 28.0, rail_y, b_crown_tip, lens_y2, ray_y_top)
    b_back_x = quad_bezier_x_at_y(b_flint_edge, lens_y0, bx_lens + 18.0, rail_y, b_flint_edge, lens_y2, ray_y_top)
    bf_FC = 1234.0
    bf_d = 1225.0

    # Exact leader landing points on Panel b lenses (landing squarely ON the glass body!)
    crown_land = (quad_bezier_x_at_y(b_crown_tip, lens_y0, bx_lens - 36.0, rail_y, b_crown_tip, lens_y2, 364.0) + 4.0, 364.0)
    flint_land = (b_crown_tip + 18.0, 368.0)

    def diamond(cx: float, cy: float, r: float, fill: str, stroke: str = "#0B111A") -> str:
        return (
            f'<polygon points="{cx:.1f},{cy-r:.1f} {cx+r:.1f},{cy:.1f} {cx:.1f},{cy+r:.1f} {cx-r:.1f},{cy:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>'
        )

    def circle_mk(cx: float, cy: float, r: float, fill: str, stroke: str = "#0B111A") -> str:
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>'

    def square_mk(cx: float, cy: float, r: float, fill: str, stroke: str = "#0B111A") -> str:
        return (
            f'<rect x="{cx-r:.1f}" y="{cy-r:.1f}" width="{2*r:.1f}" height="{2*r:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>'
        )

    y_ticks = [-2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0]
    x_ticks = [450, 500, 550, 600, 650, 700]
    grid_svg = []
    for yt in y_ticks:
        yy = map_y(yt)
        cls = "axis-zero" if abs(yt) < 1e-9 else "grid-line"
        grid_svg.append(f'<line class="{cls}" x1="{px0:.1f}" y1="{yy:.1f}" x2="{px0+pw:.1f}" y2="{yy:.1f}"/>')
        grid_svg.append(
            f'<text class="tick-text" x="{px0-12:.1f}" y="{yy+5:.1f}" text-anchor="end">{fmt_minus(yt, 1, plus=(yt>0))}</text>'
        )
    for xt in x_ticks:
        xx = map_x(float(xt))
        grid_svg.append(f'<line class="grid-line" x1="{xx:.1f}" y1="{py0:.1f}" x2="{xx:.1f}" y2="{py0+ph:.1f}"/>')
        grid_svg.append(
            f'<text class="tick-text" x="{xx:.1f}" y="{py0+ph+24:.1f}" text-anchor="middle">{xt}</text>'
        )

    # Panel d grid with RIGHT-side y-axis ticks so left zoom-bridge lines never cross text
    z_grid_svg = []
    for yt in (-0.02, 0.00, 0.04, 0.08):
        yy = zmap_y(yt)
        cls = "axis-zero" if abs(yt) < 1e-9 else "grid-line"
        z_grid_svg.append(f'<line class="{cls}" x1="{zx0:.1f}" y1="{yy:.1f}" x2="{zx0+zw:.1f}" y2="{yy:.1f}"/>')
        z_grid_svg.append(
            f'<text class="tick-text" x="{zx0+zw+10:.1f}" y="{yy+5:.1f}" text-anchor="start">{fmt_minus(yt, 2, plus=(yt>0))}</text>'
        )
    for xt in (500, 550, 600, 650):
        xx = zmap_x(float(xt))
        z_grid_svg.append(f'<line class="grid-line" x1="{xx:.1f}" y1="{zy0:.1f}" x2="{xx:.1f}" y2="{zy0+zh:.1f}"/>')
        z_grid_svg.append(
            f'<text class="tick-text" x="{xx:.1f}" y="{zy0+zh+24:.1f}" text-anchor="middle">{xt}</text>'
        )

    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     viewBox="0 0 {W} {H}"
     width="{W}"
     height="{H}"
     role="img"
     aria-labelledby="plate-title plate-desc">
  <title id="plate-title">Cemented Achromatic Doublet Reduces Axial Chromatic Focus Spread by {key['pct_reduction_total']:.0f}%</title>
  <desc id="plate-desc">Darkfield optical plate comparing a Schott N-BK7 single convex lens (f_d = 100.0 mm) against a cemented N-BK7 crown and N-SF11 flint achromatic doublet. Computed from published Schott Sellmeier dispersion constants: the singlet spreads Fraunhofer F-line (486.1 nm) and C-line (656.3 nm) foci by {key['singlet_spread']:.2f} mm, whereas the doublet unites F and C at {key['doublet_F']:.2f} mm, leaving only a {key['doublet_total_bow']:.3f} mm total secondary spectrum bow down to the {key['doublet_min_lam']:.0f} nm focal minimum ({key['pct_reduction_total']:.1f}% reduction; F/C minus d offset is {key['doublet_fc_minus_d']:.3f} mm). Upper panels show schematic optical ray cross-sections; lower panels plot exact computed longitudinal chromatic focal shift from 420 to 700 nm with a {vert_zoom:.0f}x vertically magnified secondary-spectrum inset.</desc>

  <defs>
    <style>
      .plate-bg {{ fill: #0B111A; }}
      .panel-well {{ fill: #101826; stroke: #263449; stroke-width: 1.1; }}
      .rule-hairline {{ stroke: #28374D; stroke-width: 1.1; fill: none; }}
      .opt-axis {{ stroke: #5E738E; stroke-width: 1.1; stroke-dasharray: 6 5; fill: none; }}
      .grid-line {{ stroke: #223045; stroke-width: 1.0; fill: none; }}
      .axis-zero {{ stroke: #647B96; stroke-width: 1.3; stroke-dasharray: 4 4; fill: none; }}
      .axis-spine {{ stroke: #8AA0BA; stroke-width: 1.4; fill: none; }}
      .title-text {{ font-family: Georgia, "Times New Roman", serif; font-size: 35px; font-weight: 700; fill: #F2F6FA; }}
      .subtitle-text {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17px; fill: #B3C2D4; }}
      .panel-tag {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 21px; font-weight: 700; fill: #F2F6FA; }}
      .panel-head {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 19px; font-weight: 600; fill: #E7EEF6; }}
      .label-primary {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17px; font-weight: 600; fill: #E7EEF6; }}
      .label-amber {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17px; font-weight: 700; fill: #F4B942; }}
      .label-cyan {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17px; font-weight: 700; fill: #4CC9F0; }}
      .label-muted {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17px; fill: #B3C2D4; }}
      .tick-text {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17px; fill: #C2D0E0; }}
      .mono-val {{ font-family: Consolas, "Courier New", monospace; font-size: 17px; font-weight: 700; fill: #F2F6FA; }}
      .provenance-text {{ font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17px; fill: #9FB1C6; }}
      .crown-glass {{ fill: #193852; fill-opacity: 0.78; stroke: #76C7F0; stroke-width: 2.0; }}
      .flint-glass {{ fill: #3A2C1D; fill-opacity: 0.84; stroke: #F0B85A; stroke-width: 2.0; }}
      .ray-white {{ stroke: #E2EAF2; stroke-width: 2.0; fill: none; }}
      .ray-F {{ stroke: #4CC9F0; stroke-width: 2.1; stroke-dasharray: 9 4; fill: none; }}
      .ray-d {{ stroke: #F4B942; stroke-width: 2.1; fill: none; }}
      .ray-C {{ stroke: #F26B6B; stroke-width: 2.1; stroke-dasharray: 12 4 3 4; fill: none; }}
      .curve-singlet {{ stroke: #F4B942; stroke-width: 2.8; stroke-dasharray: 10 5; fill: none; }}
      .curve-doublet {{ stroke: #4CC9F0; stroke-width: 3.0; fill: none; }}
      .bracket {{ stroke: #E7EEF6; stroke-width: 1.5; fill: none; }}
      .leader {{ stroke: #A9BDD4; stroke-width: 1.25; fill: none; }}
      .zoom-bridge {{ stroke: #7E98B6; stroke-width: 1.15; fill: none; }}
      .zoom-window {{ fill: #4CC9F0; fill-opacity: 0.10; stroke: #7CC8E8; stroke-width: 1.3; stroke-dasharray: 4 3; }}
      .master-bar {{ stroke: #738AA4; stroke-width: 2.0; fill: none; }}
      .master-span {{ stroke: #4CC9F0; stroke-width: 5.0; fill: none; }}
    </style>
  </defs>

  <!-- 1. Backdrop and quiet structural dividers -->
  <g id="layer-backdrop">
    <rect id="plate-bg" class="plate-bg" x="0" y="0" width="{W}" height="{H}"/>
    <line class="rule-hairline" x1="48" y1="104" x2="1352" y2="104"/>
    <line class="rule-hairline" x1="48" y1="478" x2="1352" y2="478"/>
    <line class="rule-hairline" x1="48" y1="864" x2="1352" y2="864"/>
    <rect class="panel-well" x="48" y="160" width="632" height="296" rx="4"/>
    <rect class="panel-well" x="716" y="160" width="636" height="296" rx="4"/>
  </g>

  <!-- 2. Optical cross-sections and continuous surface-to-surface ray paths -->
  <g id="layer-artwork">
    <title>Optical rail cross-sections: singlet vs cemented achromatic doublet</title>

    <!-- Panel a: Biconvex N-BK7 Crown Lens (drawn beneath rays so internal glass paths read cleanly) -->
    <line class="opt-axis" x1="68" y1="{rail_y:.1f}" x2="660" y2="{rail_y:.1f}"/>
    <path id="lens-singlet-crown" class="crown-glass"
          d="M {ax_lens:.1f},{lens_y0:.1f} Q {ax_lens+32:.1f},{rail_y:.1f} {ax_lens:.1f},{lens_y2:.1f} Q {ax_lens-32:.1f},{rail_y:.1f} {ax_lens:.1f},{lens_y0:.1f} Z"/>
    <!-- Panel a continuous ray refraction at exact left & right curved faces -->
    <line class="ray-white" x1="72" y1="{ray_y_top:.1f}" x2="{a_left_x:.1f}" y2="{ray_y_top:.1f}"/>
    <line class="ray-white" x1="72" y1="{ray_y_bot:.1f}" x2="{a_left_x:.1f}" y2="{ray_y_bot:.1f}"/>
    <polyline class="ray-F" points="{a_left_x:.1f},{ray_y_top:.1f} {a_right_x:.1f},{ray_y_top+3.2:.1f} {af_F:.1f},{rail_y:.1f} 642,318"/>
    <polyline class="ray-F" points="{a_left_x:.1f},{ray_y_bot:.1f} {a_right_x:.1f},{ray_y_bot-3.2:.1f} {af_F:.1f},{rail_y:.1f} 642,254"/>
    <polyline class="ray-d" points="{a_left_x:.1f},{ray_y_top:.1f} {a_right_x:.1f},{ray_y_top+2.2:.1f} {af_d:.1f},{rail_y:.1f} 642,304"/>
    <polyline class="ray-d" points="{a_left_x:.1f},{ray_y_bot:.1f} {a_right_x:.1f},{ray_y_bot-2.2:.1f} {af_d:.1f},{rail_y:.1f} 642,268"/>
    <polyline class="ray-C" points="{a_left_x:.1f},{ray_y_top:.1f} {a_right_x:.1f},{ray_y_top+1.3:.1f} {af_C:.1f},{rail_y:.1f} 642,296"/>
    <polyline class="ray-C" points="{a_left_x:.1f},{ray_y_bot:.1f} {a_right_x:.1f},{ray_y_bot-1.3:.1f} {af_C:.1f},{rail_y:.1f} 642,276"/>

    <!-- Panel b: Cemented N-BK7 Crown + N-SF11 Flint Doublet -->
    <line class="opt-axis" x1="736" y1="{rail_y:.1f}" x2="1332" y2="{rail_y:.1f}"/>
    <path id="lens-doublet-crown" class="crown-glass"
          d="M {b_crown_tip:.1f},{lens_y0:.1f} Q {bx_lens+28:.1f},{rail_y:.1f} {b_crown_tip:.1f},{lens_y2:.1f} Q {bx_lens-36:.1f},{rail_y:.1f} {b_crown_tip:.1f},{lens_y0:.1f} Z"/>
    <path id="lens-doublet-flint" class="flint-glass"
          d="M {b_crown_tip:.1f},{lens_y0:.1f} Q {bx_lens+28:.1f},{rail_y:.1f} {b_crown_tip:.1f},{lens_y2:.1f} L {b_flint_edge:.1f},{lens_y2:.1f} Q {bx_lens+18:.1f},{rail_y:.1f} {b_flint_edge:.1f},{lens_y0:.1f} Z"/>
    <!-- Panel b continuous ray refraction at exact front crown, cemented interface, and rear flint surfaces -->
    <line class="ray-white" x1="740" y1="{ray_y_top:.1f}" x2="{b_front_x:.1f}" y2="{ray_y_top:.1f}"/>
    <line class="ray-white" x1="740" y1="{ray_y_bot:.1f}" x2="{b_front_x:.1f}" y2="{ray_y_bot:.1f}"/>
    <polyline class="ray-F" points="{b_front_x:.1f},{ray_y_top:.1f} {b_mid_x:.1f},{ray_y_top+4.5:.1f} {b_back_x:.1f},{ray_y_top+9.0:.1f} {bf_FC:.1f},{rail_y:.1f} 1318,300"/>
    <polyline class="ray-F" points="{b_front_x:.1f},{ray_y_bot:.1f} {b_mid_x:.1f},{ray_y_bot-4.5:.1f} {b_back_x:.1f},{ray_y_bot-9.0:.1f} {bf_FC:.1f},{rail_y:.1f} 1318,272"/>
    <polyline class="ray-d" points="{b_front_x:.1f},{ray_y_top:.1f} {b_mid_x:.1f},{ray_y_top+3.6:.1f} {b_back_x:.1f},{ray_y_top+7.6:.1f} {bf_d:.1f},{rail_y:.1f} 1318,303"/>
    <polyline class="ray-d" points="{b_front_x:.1f},{ray_y_bot:.1f} {b_mid_x:.1f},{ray_y_bot-3.6:.1f} {b_back_x:.1f},{ray_y_bot-7.6:.1f} {bf_d:.1f},{rail_y:.1f} 1318,269"/>
    <polyline class="ray-C" points="{b_front_x:.1f},{ray_y_top:.1f} {b_mid_x:.1f},{ray_y_top+2.8:.1f} {b_back_x:.1f},{ray_y_top+6.4:.1f} {bf_FC:.1f},{rail_y:.1f} 1318,300"/>
    <polyline class="ray-C" points="{b_front_x:.1f},{ray_y_bot:.1f} {b_mid_x:.1f},{ray_y_bot-2.8:.1f} {b_back_x:.1f},{ray_y_bot-6.4:.1f} {bf_FC:.1f},{rail_y:.1f} 1318,272"/>
  </g>

  <!-- 3. Quantitative dispersion plot and unobstructed zoom bridge -->
  <g id="layer-data-marks">
    <title>Computed longitudinal chromatic focal shift (420-700 nm)</title>

    {''.join(grid_svg)}
    <line class="axis-spine" x1="{px0:.1f}" y1="{py0:.1f}" x2="{px0:.1f}" y2="{py0+ph:.1f}"/>
    <line class="axis-spine" x1="{px0:.1f}" y1="{py0+ph:.1f}" x2="{px0+pw:.1f}" y2="{py0+ph:.1f}"/>

    <!-- Vertical Fraunhofer guides -->
    <line stroke="#4CC9F0" stroke-opacity="0.35" stroke-width="1.0" x1="{x_F:.1f}" y1="{py0:.1f}" x2="{x_F:.1f}" y2="{py0+ph:.1f}"/>
    <line stroke="#F4B942" stroke-opacity="0.35" stroke-width="1.0" x1="{x_d:.1f}" y1="{py0:.1f}" x2="{x_d:.1f}" y2="{py0+ph:.1f}"/>
    <line stroke="#F26B6B" stroke-opacity="0.35" stroke-width="1.0" x1="{x_C:.1f}" y1="{py0:.1f}" x2="{x_C:.1f}" y2="{py0+ph:.1f}"/>

    <!-- Highlighted zoom window & completely unobstructed zoom bridge into Panel d left spine -->
    <rect class="zoom-window" x="{bx0:.1f}" y="{by_top:.1f}" width="{bx1-bx0:.1f}" height="{by_bot-by_top:.1f}"/>
    <line class="zoom-bridge" x1="{bx1:.1f}" y1="{by_top:.1f}" x2="{zx0:.1f}" y2="{zy0:.1f}"/>
    <line class="zoom-bridge" x1="{bx1:.1f}" y1="{by_bot:.1f}" x2="{zx0:.1f}" y2="{zy0+zh:.1f}"/>

    <!-- Computed curves -->
    <polyline id="curve-singlet" class="curve-singlet" points="{singlet_pts}"/>
    <polyline id="curve-doublet" class="curve-doublet" points="{doublet_pts}"/>

    <!-- Fraunhofer markers on main curves -->
    {diamond(x_F, s_F_y, 7.0, '#4CC9F0')}
    {circle_mk(x_d, s_d_y, 6.2, '#F4B942')}
    {square_mk(x_C, s_C_y, 6.0, '#F26B6B')}
    {diamond(x_F, d_F_y, 6.5, '#4CC9F0')}
    {circle_mk(x_d, d_d_y, 5.8, '#F4B942')}
    {square_mk(x_C, d_C_y, 5.6, '#F26B6B')}

    <!-- Global-to-local wavelength master bar above panel d -->
    <line class="master-bar" x1="{zx0:.1f}" y1="556" x2="{zx0+zw:.1f}" y2="556"/>
    <line class="master-span" x1="{zx0 + zw*(470-420)/(700-420):.1f}" y1="556" x2="{zx0 + zw*(670-420)/(700-420):.1f}" y2="556"/>
    <line class="zoom-bridge" x1="{zx0 + zw*(470-420)/(700-420):.1f}" y1="559" x2="{zx0:.1f}" y2="{zy0:.1f}"/>
    <line class="zoom-bridge" x1="{zx0 + zw*(670-420)/(700-420):.1f}" y1="559" x2="{zx0+zw:.1f}" y2="{zy0:.1f}"/>

    <!-- Panel d zoomed plot (left + right + bottom spines cleanly framed) -->
    {''.join(z_grid_svg)}
    <line class="axis-spine" x1="{zx0:.1f}" y1="{zy0:.1f}" x2="{zx0:.1f}" y2="{zy0+zh:.1f}"/>
    <line class="axis-spine" x1="{zx0+zw:.1f}" y1="{zy0:.1f}" x2="{zx0+zw:.1f}" y2="{zy0+zh:.1f}"/>
    <line class="axis-spine" x1="{zx0:.1f}" y1="{zy0+zh:.1f}" x2="{zx0+zw:.1f}" y2="{zy0+zh:.1f}"/>
    <!-- Horizontal dashed tie line connecting coincident F & C focal plane in zoom view -->
    <line stroke="#4CC9F0" stroke-opacity="0.55" stroke-width="1.2" stroke-dasharray="4 4" x1="{zx_F:.1f}" y1="{zd_F_y:.1f}" x2="{zx_C:.1f}" y2="{zd_C_y:.1f}"/>
    <polyline id="curve-doublet-zoom" class="curve-doublet" points="{zoom_doublet_pts}"/>
    {diamond(zx_F, zd_F_y, 7.2, '#4CC9F0')}
    {circle_mk(zx_d, zd_d_y, 6.4, '#F4B942')}
    {square_mk(zx_C, zd_C_y, 6.2, '#F26B6B')}
    <!-- Exact parabola minimum marker anchoring the total secondary-bow bracket -->
    <circle cx="{zx_min:.1f}" cy="{zy_min:.1f}" r="4.0" fill="#E7EEF6" stroke="#0B111A" stroke-width="1.2"/>
  </g>

  <!-- 4. Landmarks, focal planes, and exact measurement brackets -->
  <g id="layer-landmarks-and-brackets">
    <title>Focal markers and axial dispersion brackets</title>

    <!-- Panel a focal plane vertical guides & markers -->
    <line stroke="#4CC9F0" stroke-width="1.2" stroke-dasharray="3 3" x1="{af_F:.1f}" y1="216" x2="{af_F:.1f}" y2="358"/>
    <line stroke="#F4B942" stroke-width="1.2" stroke-dasharray="3 3" x1="{af_d:.1f}" y1="216" x2="{af_d:.1f}" y2="358"/>
    <line stroke="#F26B6B" stroke-width="1.2" stroke-dasharray="3 3" x1="{af_C:.1f}" y1="216" x2="{af_C:.1f}" y2="358"/>
    {diamond(af_F, rail_y, 7.5, '#4CC9F0')}
    {circle_mk(af_d, rail_y, 6.5, '#F4B942')}
    {square_mk(af_C, rail_y, 6.2, '#F26B6B')}
    <path class="bracket" d="M {af_F:.1f},364 L {af_F:.1f},378 L {af_C:.1f},378 L {af_C:.1f},364"/>

    <!-- Panel b shared F/C focal plane + tiny d-line offset -->
    <line stroke="#4CC9F0" stroke-width="1.4" x1="{bf_FC:.1f}" y1="216" x2="{bf_FC:.1f}" y2="358"/>
    <circle cx="{bf_FC:.1f}" cy="{rail_y:.1f}" r="14.5" fill="none" stroke="#E7EEF6" stroke-width="1.5"/>
    {diamond(bf_FC, rail_y - 1.0, 8.2, '#4CC9F0')}
    {square_mk(bf_FC, rail_y + 1.0, 4.6, '#F26B6B')}
    {circle_mk(bf_d, rail_y, 5.2, '#F4B942')}

    <!-- Panel d exact total secondary-bow vertical bracket anchored at minimum (554 nm) from F/C plane to curve trough -->
    <path class="bracket" d="M {zx_min-8:.1f},{zd_F_y:.1f} L {zx_min:.1f},{zd_F_y:.1f} L {zx_min:.1f},{zy_min:.1f} L {zx_min-8:.1f},{zy_min:.1f}"/>

    <!-- Glass element leader lines landing squarely ON each optical glass element -->
    <polyline class="leader" points="{ax_lens:.1f},368 {ax_lens:.1f},408 214,408"/>
    <circle cx="{ax_lens:.1f}" cy="368" r="3.4" fill="#76C7F0" stroke="#0B111A" stroke-width="1.0"/>
    <polyline class="leader" points="{crown_land[0]:.1f},{crown_land[1]:.1f} {crown_land[0]:.1f},408 874,408"/>
    <circle cx="{crown_land[0]:.1f}" cy="{crown_land[1]:.1f}" r="3.4" fill="#76C7F0" stroke="#0B111A" stroke-width="1.0"/>
    <polyline class="leader" points="{flint_land[0]:.1f},{flint_land[1]:.1f} {flint_land[0]:.1f},408 954,408"/>
    <circle cx="{flint_land[0]:.1f}" cy="{flint_land[1]:.1f}" r="3.4" fill="#F0B85A" stroke="#0B111A" stroke-width="1.0"/>
  </g>

  <!-- 5. Editable labels, direct series tags, and key -->
  <g id="layer-labels-and-leaders">
    <title>Editable headings, direct labels, and spectral key</title>

    <text class="title-text" x="48" y="54">Cemented doublet collapses axial chromatic spread by {key['pct_reduction_total']:.0f}%</text>
    <text class="subtitle-text" x="48" y="86">Schott N-BK7 crown (V<tspan dy="4" font-size="14">d</tspan><tspan dy="-4"> = {key['v1']:.1f}) + N-SF11 flint (V</tspan><tspan dy="4" font-size="14">d</tspan><tspan dy="-4"> = {key['v2']:.1f}) · f</tspan><tspan dy="4" font-size="14">d</tspan><tspan dy="-4"> = 100.0 mm</tspan></text>

    <!-- Shared spectral key -->
    <line class="ray-F" x1="874" y1="80" x2="912" y2="80"/>
    {diamond(893, 80, 6.0, '#4CC9F0')}
    <text class="label-muted" x="922" y="86">F 486 nm</text>

    <line class="ray-d" x1="1032" y1="80" x2="1070" y2="80"/>
    {circle_mk(1051, 80, 5.5, '#F4B942')}
    <text class="label-muted" x="1080" y="86">d 588 nm</text>

    <line class="ray-C" x1="1194" y1="80" x2="1232" y2="80"/>
    {square_mk(1213, 80, 5.2, '#F26B6B')}
    <text class="label-muted" x="1242" y="86">C 656 nm</text>

    <!-- Panel a headings & callouts -->
    <text class="panel-tag" x="48" y="142">a</text>
    <text class="panel-head" x="72" y="142">Single crown lens splits focal planes</text>
    <text class="label-muted" x="680" y="142" text-anchor="end">Schematic ray fan</text>

    <text class="label-muted" x="72" y="196">Collimated white light</text>
    <text class="label-primary" x="204" y="414" text-anchor="end">N-BK7 crown</text>
    <text class="label-muted" x="204" y="436" text-anchor="end">positive element</text>
    <text class="label-muted" x="{af_F:.1f}" y="204" text-anchor="middle">F</text>
    <text class="label-muted" x="{af_d:.1f}" y="204" text-anchor="middle">d</text>
    <text class="label-muted" x="{af_C:.1f}" y="204" text-anchor="middle">C</text>
    <text class="mono-val" x="546" y="412" text-anchor="middle">Δf(C − F) = +{key['singlet_spread']:.2f} mm</text>
    <text class="label-muted" x="546" y="436" text-anchor="middle">F: −{abs(key['singlet_F']-F_TARGET):.2f} mm · C: +{key['singlet_C']-F_TARGET:.2f} mm</text>

    <!-- Panel b headings & honest schematic badge -->
    <text class="panel-tag" x="716" y="142">b</text>
    <text class="panel-head" x="740" y="142">Cemented flint element unites F and C foci</text>
    <text class="label-muted" x="1352" y="142" text-anchor="end">Schematic ray fan</text>

    <text class="label-muted" x="740" y="196">Collimated white light</text>
    <text class="label-primary" x="866" y="414" text-anchor="end">N-BK7 crown</text>
    <text class="label-muted" x="866" y="436" text-anchor="end">positive</text>
    <text class="label-primary" x="962" y="414">N-SF11 flint</text>
    <text class="label-muted" x="962" y="436">negative</text>
    <text class="label-muted" x="{bf_FC:.1f}" y="204" text-anchor="middle">F &amp; C coincident</text>
    <text class="mono-val" x="1332" y="412" text-anchor="end">Δf(C − F) = 0.00 mm</text>
    <text class="label-muted" x="1332" y="436" text-anchor="end">d-line offset: {fmt_minus(-key['doublet_fc_minus_d'], 3)} mm</text>

    <!-- Panel c headings & direct labels -->
    <text class="panel-tag" x="48" y="514">c</text>
    <text class="panel-head" x="72" y="514">Longitudinal focal shift across visible spectrum</text>
    <text class="label-muted" x="878" y="514" text-anchor="end">Exact Sellmeier model</text>

    <text class="label-muted" x="{px0+pw/2:.1f}" y="844" text-anchor="middle">Wavelength λ (nm)</text>
    <text class="label-muted" x="28" y="{py0+ph/2:.1f}" text-anchor="middle" transform="rotate(-90 28 {py0+ph/2:.1f})">Focal shift f(λ) − f<tspan dy="4" font-size="14">d</tspan><tspan dy="-4"> (mm)</tspan></text>

    <text class="label-amber" x="{map_x(532):.1f}" y="{map_y(-1.12):.1f}">Single N-BK7 lens</text>
    <text class="label-cyan" x="{map_x(496):.1f}" y="{map_y(0.42):.1f}">Achromatic doublet</text>

    <text class="label-muted" x="{x_F:.1f}" y="{py0-10:.1f}" text-anchor="middle">F</text>
    <text class="label-muted" x="{x_d:.1f}" y="{py0-10:.1f}" text-anchor="middle">d</text>
    <text class="label-muted" x="{x_C:.1f}" y="{py0-10:.1f}" text-anchor="middle">C</text>

    <!-- Panel d / zoomed inset heading & exact computed vertical magnification -->
    <text class="panel-tag" x="954" y="514">d</text>
    <text class="panel-head" x="978" y="514">Secondary spectrum ({vert_zoom:.0f}× vert. zoom)</text>
    <text class="label-muted" x="{zx0:.1f}" y="544">420 nm</text>
    <text class="label-muted" x="{zx0+zw:.1f}" y="544" text-anchor="end">700 nm</text>
    <text class="label-muted" x="{zx0+zw/2:.1f}" y="844" text-anchor="middle">Wavelength λ (nm)</text>
    <text class="mono-val" x="{zx_min+12:.1f}" y="{(zd_F_y+zy_min)/2 - 4:.1f}">{key['doublet_total_bow']:.3f} mm</text>
    <text class="label-muted" x="{zx_min+12:.1f}" y="{(zd_F_y+zy_min)/2 + 18:.1f}">total bow</text>
  </g>

  <!-- 6. Provenance & epistemic disclosure footer -->
  <g id="layer-scale-and-provenance">
    <title>Epistemic disclosures and physical sources</title>
    <text class="provenance-text" x="48" y="896">Epistemic status: Schematic ray fans (a–b) for clarity; exact Sellmeier thin-lens focal lengths (c–d).</text>
    <text class="provenance-text" x="1352" y="896" text-anchor="end">Schott Catalog (N-BK7, N-SF11) · Lucid Plate</text>
  </g>
</svg>
"""
    return svg, vert_zoom


def main() -> None:
    rows, key, f_singlet, f_doublet = compute_dispersion()
    OUT.mkdir(parents=True, exist_ok=True)

    with (OUT / "dispersion.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    svg, vert_zoom = build_svg(rows, key, f_singlet, f_doublet)
    (OUT / "plate.svg").write_text(svg, encoding="utf-8", newline="\n")

    # Strip XML declaration for valid HTML5 inline SVG embedding
    svg_html = svg.split("\n", 1)[1] if svg.startswith("<?xml") else svg
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lucid Plate · Achromatic Doublet Dispersion</title>
<style>
  body {{ margin: 0; background: #070B11; display: grid; place-items: center; min-height: 100vh; padding: 20px; box-sizing: border-box; }}
  svg {{ width: 100%; max-width: 1400px; height: auto; box-shadow: 0 18px 60px rgba(0,0,0,0.55); border-radius: 6px; }}
</style>
</head>
<body>
{svg_html}
</body>
</html>
"""
    (OUT / "plate.html").write_text(html, encoding="utf-8", newline="\n")

    (OUT / "caption.txt").write_text(
        f"Achromatic doublet vs. single convex lens chromatic dispersion (f_d = 100.0 mm). "
        f"(a) Schematic optical section of a single positive Schott N-BK7 crown lens (Abbe number V_d = {key['v1']:.2f}), "
        f"which focuses short-wavelength Fraunhofer F-line light (486.1 nm) {abs(key['singlet_F']-F_TARGET):.2f} mm shorter "
        f"and C-line light (656.3 nm) {key['singlet_C']-F_TARGET:.2f} mm longer than d-line light (587.6 nm), yielding a "
        f"+{key['singlet_spread']:.2f} mm axial spread. "
        f"(b) Schematic optical section of a cemented negative high-dispersion N-SF11 flint element (V_d = {key['v2']:.2f}) "
        f"bringing F and C foci into exact coincidence at {key['doublet_F']:.2f} mm (F/C minus d-line offset: {key['doublet_fc_minus_d']:.3f} mm). "
        f"(c–d) Exact thin-lens focal shift computed from published Schott Sellmeier constants across 420–700 nm, with a "
        f"{vert_zoom:.0f}× vertically magnified window revealing the remaining {key['doublet_total_bow']:.3f} mm total parabolic "
        f"secondary spectrum bow down to the {key['doublet_min_lam']:.1f} nm minimum ({key['pct_reduction_total']:.1f}% reduction vs. singlet F–C spread). "
        f"Ray fan angles and axial spreads in panels a–b are schematic for visual clarity.\n",
        encoding="utf-8",
        newline="\n",
    )
    (OUT / "alt.txt").write_text(
        f"Darkfield four-panel optical plate comparing a single N-BK7 convex lens with a cemented N-BK7/N-SF11 achromatic doublet at {F_TARGET:.0f} mm focal length. "
        f"Top schematic panels show continuous ray cross-sections: the singlet splits blue F-line, yellow d-line, and red C-line rays across a {key['singlet_spread']:.2f} mm axial spread, "
        f"while the doublet unites blue F and red C rays at one focal plane with a {key['doublet_fc_minus_d']:.3f} mm d-line offset. "
        f"Bottom panels plot exact Sellmeier focal shifts from 420 to 700 nm, pairing a global spectrum chart with an unobstructed {vert_zoom:.0f}x vertically zoomed inset "
        f"isolating the doublet's {key['doublet_total_bow']:.3f} mm total parabolic secondary spectrum bow ({key['pct_reduction_total']:.1f}% reduction).\n",
        encoding="utf-8",
        newline="\n",
    )
    print(
        f"Built C2 achromatic-doublet plate: spread={key['singlet_spread']:.3f} mm, "
        f"total_bow={key['doublet_total_bow']:.4f} mm at {key['doublet_min_lam']:.1f} nm "
        f"({key['pct_reduction_total']:.1f}% reduction), vert_zoom={vert_zoom:.2f}x"
    )


if __name__ == "__main__":
    main()
