#!/usr/bin/env python3
"""Zero-dependency SVG scientific plate & color-vision craft inspector.

Read-only Python 3.10+ stdlib checker for Lucid Plate:
- Validates SVG XML structure, viewBox, aspect ratio, and semantic layers.
- Measures effective physical font sizes (including <tspan> overrides and uniform
  transform="scale(...)") and stroke weights at target print width (mm).
- Audits accessibility metadata (<title>, <desc>, role="img"), duplicate IDs, and
  relative <image> href availability.
- Evaluates WCAG 2.2 relative luminance contrast (including alpha/opacity compositing
  and invisible same-color text catches), OKLab pairwise perceptual distance, and
  Machado et al. (2009) severity-100 protan/deutan/tritan color-vision views across
  all deduplicated inks.

Mechanical checks never certify scientific accuracy, anatomical fidelity, or human
comprehension. Always inspect rendered plates visually alongside primary sources.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from typing import Any

PT_PER_MM = 72.0 / 25.4
VIEWS = ("original", "gray", "protanomaly", "deuteranomaly", "tritanomaly")
NON_VISUAL_CONTAINERS = frozenset(
    {"defs", "marker", "clipPath", "mask", "pattern", "linearGradient", "radialGradient", "symbol"}
)

# Exact Machado, Oliveira & Fernandes (2009) severity 1.00 (dichromacy limit) matrices
# applied in linearized sRGB space (IEEE TVCG 15(6):1291-1298).
MACHADO_100: dict[str, tuple[tuple[float, float, float], ...]] = {
    "protanomaly": (
        (0.152286, 1.052583, -0.204868),
        (0.114503, 0.786281, 0.099216),
        (-0.003882, -0.048116, 1.051998),
    ),
    "deuteranomaly": (
        (0.367322, 0.860646, -0.227968),
        (0.280085, 0.672501, 0.047413),
        (-0.011820, 0.042940, 0.968881),
    ),
    "tritanomaly": (
        (1.255528, -0.076749, -0.178779),
        (-0.078411, 0.930809, 0.147602),
        (0.004733, 0.691367, 0.303900),
    ),
}

NAMED_COLORS: dict[str, str] = {
    "white": "#FFFFFF",
    "black": "#000000",
    "red": "#FF0000",
    "green": "#008000",
    "blue": "#0000FF",
    "gray": "#808080",
    "grey": "#808080",
    "silver": "#C0C0C0",
    "navy": "#000080",
    "teal": "#008080",
    "maroon": "#800000",
    "olive": "#808000",
    "yellow": "#FFFF00",
    "orange": "#FFA500",
    "gold": "#FFD700",
    "ivory": "#FFFFF0",
}

HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
NUM_UNIT_RE = re.compile(r"^\s*([+-]?(?:\d+\.?\d*|\.\d+))\s*([a-zA-Z%]*)\s*$")
CSS_RULE_RE = re.compile(r"([^{}]+)\{([^{}]+)\}")
SCALE_RE = re.compile(r"scale\(\s*([+-]?(?:\d+\.?\d*|\.\d+))(?:\s*[,\s]\s*([+-]?(?:\d+\.?\d*|\.\d+)))?\s*\)")
MATRIX_RE = re.compile(
    r"matrix\(\s*([+-]?(?:\d+\.?\d*|\.\d+))\s*[,\s]\s*([+-]?(?:\d+\.?\d*|\.\d+))\s*[,\s]\s*"
    r"([+-]?(?:\d+\.?\d*|\.\d+))\s*[,\s]\s*([+-]?(?:\d+\.?\d*|\.\d+))"
)


def local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def normalize_hex(color: str | None) -> str | None:
    if not color:
        return None
    raw = color.strip()
    low = raw.lower()
    if low in ("none", "transparent", "currentcolor") or low.startswith("url("):
        return None
    if low in NAMED_COLORS:
        return NAMED_COLORS[low]
    if HEX_RE.match(raw):
        if len(raw) == 4:
            return "#" + "".join(ch * 2 for ch in raw[1:]).upper()
        return raw.upper()
    m = re.match(r"^rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)$", low)
    if m:
        r, g, b = (max(0, min(255, int(v))) for v in m.groups())
        return f"#{r:02X}{g:02X}{b:02X}"
    return None


def hex_to_srgb(hex_color: str) -> tuple[float, float, float]:
    h = normalize_hex(hex_color)
    if not h:
        raise ValueError(f"Unsupported color specification: {hex_color!r}")
    return (
        int(h[1:3], 16) / 255.0,
        int(h[3:5], 16) / 255.0,
        int(h[5:7], 16) / 255.0,
    )


def srgb_to_hex(rgb: tuple[float, float, float]) -> str:
    r, g, b = (int(round(max(0.0, min(1.0, c)) * 255.0)) for c in rgb)
    return f"#{r:02X}{g:02X}{b:02X}"


def composite_over(fg_hex: str, bg_hex: str, alpha: float) -> str:
    a = max(0.0, min(1.0, alpha))
    if a >= 0.999:
        return fg_hex
    fg = hex_to_srgb(fg_hex)
    bg = hex_to_srgb(bg_hex)
    blended = tuple(a * fg[i] + (1.0 - a) * bg[i] for i in range(3))
    return srgb_to_hex(blended)  # type: ignore[arg-type]


def parse_alpha(raw: str | None) -> float:
    if not raw:
        return 1.0
    try:
        v = float(raw.strip())
    except ValueError:
        return 1.0
    if not math.isfinite(v):
        return 1.0
    return max(0.0, min(1.0, v))


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def linear_to_srgb(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055


def relative_luminance_linear(lin: tuple[float, float, float]) -> float:
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast_ratio(rgb_a: tuple[float, float, float], rgb_b: tuple[float, float, float]) -> float:
    la = relative_luminance_linear(tuple(srgb_to_linear(c) for c in rgb_a))  # type: ignore[arg-type]
    lb = relative_luminance_linear(tuple(srgb_to_linear(c) for c in rgb_b))  # type: ignore[arg-type]
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def linear_to_oklab(lin: tuple[float, float, float]) -> tuple[float, float, float]:
    r, g, b = lin
    l_ = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m_ = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s_ = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l3 = math.copysign(abs(l_) ** (1.0 / 3.0), l_)
    m3 = math.copysign(abs(m_) ** (1.0 / 3.0), m_)
    s3 = math.copysign(abs(s_) ** (1.0 / 3.0), s_)
    L = 0.2104542553 * l3 + 0.7936177850 * m3 - 0.0040720468 * s3
    a = 1.9779984951 * l3 - 2.4285922050 * m3 + 0.4505937099 * s3
    b_val = 0.0259040371 * l3 + 0.7827717662 * m3 - 0.8086757660 * s3
    return (L, a, b_val)


def simulate_view(rgb: tuple[float, float, float], mode: str) -> tuple[float, float, float]:
    lin = (srgb_to_linear(rgb[0]), srgb_to_linear(rgb[1]), srgb_to_linear(rgb[2]))
    if mode == "original":
        sim_lin = lin
    elif mode == "gray":
        y = relative_luminance_linear(lin)
        sim_lin = (y, y, y)
    elif mode in MACHADO_100:
        mat = MACHADO_100[mode]
        sim_lin = tuple(
            max(0.0, min(1.0, row[0] * lin[0] + row[1] * lin[1] + row[2] * lin[2]))
            for row in mat
        )  # type: ignore[assignment]
    else:
        raise ValueError(f"Unknown vision simulation mode: {mode!r}")
    return tuple(round(linear_to_srgb(c) * 255.0) / 255.0 for c in sim_lin)  # type: ignore[return-value]


def screen_palette(
    background: str,
    text_colors: list[str],
    graphic_colors: list[str],
) -> dict[str, Any]:
    bg_hex = normalize_hex(background)
    if not bg_hex:
        raise ValueError(f"Invalid background color: {background!r}")
    bg_rgb = hex_to_srgb(bg_hex)

    # Never drop text matching background: same-color text (1.00:1) is a critical contrast failure!
    clean_text = list(dict.fromkeys(h for c in text_colors if (h := normalize_hex(c))))
    # Deduplicate all graphic inks cleanly without silent truncation; keep bg_hex only if passed explicitly
    clean_gfx = list(dict.fromkeys(h for c in graphic_colors if (h := normalize_hex(c)) and h != bg_hex))

    views_report: dict[str, Any] = {}
    findings: list[str] = []
    advisories: list[str] = []

    for mode in VIEWS:
        sim_bg = simulate_view(bg_rgb, mode)
        text_ratios = {
            h: round(contrast_ratio(simulate_view(hex_to_srgb(h), mode), sim_bg), 2)
            for h in clean_text
        }
        gfx_ratios = {
            h: round(contrast_ratio(simulate_view(hex_to_srgb(h), mode), sim_bg), 2)
            for h in clean_gfx
        }
        min_pair_gap: float | None = None
        closest_pair: list[str] | None = None
        if len(clean_gfx) >= 2:
            labs = {
                h: linear_to_oklab(
                    tuple(srgb_to_linear(c) for c in simulate_view(hex_to_srgb(h), mode))  # type: ignore[arg-type]
                )
                for h in clean_gfx
            }
            for a, b in itertools.combinations(clean_gfx, 2):
                la, lb = labs[a], labs[b]
                dist = 100.0 * math.sqrt((la[0] - lb[0]) ** 2 + (la[1] - lb[1]) ** 2 + (la[2] - lb[2]) ** 2)
                if min_pair_gap is None or dist < min_pair_gap:
                    min_pair_gap = dist
                    closest_pair = [a, b]
        views_report[mode] = {
            "background": srgb_to_hex(sim_bg),
            "text_contrast": text_ratios,
            "graphic_contrast": gfx_ratios,
            "min_graphic_oklab_gap": round(min_pair_gap, 2) if min_pair_gap is not None else None,
            "closest_graphic_pair": closest_pair,
        }

    for h in clean_text:
        worst_mode, worst_ratio = min(
            ((m, views_report[m]["text_contrast"][h]) for m in VIEWS),
            key=lambda item: item[1],
        )
        if worst_ratio < 4.5:
            findings.append(
                f"Text ink {h} against {bg_hex} drops to {worst_ratio:.2f}:1 in {worst_mode} (WCAG normal text floor >= 4.5:1)."
            )

    for h in clean_gfx:
        worst_mode, worst_ratio = min(
            ((m, views_report[m]["graphic_contrast"][h]) for m in VIEWS),
            key=lambda item: item[1],
        )
        if worst_ratio < 3.0:
            advisories.append(
                f"Graphic ink {h} against {bg_hex} measures {worst_ratio:.2f}:1 in {worst_mode} (< 3.0:1); acceptable for muted dividers/tints, otherwise add dark outline or deepen ink."
            )

    for mode in VIEWS:
        gap = views_report[mode]["min_graphic_oklab_gap"]
        pair = views_report[mode]["closest_graphic_pair"]
        if gap is not None and gap < 8.0 and pair:
            advisories.append(
                f"In {mode}, graphic inks {pair[0]} and {pair[1]} are close (OKLab gap {gap:.1f}); ensure shape, dash, or direct labels separate them."
            )

    return {
        "background": bg_hex,
        "text_inks": clean_text,
        "graphic_inks": clean_gfx,
        "views": views_report,
        "findings": findings,
        "advisories": advisories,
    }


def parse_css_rules(svg_root: ET.Element) -> dict[str, dict[str, dict[str, str]]]:
    """Parse tag, .class, tag.class, and #id CSS rules from inline <style> elements."""
    rules: dict[str, dict[str, dict[str, str]]] = {
        "tag": {},
        "class": {},
        "tag_class": {},
        "id": {},
    }
    for el in svg_root.iter():
        if local_tag(el.tag) != "style" or not el.text:
            continue
        cleaned = re.sub(r"/\*.*?\*/", "", el.text, flags=re.S)
        for sel_group, body in CSS_RULE_RE.findall(cleaned):
            decls: dict[str, str] = {}
            for chunk in body.split(";"):
                if ":" in chunk:
                    k, v = chunk.split(":", 1)
                    decls[k.strip().lower()] = v.strip()
            for sel in sel_group.split(","):
                s = sel.strip()
                if not s or " " in s or ":" in s or ">" in s:
                    continue
                if s.startswith("#"):
                    rules["id"].setdefault(s[1:], {}).update(decls)
                elif s.startswith("."):
                    rules["class"].setdefault(s[1:], {}).update(decls)
                elif "." in s:
                    rules["tag_class"].setdefault(s.lower(), {}).update(decls)
                elif re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]*", s):
                    rules["tag"].setdefault(s.lower(), {}).update(decls)
    return rules


def resolve_style(el: ET.Element, rules: dict[str, dict[str, dict[str, str]]]) -> dict[str, str]:
    """Resolve SVG/CSS cascade: presentation attrs -> tag -> .class -> tag.class -> #id -> inline style."""
    tag = local_tag(el.tag).lower()
    resolved: dict[str, str] = {}
    # SVG presentation attributes have specificity 0 and are overridden by CSS rules and inline style
    for prop in ("fill", "stroke", "stroke-width", "font-size", "opacity", "fill-opacity", "stroke-opacity"):
        if prop in el.attrib:
            resolved[prop] = el.attrib[prop].strip()
    if tag in rules["tag"]:
        resolved.update(rules["tag"][tag])
    cls_attr = el.attrib.get("class", "")
    for name in cls_attr.split():
        if name in rules["class"]:
            resolved.update(rules["class"][name])
        tc = f"{tag}.{name}".lower()
        if tc in rules["tag_class"]:
            resolved.update(rules["tag_class"][tc])
    el_id = el.attrib.get("id", "").strip()
    if el_id and el_id in rules["id"]:
        resolved.update(rules["id"][el_id])
    inline = el.attrib.get("style", "")
    for chunk in inline.split(";"):
        if ":" in chunk:
            k, v = chunk.split(":", 1)
            resolved[k.strip().lower()] = v.strip()
    return resolved


def parse_transform_scale(transform: str | None) -> float:
    """Return effective geometric minimum scale factor from scale() or matrix() transforms."""
    if not transform:
        return 1.0
    factor = 1.0
    for sx_s, sy_s in SCALE_RE.findall(transform):
        sx = abs(float(sx_s))
        sy = abs(float(sy_s)) if sy_s else sx
        if math.isfinite(sx) and math.isfinite(sy) and min(sx, sy) > 0:
            factor *= min(sx, sy)
    for a_s, b_s, c_s, d_s in MATRIX_RE.findall(transform):
        a, b, c, d = map(float, (a_s, b_s, c_s, d_s))
        sx = math.hypot(a, b)
        sy = math.hypot(c, d)
        if math.isfinite(sx) and math.isfinite(sy) and min(sx, sy) > 0:
            factor *= min(sx, sy)
    return factor


def parse_length_user_units(raw: str | None) -> float | None:
    if not raw:
        return None
    m = NUM_UNIT_RE.match(raw)
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2).lower()
    if not math.isfinite(val):
        return None
    if unit in ("", "px"):
        return val
    if unit == "pt":
        return val * (96.0 / 72.0)
    if unit == "mm":
        return val * (96.0 / 25.4)
    if unit == "cm":
        return val * (96.0 / 2.54)
    if unit == "in":
        return val * 96.0
    return None


def parse_viewbox(raw: str | None) -> tuple[float, float, float, float] | None:
    if not raw:
        return None
    parts = [p for p in re.split(r"[\s,]+", raw.strip()) if p]
    if len(parts) != 4:
        return None
    try:
        vals = tuple(float(p) for p in parts)
    except ValueError:
        return None
    if not all(math.isfinite(v) for v in vals) or vals[2] <= 0 or vals[3] <= 0:
        return None
    return vals  # type: ignore[return-value]


def detect_background(
    root: ET.Element,
    rules: dict[str, dict[str, dict[str, str]]],
    vb: tuple[float, float, float, float] | None,
) -> str:
    """Detect plate backdrop safely, skipping <defs>/<clipPath>/<mask> and tiny transformed rects."""
    explicit_hit: str | None = None
    full_canvas_hit: str | None = None
    vb_w = vb[2] if vb else None
    vb_h = vb[3] if vb else None

    def scan(el: ET.Element, has_transform: bool = False) -> None:
        nonlocal explicit_hit, full_canvas_hit
        tag = local_tag(el.tag)
        if tag in NON_VISUAL_CONTAINERS:
            return
        cur_transform = has_transform or bool(el.attrib.get("transform", "").strip())
        if tag == "rect":
            st = resolve_style(el, rules)
            hx = normalize_hex(st.get("fill"))
            if hx:
                cls = el.attrib.get("class", "").lower()
                el_id = el.attrib.get("id", "").lower()
                if "plate-bg" in cls or el_id in ("plate-bg", "backdrop", "background"):
                    if explicit_hit is None:
                        explicit_hit = hx
                elif not cur_transform and full_canvas_hit is None:
                    rx = parse_length_user_units(el.attrib.get("x", "0"))
                    ry = parse_length_user_units(el.attrib.get("y", "0"))
                    rw = parse_length_user_units(el.attrib.get("width"))
                    rh = parse_length_user_units(el.attrib.get("height"))
                    is_pct_full = el.attrib.get("width", "").strip() == "100%" and el.attrib.get("height", "").strip() == "100%"
                    covers_vb = (
                        vb_w is not None
                        and vb_h is not None
                        and rw is not None
                        and rh is not None
                        and rw >= 0.8 * vb_w
                        and rh >= 0.8 * vb_h
                        and rx is not None
                        and ry is not None
                        and abs(rx - vb[0]) <= 0.05 * vb_w  # type: ignore[index]
                        and abs(ry - vb[1]) <= 0.05 * vb_h  # type: ignore[index]
                    )
                    if is_pct_full or covers_vb:
                        full_canvas_hit = hx
        for child in el:
            scan(child, cur_transform)

    scan(root)
    return explicit_hit or full_canvas_hit or "#FFFFFF"


def inspect_svg(
    svg_path: Path,
    width_mm: float = 178.0,
    min_font_pt: float = 6.0,
    min_stroke_pt: float = 0.35,
    background_override: str | None = None,
) -> dict[str, Any]:
    if not math.isfinite(width_mm) or width_mm <= 0:
        raise ValueError("--width-mm must be a positive finite number.")
    raw_text = svg_path.read_text(encoding="utf-8")
    root = ET.fromstring(raw_text)
    if local_tag(root.tag) != "svg":
        raise ValueError(f"Expected <svg> root element, got <{local_tag(root.tag)}>.")

    findings: list[str] = []
    advisories: list[str] = []

    vb = parse_viewbox(root.attrib.get("viewBox"))
    if vb is None:
        findings.append("Missing or invalid root viewBox attribute; physical print scaling cannot be computed reliably.")
        scale_pt_per_unit = None
        aspect = None
        height_mm = None
    else:
        _, _, vb_w, vb_h = vb
        scale_pt_per_unit = (width_mm * PT_PER_MM) / vb_w
        aspect = round(vb_w / vb_h, 4)
        height_mm = round(width_mm * (vb_h / vb_w), 2)

    top_children = list(root)
    has_title = any(local_tag(c.tag) == "title" and (c.text or "").strip() for c in top_children)
    has_desc = any(local_tag(c.tag) == "desc" and (c.text or "").strip() for c in top_children)
    role_img = root.attrib.get("role") == "img"
    if not has_title:
        findings.append("Missing non-empty root <title> element for accessibility and document identity.")
    if not has_desc:
        findings.append("Missing non-empty root <desc> element describing finding, viewing plane, and epistemic status.")
    if not role_img:
        advisories.append('Root <svg> lacks role="img" attribute.')

    all_ids = [el.attrib["id"] for el in root.iter() if "id" in el.attrib and el.attrib["id"].strip()]
    dup_ids = sorted(k for k, v in Counter(all_ids).items() if v > 1)
    if dup_ids:
        findings.append(f"Duplicate SVG id values found: {', '.join(dup_ids[:10])}.")

    top_layers = [c.attrib.get("id", "<unnamed>") for c in top_children if local_tag(c.tag) == "g"]
    if not top_layers:
        advisories.append("No top-level semantic <g> layers found; grouping artwork, data, brackets, and labels aids editing.")

    rules = parse_css_rules(root)
    bg_hex = normalize_hex(background_override) if background_override else detect_background(root, rules, vb)
    if not bg_hex:
        raise ValueError(f"Invalid --background color: {background_override!r}")

    text_elements = 0
    font_sizes_pt: list[tuple[float, str]] = []
    subscript_sizes_pt: list[tuple[float, str]] = []
    stroke_widths_pt: list[float] = []
    text_inks: list[str] = []
    graphic_inks: list[str] = []
    images_info: list[dict[str, Any]] = []

    def record_text_run(txt: str, eff: dict[str, str], cum_scale: float, cum_opacity: float, is_sub: bool = False) -> None:
        if not txt.strip():
            return
        fs = parse_length_user_units(eff.get("font-size"))
        if fs is not None and scale_pt_per_unit is not None:
            eff_pt = fs * cum_scale * scale_pt_per_unit
            if is_sub:
                subscript_sizes_pt.append((eff_pt, txt.strip()[:40]))
            else:
                font_sizes_pt.append((eff_pt, txt.strip()[:40]))
        fill_hx = normalize_hex(eff.get("fill")) or "#000000"
        eff_alpha = cum_opacity * parse_alpha(eff.get("fill-opacity"))
        text_inks.append(composite_over(fill_hx, bg_hex, eff_alpha))

    def walk(
        el: ET.Element,
        inherited: dict[str, str],
        cum_scale: float = 1.0,
        cum_opacity: float = 1.0,
        inside_defs: bool = False,
    ) -> None:
        nonlocal text_elements
        tag = local_tag(el.tag)
        if tag in NON_VISUAL_CONTAINERS:
            inside_defs = True

        own = resolve_style(el, rules)
        # Inherit paint and typography cleanly; opacity compounds multiplicatively on groups/elements
        own_opacity = parse_alpha(own.get("opacity"))
        next_opacity = cum_opacity * own_opacity
        next_scale = cum_scale * parse_transform_scale(el.attrib.get("transform"))
        eff = {**inherited, **{k: v for k, v in own.items() if k != "opacity"}}

        if not inside_defs:
            if tag == "text":
                full_txt = "".join(el.itertext()).strip()
                if full_txt:
                    text_elements += 1

                    def walk_tspan_tree(node: ET.Element, parent_eff: dict[str, str], parent_op: float, parent_is_sub: bool = False) -> None:
                        direct_chunks = [node.text or ""] + [ch.tail or "" for ch in node]
                        direct_text = " ".join(c.strip() for c in direct_chunks if c and c.strip())
                        if direct_text:
                            record_text_run(direct_text, parent_eff, next_scale, parent_op, is_sub=parent_is_sub)
                        for child in node:
                            if local_tag(child.tag) == "tspan":
                                c_own = resolve_style(child, rules)
                                c_eff = {**parent_eff, **{k: v for k, v in c_own.items() if k != "opacity"}}
                                c_op = parent_op * parse_alpha(c_own.get("opacity"))
                                c_txt = "".join(child.itertext()).strip()
                                dy_val = parse_length_user_units(child.attrib.get("dy"))
                                is_sub = parent_is_sub or (
                                    dy_val is not None
                                    and abs(dy_val) > 0.5
                                    and len(c_txt) <= 3
                                    and parse_length_user_units(c_eff.get("font-size")) is not None
                                    and parse_length_user_units(parent_eff.get("font-size")) is not None
                                    and (parse_length_user_units(c_eff.get("font-size")) or 0)
                                    < (parse_length_user_units(parent_eff.get("font-size")) or 0)
                                )
                                walk_tspan_tree(child, c_eff, c_op, parent_is_sub=is_sub)

                    walk_tspan_tree(el, eff, next_opacity, parent_is_sub=False)
                return
            elif tag in ("path", "line", "polyline", "polygon", "rect", "circle", "ellipse"):
                el_id = el.attrib.get("id", "").lower()
                el_cls = el.attrib.get("class", "").lower()
                is_bg_rect = tag == "rect" and ("plate-bg" in el_cls or el_id in ("plate-bg", "backdrop", "background"))
                stroke_hx = normalize_hex(eff.get("stroke"))
                fill_hx = normalize_hex(eff.get("fill"))
                if stroke_hx:
                    sw = parse_length_user_units(eff.get("stroke-width") or "1")
                    s_alpha = next_opacity * parse_alpha(eff.get("stroke-opacity"))
                    if sw is not None and sw > 0 and s_alpha > 0 and scale_pt_per_unit is not None:
                        stroke_widths_pt.append(sw * next_scale * scale_pt_per_unit)
                    if not is_bg_rect and s_alpha > 0:
                        graphic_inks.append(composite_over(stroke_hx, bg_hex, s_alpha))
                if fill_hx and not is_bg_rect:
                    f_alpha = next_opacity * parse_alpha(eff.get("fill-opacity"))
                    if f_alpha > 0:
                        comp = composite_over(fill_hx, bg_hex, f_alpha)
                        if comp != bg_hex:
                            graphic_inks.append(comp)
            elif tag == "image":
                href = el.attrib.get("href") or el.attrib.get("{http://www.w3.org/1999/xlink}href") or ""
                if href.startswith("data:"):
                    images_info.append({"href": "<embedded data URI>", "status": "embedded"})
                elif href.startswith(("http://", "https://")):
                    images_info.append({"href": href, "status": "remote"})
                    advisories.append(
                        f"External remote image URL referenced ({href}); prefer local or embedded artwork for offline portability."
                    )
                elif href:
                    target = (svg_path.parent / href).resolve()
                    exists = target.is_file()
                    images_info.append({"href": href, "status": "ok" if exists else "missing"})
                    if not exists:
                        findings.append(f"Referenced local <image> asset not found relative to SVG: {href}")

        for child in el:
            walk(child, eff, next_scale, next_opacity, inside_defs)

    walk(root, {})

    if text_elements == 0:
        findings.append("No live editable <text> elements found; avoid flattening labels into paths or baking text into rasters.")

    min_pt = min((pt for pt, _ in font_sizes_pt), default=None)
    max_pt = max((pt for pt, _ in font_sizes_pt), default=None)
    if font_sizes_pt:
        smallest_pt, smallest_sample = min(font_sizes_pt, key=lambda x: x[0])
        if smallest_pt < min_font_pt - 0.05:
            findings.append(
                f"Smallest body text scales to {smallest_pt:.2f} pt at {width_mm:g} mm ({smallest_sample!r}); target >= {min_font_pt:g} pt."
            )
        elif smallest_pt < min_font_pt + 0.5:
            advisories.append(
                f"Smallest body text is {smallest_pt:.2f} pt at {width_mm:g} mm ({smallest_sample!r}); inspect print legibility closely."
            )

    if subscript_sizes_pt:
        sub_min_pt, sub_sample = min(subscript_sizes_pt, key=lambda x: x[0])
        sub_floor = max(4.5, min_font_pt - 1.2)
        if sub_min_pt < sub_floor - 0.05:
            findings.append(
                f"Smallest subscript/superscript scales to {sub_min_pt:.2f} pt at {width_mm:g} mm ({sub_sample!r}); target >= {sub_floor:g} pt."
            )

    min_sw = min(stroke_widths_pt, default=None)
    if min_sw is not None and min_sw < min_stroke_pt - 0.01:
        findings.append(
            f"Thinnest visible stroke scales to {min_sw:.3f} pt at {width_mm:g} mm; target >= {min_stroke_pt:g} pt to avoid print dropout."
        )

    # Deduplicate ALL extracted inks BEFORE screening so downstream data layers are never dropped
    dedup_text_inks = list(dict.fromkeys(text_inks))
    dedup_graphic_inks = list(dict.fromkeys(graphic_inks))
    color_report = screen_palette(bg_hex, dedup_text_inks, dedup_graphic_inks)
    findings.extend(color_report["findings"])
    advisories.extend(color_report["advisories"])

    return {
        "file": str(svg_path),
        "target_width_mm": width_mm,
        "placed_height_mm": height_mm,
        "viewBox": list(vb) if vb else None,
        "aspect_ratio": aspect,
        "accessibility": {
            "title": has_title,
            "desc": has_desc,
            "role_img": role_img,
        },
        "top_layers": top_layers,
        "duplicate_ids": dup_ids,
        "live_text_count": text_elements,
        "effective_font_pt_range": [round(min_pt, 2), round(max_pt, 2)] if min_pt is not None and max_pt is not None else [],
        "subscript_min_pt": round(min(pt for pt, _ in subscript_sizes_pt), 2) if subscript_sizes_pt else None,
        "min_effective_stroke_pt": round(min_sw, 3) if min_sw is not None else None,
        "images": images_info,
        "color_screening": {
            "background": color_report["background"],
            "text_inks": color_report["text_inks"],
            "graphic_inks_screened": color_report["graphic_inks"],
            "graphic_inks_total_distinct": len(color_report["graphic_inks"]),
            "views": color_report["views"],
        },
        "findings": sorted(set(findings)),
        "advisories": sorted(set(advisories)),
        "scope_note": "Mechanical XML, print-scaling, and simulated CVD checks never certify scientific accuracy, anatomical fidelity, or human comprehension.",
    }


def inspect_palette_file(palette_path: Path) -> dict[str, Any]:
    data = json.loads(palette_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "background" not in data:
        raise ValueError("Palette JSON must be an object containing at least 'background'.")
    text = data.get("text", [])
    graphics = data.get("graphics", data.get("colors", []))
    if not isinstance(text, list) or not isinstance(graphics, list):
        raise ValueError("'text' and 'graphics'/'colors' must be JSON lists of color strings.")
    result = screen_palette(str(data["background"]), [str(c) for c in text], [str(c) for c in graphics])
    result["file"] = str(palette_path)
    result["scope_note"] = "Simulated CVD and WCAG luminance checks are screening aids, not proof of print or individual reader accessibility."
    return result


def print_human_report(report: dict[str, Any]) -> None:
    print(f"Lucid Plate Inspector · {report.get('file')}")
    if "viewBox" in report:
        vb = report["viewBox"]
        print(
            f"  Geometry: viewBox={vb} · target={report['target_width_mm']:g} mm × {report['placed_height_mm']} mm"
        )
        print(
            f"  Text & strokes: {report['live_text_count']} live text nodes · font range={report['effective_font_pt_range']} pt (sub_min={report['subscript_min_pt']}) · min stroke={report['min_effective_stroke_pt']} pt"
        )
        acc = report["accessibility"]
        print(
            f"  Accessibility & layers: title={acc['title']} desc={acc['desc']} role_img={acc['role_img']} · layers={report['top_layers']}"
        )
        if report["images"]:
            print(f"  Embedded/linked images: {report['images']}")
        cs = report["color_screening"]
        print(f"  Background ink: {cs['background']} · text inks: {cs['text_inks']} · distinct graphic inks screened: {cs['graphic_inks_total_distinct']}")
    else:
        print(f"  Background: {report['background']} · text={report['text_inks']} · graphics={report['graphic_inks']}")
        for mode, info in report["views"].items():
            print(
                f"  [{mode:13s}] text={info['text_contrast']} gfx={info['graphic_contrast']} min_oklab_gap={info['min_graphic_oklab_gap']}"
            )
    if report["findings"]:
        print("  FINDINGS (actionable fixes):")
        for f in report["findings"]:
            print(f"    - {f}")
    else:
        print("  FINDINGS: none")
    if report["advisories"]:
        print("  ADVISORIES (visual inspection items):")
        for a in report["advisories"]:
            print(f"    - {a}")
    print(f"  Note: {report['scope_note']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only zero-dependency SVG scientific plate and CVD palette inspector."
    )
    parser.add_argument("svg", nargs="?", type=Path, help="Path to an SVG scientific plate")
    parser.add_argument("--palette", type=Path, help="Path to a palette JSON file to screen")
    parser.add_argument("--width-mm", type=float, default=178.0, help="Target print width in mm (default: 178)")
    parser.add_argument("--min-font-pt", type=float, default=6.0, help="Minimum effective body text size in pt (default: 6.0)")
    parser.add_argument("--min-stroke-pt", type=float, default=0.35, help="Minimum effective stroke weight in pt (default: 0.35)")
    parser.add_argument("--background", help="Override detected plate background hex color")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON report")
    args = parser.parse_args(argv)

    if bool(args.svg) == bool(args.palette):
        parser.error("Provide either an SVG path OR --palette PATH.")

    try:
        if args.svg:
            report = inspect_svg(
                args.svg,
                width_mm=args.width_mm,
                min_font_pt=args.min_font_pt,
                min_stroke_pt=args.min_stroke_pt,
                background_override=args.background,
            )
        else:
            report = inspect_palette_file(args.palette)
    except (OSError, ValueError, ET.ParseError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print_human_report(report)
    return 1 if report["findings"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
