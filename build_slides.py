"""Vong presentation: Modern Academic visual refinement (27 slides).

Install Noto Sans (Regular/Bold/Italic) on the build machine.
Set VONG_SLIDE_FONT to override the family if required.
The existing assets directory and all benchmark values are retained.
"""

from __future__ import annotations

from copy import deepcopy
import os
from pathlib import Path
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

BASE_DIR = Path(__file__).resolve().parent
ASSETS = BASE_DIR / "assets"
ICONS_DIR = ASSETS / "icons"
PROC_DIR = ASSETS / "processed"
OUT_PPTX = BASE_DIR / "presentation.pptx"

FONT_MAIN = os.environ.get("VONG_SLIDE_FONT", "Noto Sans")

C_BG_LIGHT = RGBColor(248, 250, 252)
C_NAVY = RGBColor(20, 40, 68)
C_BLUE = RGBColor(37, 99, 235)
C_AMBER = RGBColor(180, 83, 9)
C_GOLD = RGBColor(250, 190, 93)
C_GRAY = RGBColor(82, 97, 118)
C_BORDER = RGBColor(220, 227, 236)
C_WHITE = RGBColor(255, 255, 255)

C_BLUE_TINT = RGBColor(232, 240, 255)
C_AMBER_TINT = RGBColor(255, 245, 229)
C_ZEBRA = RGBColor(244, 247, 251)
C_LIGHT_TEXT = RGBColor(203, 213, 225)
C_LIGHT_BLUE = RGBColor(147, 197, 253)
C_DARK_DIVIDER = RGBColor(59, 79, 108)
C_BAR_GRAY1 = RGBColor(203, 213, 225)
C_BAR_GRAY2 = RGBColor(137, 154, 176)

MARGIN_X = 0.70
CONTENT_W = 11.933
GUTTER = 0.25
COL_W = (CONTENT_W - 11 * GUTTER) / 12.0


def col_x(c: int) -> float:
    return MARGIN_X + c * (COL_W + GUTTER)


def col_w(span: int) -> float:
    return span * COL_W + (span - 1) * GUTTER


# =============================================================================
# Assets
# =============================================================================

def _draw_icon_png(name: str, color_rgb: RGBColor, out_path: Path, size: int = 128) -> None:
    scale = 4
    s = size * scale
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rgb = (color_rgb[0], color_rgb[1], color_rgb[2], 255)
    u = s / 24.0
    sw = max(2, int(round(2.1 * u)))

    def p(x, y):
        return (x * u, y * u)

    def line(pts):
        d.line([p(x, y) for x, y in pts], fill=rgb, width=sw, joint="curve")

    def circle(cx, cy, r):
        d.ellipse([p(cx - r, cy - r), p(cx + r, cy + r)], outline=rgb, width=sw)

    def rrect(x0, y0, x1, y1, rad):
        d.rounded_rectangle([p(x0, y0), p(x1, y1)], radius=rad * u, outline=rgb, width=sw)

    if name == "mic":
        rrect(9, 2, 15, 13, 3)
        d.arc([p(5, 8), p(19, 17)], start=0, end=180, fill=rgb, width=sw)
        line([(12, 17), (12, 21)])
        line([(8, 21), (16, 21)])
    elif name == "alert":
        line([(12, 3), (21.5, 19.5), (2.5, 19.5), (12, 3)])
        line([(12, 9.5), (12, 13.5)])
        d.ellipse([p(11.1, 15.8), p(12.9, 17.6)], fill=rgb)
    elif name == "waveform":
        for x, y0, y1 in [(3, 10, 14), (7, 6, 18), (11, 3, 21), (15, 7, 17), (19, 9, 15)]:
            line([(x, y0), (x, y1)])
    elif name == "cpu":
        rrect(5, 5, 19, 19, 2)
        rrect(9, 9, 15, 15, 1)
        for v in (9, 12, 15):
            line([(v, 2), (v, 5)])
            line([(v, 19), (v, 22)])
            line([(2, v), (5, v)])
            line([(19, v), (22, v)])
    elif name == "layers":
        line([(12, 3), (21, 8), (12, 13), (3, 8), (12, 3)])
        line([(3, 12.5), (12, 17.5), (21, 12.5)])
        line([(3, 17), (12, 22), (21, 17)])
    elif name == "check":
        circle(12, 12, 9)
        line([(8.5, 12.5), (11, 15), (16, 9.5)])
    elif name == "globe":
        circle(12, 12, 9.5)
        d.ellipse([p(8, 2.5), p(16, 21.5)], outline=rgb, width=sw)
        line([(2.8, 9.5), (21.2, 9.5)])
        line([(2.8, 14.5), (21.2, 14.5)])
    elif name == "browser":
        rrect(2.5, 4, 21.5, 20, 2)
        line([(2.5, 9), (21.5, 9)])
        d.ellipse([p(5.5, 6), p(6.8, 7.3)], fill=rgb)
        d.ellipse([p(8.2, 6), p(9.5, 7.3)], fill=rgb)
    elif name == "sliders":
        for y, kx in [(6, 9), (12, 15), (18, 10)]:
            line([(3, y), (kx - 2, y)])
            line([(kx + 2, y), (21, y)])
            circle(kx, y, 2)
    elif name == "book":
        rrect(4, 3, 20, 21, 2)
        line([(8, 3), (8, 21)])
        line([(11.5, 8.5), (16.5, 8.5)])
        line([(11.5, 12.5), (16.5, 12.5)])
    elif name == "scissors":
        circle(6.5, 6.5, 2.8)
        circle(6.5, 17.5, 2.8)
        line([(8.7, 8.4), (20, 17.5)])
        line([(8.7, 15.6), (20, 6.5)])
    elif name == "arrow_up":
        circle(12, 12, 9)
        line([(12, 16), (12, 8)])
        line([(8.5, 11.5), (12, 8), (15.5, 11.5)])
    elif name == "play":
        d.polygon([p(7, 5), p(19.5, 12), p(7, 19)], fill=rgb)

    im = im.resize((size, size), Image.Resampling.LANCZOS)
    im.save(out_path, "PNG")


def prepare_assets() -> dict[str, Path]:
    ICONS_DIR.mkdir(parents=True, exist_ok=True)
    PROC_DIR.mkdir(parents=True, exist_ok=True)

    icon_specs = [
        ("mic", C_BLUE),
        ("alert", C_AMBER),
        ("waveform", C_BLUE),
        ("cpu", C_BLUE),
        ("layers", C_BLUE),
        ("check", C_BLUE),
        ("globe", C_BLUE),
        ("browser", C_BLUE),
        ("sliders", C_BLUE),
        ("book", C_BLUE),
        ("scissors", C_BLUE),
        ("arrow_up", C_BLUE),
        ("cpu_white", C_WHITE),
        ("play_gray", C_GRAY),
        ("play_blue", C_BLUE),
    ]
    paths: dict[str, Path] = {}
    for key, col in icon_specs:
        base_name = key.replace("_white", "").replace("_gray", "").replace("_blue", "")
        out = ICONS_DIR / f"{key}.png"
        _draw_icon_png(base_name, col, out)
        paths[key] = out

    # Accept the original source screenshot or an already-cropped replacement.
    original_studio = ASSETS / "vong-studio.jpg"
    cropped_studio = ASSETS / "vong-studio-clean.png"
    if original_studio.exists():
        im = Image.open(original_studio).convert("RGBA").crop((80, 140, 2320, 2300))
    else:
        im = Image.open(cropped_studio).convert("RGBA")
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([(0, 0), im.size], radius=28, fill=255)
    im.putalpha(mask)
    studio_out = PROC_DIR / "vong-studio-clean.png"
    im.save(studio_out, "PNG")
    paths["studio_clean"] = studio_out
    return paths


# =============================================================================
# Shape & Typography Helpers
# =============================================================================

def disable_shadow(shape) -> None:
    spPr = shape._element.spPr
    for tag in ("a:effectLst", "a:effectDag"):
        old = spPr.find(qn(tag))
        if old is not None:
            spPr.remove(old)
    spPr.append(OxmlElement("a:effectLst"))
    # Prevent the default Office theme from re-introducing shadows in Impress.
    style = shape._element.find(qn("p:style"))
    if style is not None:
        effect_ref = style.find(qn("a:effectRef"))
        if effect_ref is not None:
            effect_ref.set("idx", "0")
    # An explicit effectDag is not needed; the empty effect list is intentional.


def apply_soft_shadow(shape) -> None:
    spPr = shape._element.spPr
    for tag in ("a:effectLst", "a:effectDag"):
        old = spPr.find(qn(tag))
        if old is not None:
            spPr.remove(old)
    eff = OxmlElement("a:effectLst")
    shdw = OxmlElement("a:outerShdw")
    shdw.set("blurRad", "101600")
    shdw.set("dist", "38100")
    shdw.set("dir", "5400000")
    shdw.set("algn", "ctr")
    shdw.set("rotWithShape", "0")
    srgb = OxmlElement("a:srgbClr")
    srgb.set("val", "0B1F44")
    alpha = OxmlElement("a:alpha")
    alpha.set("val", "18000")
    srgb.append(alpha)
    shdw.append(srgb)
    eff.append(shdw)
    spPr.append(eff)


def set_shape_alpha(shape, alpha_pct: int) -> None:
    solid = shape._element.spPr.find(qn("a:solidFill"))
    if solid is not None and len(solid) > 0:
        clr = solid[0]
        for old in clr.findall(qn("a:alpha")):
            clr.remove(old)
        a = OxmlElement("a:alpha")
        a.set("val", str(int(alpha_pct * 1000)))
        clr.append(a)


def set_line_arrow(line_shape, arrow_end: bool = True) -> None:
    ln = line_shape.line._get_or_add_ln()
    if arrow_end:
        tail = OxmlElement("a:tailEnd")
        tail.set("type", "triangle")
        tail.set("w", "med")
        tail.set("len", "med")
        ln.append(tail)


def set_bu_none(paragraph) -> None:
    pPr = paragraph._p.get_or_add_pPr()
    for tag in ("a:buChar", "a:buAutoNum", "a:buBlip", "a:buNone"):
        old = pPr.find(qn(tag))
        if old is not None:
            pPr.remove(old)
    pPr.append(OxmlElement("a:buNone"))


def set_cell_border(cell, color_hex: str = "D8DFEA", width_pt: float = 0.75) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        old = tcPr.find(qn(f"a:{edge}"))
        if old is not None:
            tcPr.remove(old)
        ln = OxmlElement(f"a:{edge}")
        ln.set("w", str(int(width_pt * 12700)))
        ln.set("cap", "flat")
        ln.set("cmpd", "sng")
        ln.set("algn", "ctr")
        if edge in ("lnL", "lnR"):
            ln.append(OxmlElement("a:noFill"))
        else:
            sf = OxmlElement("a:solidFill")
            sc = OxmlElement("a:srgbClr")
            sc.set("val", color_hex)
            sf.append(sc)
            ln.append(sf)
        tcPr.append(ln)


def set_cell_margins(cell, l=0.10, r=0.10, t=0.06, b=0.06) -> None:
    cell.margin_left = Inches(l)
    cell.margin_right = Inches(r)
    cell.margin_top = Inches(t)
    cell.margin_bottom = Inches(b)


def set_run_font(run):
    run.font.name = FONT_MAIN
    rp = run._r.get_or_add_rPr()
    rp.set("lang", "vi-VN")
    for tag in ("ea", "cs"):
        el = rp.find(qn(f"a:{tag}"))
        if el is None:
            el = OxmlElement(f"a:{tag}")
            rp.append(el)
        el.set("typeface", FONT_MAIN)


def add_run(p, text: str, size: float, bold: bool = False, italic: bool = False, color: RGBColor = C_NAVY):
    r = p.add_run()
    r.text = text
    set_run_font(r)
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return r


def add_textbox(
    slide, left: float, top: float, width: float, height: float,
    lines: list[list[tuple[str, bool, RGBColor | None]]],
    size: float = 20, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
    space_after: float = 6, line_spacing: float = 1.15,
    italic: bool = False,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    for idx, runs in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        p.line_spacing = min(line_spacing, 1.16)
        set_bu_none(p)
        for txt, is_bold, col in runs:
            add_run(p, txt, size=size, bold=is_bold, italic=italic, color=col or C_NAVY)
    return tb


def add_card(
    slide, left: float, top: float, width: float, height: float,
    fill: RGBColor = C_WHITE, border: RGBColor | None = C_BORDER,
    border_pt: float = 1.0, radius: float = 0.04, shadow: bool = False,
):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.adjustments[0] = min(radius, 0.035)
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if border is not None:
        shp.line.color.rgb = border
        shp.line.width = Pt(min(border_pt, 1.0))
    else:
        shp.line.fill.background()
    disable_shadow(shp)
    return shp


def add_rect(slide, left: float, top: float, width: float, height: float, fill: RGBColor):
    r = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    r.fill.solid()
    r.fill.fore_color.rgb = fill
    r.line.fill.background()
    disable_shadow(r)
    return r


def add_connector(slide, x1: float, y1: float, x2: float, y2: float, color: RGBColor = C_BLUE, width_pt: float = 1.5, arrow: bool = True):
    conn = slide.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = color
    conn.line.width = Pt(min(width_pt, 1.4))
    disable_shadow(conn)
    if arrow:
        set_line_arrow(conn, True)
    return conn


def add_soundwave_motif(slide, right_x: float = 12.63, top_y: float = 0.90, height: float = 3.55, bars: int = 18) -> None:
    heights = [0.22, 0.36, 0.54, 0.42, 0.75, 0.96, 0.65, 0.88, 1.00, 0.72, 0.92, 0.60, 0.80, 0.48, 0.64, 0.38, 0.28, 0.18]
    bar_w = 0.10
    gap = 0.09
    total_w = bars * bar_w + (bars - 1) * gap
    start_x = right_x - total_w
    mid_y = top_y + height / 2.0
    for i in range(bars):
        h_frac = heights[i % len(heights)]
        bh = height * h_frac
        by = mid_y - bh / 2.0
        bx = start_x + i * (bar_w + gap)
        pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(bx), Inches(by), Inches(bar_w), Inches(bh))
        pill.adjustments[0] = 0.5
        pill.fill.solid()
        pill.fill.fore_color.rgb = C_BLUE if i % 2 == 0 else C_WHITE
        set_shape_alpha(pill, 18 if i % 2 == 0 else 12)
        pill.line.fill.background()
        disable_shadow(pill)


# =============================================================================
# Slide Master & Layouts
# =============================================================================

def _inject_layout_shapes(layout, shapes_list) -> None:
    existing_ids = [int(el.get("id", 0)) for el in layout._element.cSld.spTree.iter() if el.tag.endswith("cNvPr") and el.get("id", "").isdigit()]
    next_id = (max(existing_ids) if existing_ids else 100) + 1
    for sp in shapes_list:
        el = deepcopy(sp)
        for cNvPr in el.iter():
            if cNvPr.tag.endswith("cNvPr"):
                cNvPr.set("id", str(next_id))
                next_id += 1
        layout._element.cSld.spTree.append(el)


def setup_master_and_layouts(prs: Presentation) -> None:
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    tmp = prs.slides.add_slide(prs.slide_layouts[6])
    ftr = tmp.shapes.add_textbox(Inches(0.70), Inches(7.02), Inches(9.50), Inches(0.28))
    ftr.text_frame.margin_left = ftr.text_frame.margin_top = Inches(0)
    ftr.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT
    r_ftr = ftr.text_frame.paragraphs[0].add_run()
    r_ftr.text = "Vọng  /  Đồ án Xử lý tiếng nói"
    set_run_font(r_ftr)
    r_ftr.font.size = Pt(10.5)
    r_ftr.font.color.rgb = C_GRAY

    pg = tmp.shapes.add_textbox(Inches(11.30), Inches(7.02), Inches(1.333), Inches(0.28))
    pg.text_frame.margin_right = pg.text_frame.margin_top = Inches(0)
    p_pg = pg.text_frame.paragraphs[0]
    p_pg.alignment = PP_ALIGN.RIGHT
    fld = OxmlElement("a:fld")
    fld.set("id", "{B6F15528-F12F-4F29-8B29-9C35C35C1111}")
    fld.set("type", "slidenum")
    rPr = OxmlElement("a:rPr")
    rPr.set("lang", "vi-VN")
    rPr.set("sz", "1100")
    sf = OxmlElement("a:solidFill")
    sc = OxmlElement("a:srgbClr")
    sc.set("val", "5B6577")
    sf.append(sc)
    rPr.append(sf)
    lat = OxmlElement("a:latin")
    lat.set("typeface", FONT_MAIN)
    rPr.append(lat)
    fld.append(rPr)
    t_el = OxmlElement("a:t")
    t_el.text = "‹#›"
    fld.append(t_el)
    p_pg._p.append(fld)

    layout_names = {
        0: "(A) Bìa và Kết",
        1: "(B) Chuyển phần",
        2: "(C) Hình lớn và Kết luận",
        3: "(D) Số nhấn và Bằng chứng",
        4: "(E) Hai cột so sánh",
        5: "(F) Sơ đồ quy trình",
    }

    for idx in range(6):
        ly = prs.slide_layouts[idx]
        ly.name = layout_names[idx]
        bg = ly.background
        bg.fill.solid()
        if idx in (0, 1):
            bg.fill.fore_color.rgb = C_NAVY
        else:
            bg.fill.fore_color.rgb = C_BG_LIGHT
            _inject_layout_shapes(ly, [ftr._element, pg._element])

        to_remove = []
        for ph in ly.placeholders:
            pi = ph.placeholder_format.idx
            if pi == 0:
                if idx == 0:
                    ph.left, ph.top, ph.width, ph.height = Inches(0.70), Inches(1.65), Inches(8.60), Inches(2.15)
                elif idx == 1:
                    ph.left, ph.top, ph.width, ph.height = Inches(0.70), Inches(3.55), Inches(11.933), Inches(1.40)
                else:
                    ph.left, ph.top, ph.width, ph.height = Inches(0.70), Inches(0.42), Inches(11.933), Inches(0.95)
                for defRPr in ph._element.iter():
                    if defRPr.tag.endswith("defRPr") or defRPr.tag.endswith("rPr"):
                        defRPr.set("cap", "none")
            else:
                to_remove.append(ph)
        for ph in to_remove:
            sp = ph._element
            sp.getparent().remove(sp)

    rId = prs.slides._sldIdLst[0].rId
    prs.part.drop_rel(rId)
    del prs.slides._sldIdLst[0]


def make_slide(prs: Presentation, layout_idx: int, title_text: str, title_size: float = 32, dark: bool = False):
    slide = prs.slides.add_slide(prs.slide_layouts[layout_idx])
    if dark and layout_idx >= 2:
        bg = slide.background
        bg.fill.solid()
        bg.fill.fore_color.rgb = C_NAVY
    t_shape = slide.shapes.title
    if layout_idx == 0:
        t_shape.left, t_shape.top, t_shape.width, t_shape.height = Inches(0.70), Inches(1.65), Inches(8.60), Inches(2.15)
    elif layout_idx == 1:
        t_shape.left, t_shape.top, t_shape.width, t_shape.height = Inches(0.70), Inches(3.45), Inches(11.933), Inches(1.40)
    else:
        t_shape.left, t_shape.top, t_shape.width, t_shape.height = Inches(0.70), Inches(0.42), Inches(11.933), Inches(0.95)
    tf = t_shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)

    lines = title_text.split("\n")
    for idx, ln_txt in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.line_spacing = 1.03
        p.space_after = Pt(0)
        set_bu_none(p)
        r = p.add_run()
        r.text = ln_txt
        set_run_font(r)
        r.font.size = Pt(title_size if layout_idx < 2 else min(title_size, 30))
        r.font.bold = True
        r.font.color.rgb = C_WHITE if (dark or layout_idx in (0, 1)) else C_NAVY
        r._r.get_or_add_rPr().set("cap", "none")
    if layout_idx >= 2 and not dark:
        # Small visual anchor, not a full-width decorative header.
        add_rect(slide, 0.70, 1.29, 0.60, 0.04, C_BLUE)
    return slide


def add_section_divider(prs: Presentation, part_num: str, part_title: str) -> None:
    s = make_slide(prs, 1, part_title, title_size=38, dark=True)
    s.shapes.title.top = Inches(3.05)
    s.shapes.title.width = Inches(9.2)
    s.shapes.title.height = Inches(1.55)
    add_soundwave_motif(s, right_x=12.63, top_y=1.95, height=3.20, bars=14)
    add_textbox(s, 0.70, 1.55, 4.0, 0.42, [[("PHẦN " + part_num + " / 06", True, C_LIGHT_BLUE)]], size=15, space_after=0)
    add_rect(s, 0.70, 2.22, 0.65, 0.045, C_GOLD)
    # Section progress: six short rules, active section is brighter.
    for i in range(6):
        add_rect(s, 0.70 + i * 0.48, 6.70, 0.37, 0.045, C_LIGHT_BLUE if i < int(part_num) else C_DARK_DIVIDER)


def add_styled_table(
    slide, left: float, top: float, width: float, height: float,
    col_widths: list[float], data: list[list[str]],
    font_size: float = 14.5,
    header_fill: RGBColor = C_NAVY,
    col0_fill: RGBColor | None = None,
    bold_rows: set[int] | None = None,
    cell_fills: dict[tuple[int, int], RGBColor] | None = None,
    bold_cells: set[tuple[int, int]] | None = None,
    center_cols: set[int] | None = None,
    right_cols: set[int] | None = None,
):
    rows, cols = len(data), len(data[0])
    t_shape = slide.shapes.add_table(rows, cols, Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = t_shape.table
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)

    bold_rows = bold_rows or set()
    cell_fills = cell_fills or {}
    bold_cells = bold_cells or set()
    center_cols = center_cols or set()
    right_cols = right_cols or set()

    for r_i, row_vals in enumerate(data):
        for c_i, val in enumerate(row_vals):
            cell = tbl.cell(r_i, c_i)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            set_cell_margins(cell, l=0.11, r=0.11, t=0.055, b=0.055)
            set_cell_border(cell, "E0E6EF" if r_i > 0 else "C7D5E8", 0.65)

            fill = cell.fill
            fill.solid()
            if r_i == 0:
                fill.fore_color.rgb = C_BLUE_TINT
            elif (r_i, c_i) in cell_fills:
                fill.fore_color.rgb = cell_fills[(r_i, c_i)]
            elif c_i == 0 and col0_fill is not None:
                fill.fore_color.rgb = col0_fill
            else:
                fill.fore_color.rgb = C_WHITE if r_i % 2 == 1 else C_ZEBRA

            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            if c_i in center_cols:
                p.alignment = PP_ALIGN.CENTER
            elif c_i in right_cols:
                p.alignment = PP_ALIGN.RIGHT
            else:
                p.alignment = PP_ALIGN.LEFT
            set_bu_none(p)

            is_hdr = (r_i == 0)
            is_bold = is_hdr or (r_i in bold_rows) or ((r_i, c_i) in bold_cells) or (c_i == 0 and col0_fill is not None)
            clr = C_NAVY
            if not is_hdr and (r_i, c_i) in bold_cells and c_i > 0:
                clr = C_BLUE
            p.line_spacing = 1.04
            add_run(p, val, size=font_size, bold=is_bold, color=clr)
    return t_shape


def style_column_chart(
    chart, title: str, series_colors: list[RGBColor],
    max_scale: float | None = None,
    num_fmt: str = '0.00"%"',
    label_size: float = 12,
    legend_size: float = 12,
):
    chart.has_title = True
    chart.chart_title.has_text_frame = True
    p_t = chart.chart_title.text_frame.paragraphs[0]
    r_t = p_t.add_run()
    r_t.text = title
    r_t.font.name = FONT_MAIN
    r_t.font.size = Pt(15)
    r_t.font.bold = True
    r_t.font.color.rgb = C_NAVY

    chart.chart_style = 2
    chart.font.name = FONT_MAIN
    chart.font.color.rgb = C_NAVY
    for target in (chart._element, chart._element.find(qn("c:chart")).find(qn("c:plotArea"))):
        if target is None:
            continue
        prev = target.find(qn("c:spPr"))
        if prev is not None:
            target.remove(prev)
        sp = OxmlElement("c:spPr")
        sp.append(OxmlElement("a:noFill"))
        ln = OxmlElement("a:ln")
        ln.append(OxmlElement("a:noFill"))
        sp.append(ln)
        target.append(sp)
    plot = chart.plots[0]
    plot.has_data_labels = True
    plot.gap_width = 90
    plot.overlap = -8
    dl = plot.data_labels
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.number_format = num_fmt
    dl.font.name = FONT_MAIN
    dl.font.size = Pt(label_size)
    dl.font.bold = True
    dl.font.color.rgb = C_NAVY

    for idx, ser in enumerate(chart.series):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = series_colors[idx]
        ser.format.line.fill.background()

    val_ax = chart.value_axis
    val_ax.has_major_gridlines = False
    val_ax.has_minor_gridlines = False
    val_ax.visible = False
    val_ax.maximum_scale = max_scale
    val_ax.minimum_scale = 0.0

    cat_ax = chart.category_axis
    cat_ax.tick_labels.font.name = FONT_MAIN
    cat_ax.tick_labels.font.size = Pt(12)
    cat_ax.tick_labels.font.color.rgb = C_NAVY
    cat_ax.format.line.color.rgb = C_BORDER
    cat_ax.format.line.width = Pt(1.0)

    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.include_in_layout = False
    chart.legend.font.name = FONT_MAIN
    chart.legend.font.size = Pt(legend_size)
    chart.legend.font.color.rgb = C_GRAY


# =============================================================================
# Presentation Content
# =============================================================================

def build_presentation() -> None:
    icons = prepare_assets()
    prs = Presentation()
    setup_master_and_layouts(prs)

    # Cover
    s1 = make_slide(
        prs, 0,
        "Tổng hợp tiếng nói\nzero-shot và đa ngôn ngữ",
        title_size=39, dark=True,
    )
    s1.shapes.title.top = Inches(1.94)
    s1.shapes.title.width = Inches(9.25)
    s1.shapes.title.height = Inches(1.75)
    add_soundwave_motif(s1, right_x=12.63, top_y=1.1, height=3.60, bars=15)
    add_textbox(s1, 0.70, 3.73, 9.20, 0.50,
                [[("Khảo sát và xây dựng ứng dụng Vọng", False, C_LIGHT_BLUE)]],
                size=24, space_after=0)

    add_card(s1, 0.70, 0.50, 0.90, 0.90, fill=C_WHITE, border=None, radius=0.14)
    s1.shapes.add_picture(str(ASSETS / "logo.png"), Inches(0.79), Inches(0.59), Inches(0.72), Inches(0.72))
    add_textbox(
        s1, 1.78, 0.56, 8.20, 0.78,
        [
            [("Đại học Quốc gia Thành phố Hồ Chí Minh", True, C_WHITE)],
            [("Trường Đại học Khoa học Tự nhiên — Khoa Công nghệ Thông tin", False, C_LIGHT_TEXT)],
        ],
        size=14, anchor=MSO_ANCHOR.MIDDLE, space_after=3, line_spacing=1.10,
    )
    add_textbox(s1, 0.70, 4.35, 8.60, 0.36, [[("Môn Xử lý tiếng nói", False, C_LIGHT_TEXT)]], size=15, space_after=0)

    add_rect(s1, 0.70, 4.86, 11.933, 0.014, C_DARK_DIVIDER)
    add_textbox(
        s1, col_x(0), 5.08, col_w(7), 1.80,
        [
            [("Nhóm thực hiện:", True, C_LIGHT_BLUE)],
            [("Quách Hải Thanh (25C11021)  ·  Nguyễn Thái Thông (25C11067)", False, C_WHITE)],
            [("Trần Duy Tân (25C11019)  ·  Trần Hạ Khánh Duy (25C11035)", False, C_WHITE)],
        ],
        size=14, space_after=6,
    )
    add_textbox(
        s1, col_x(7), 5.08, col_w(5), 1.80,
        [
            [("Giảng viên hướng dẫn:", True, C_LIGHT_BLUE)],
            [("PGS. TS. Đinh Điền", False, C_WHITE)],
            [("TS. Châu Thành Đức", False, C_WHITE)],
            [("TS. Đỗ Đức Hào", False, C_WHITE)],
        ],
        size=14, space_after=4, line_spacing=1.12,
    )

    # Agenda
    s2 = make_slide(prs, 5, "Nội dung trình bày")
    agenda = [
        ("01", [("Giới thiệu và", True, C_NAVY)], [("phát biểu bài toán", True, C_NAVY)]),
        ("02", [("Khảo sát 5 công trình", True, C_NAVY)], [("2024–2026", True, C_NAVY)]),
        ("03", [("Phân tích MMS-TTS", True, C_NAVY)], [("và OmniVoice", True, C_NAVY)]),
        ("04", [("Ứng dụng Vọng và demo", True, C_NAVY)], None),
        ("05", [("Thiết lập và kết quả thực nghiệm", True, C_NAVY)], None),
        ("06", [("Hạn chế và hướng phát triển", True, C_NAVY)], None),
    ]
    for idx, (num, line1, line2) in enumerate(agenda):
        r, c = divmod(idx, 2)
        x = col_x(0 if c == 0 else 6)
        w = col_w(6)
        y = 1.82 + r * 1.55
        add_textbox(s2, x, y, 0.9, 0.95, [[(num, True, C_BLUE)]], size=32, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
        lines = [line1] + ([line2] if line2 else [])
        add_textbox(s2, x + 1.04, y, w - 1.12, 0.95, lines, size=21, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
        if r < 2:
            add_rect(s2, x, y + 1.18, w - 0.14, 0.012, C_BORDER)

    # Section 01: Giới thiệu và phát biểu bài toán
    add_section_divider(prs, "01", "Giới thiệu và phát biểu bài toán")

    s_problem_vi = make_slide(prs, 4, "Thách thức của TTS tiếng Việt")
    add_textbox(s_problem_vi, 0.70, 1.56, 11.933, 0.36, [[("Nhóm tập trung vào các mô hình có thể triển khai cho tiếng Việt.", False, C_GRAY)]], size=16, italic=False, space_after=0)
    for col_idx, top_col, icon_k, heading, bullets in [
        (0, C_BLUE, "mic", "Thách thức tiếng Việt", [
            "Có 6 thanh điệu, ít dữ liệu mở chất lượng cao.",
            "Văn bản thực tế trộn số, ngày tháng, đơn vị và từ tiếng Anh.",
        ]),
        (6, C_AMBER, "alert", "Mục tiêu đồ án", [
            "Khảo sát các checkpoint chính thức và lựa chọn mô hình hỗ trợ tiếng Việt.",
            "Xây dựng Vọng để so sánh MMS-TTS và OmniVoice với cùng quy trình xử lý.",
        ]),
    ]:
        bx = col_x(col_idx)
        bw = col_w(6)
        add_card(s_problem_vi, bx, 2.08, bw, 3.95, fill=C_WHITE, border=C_BORDER, border_pt=1.0, radius=0.04)
        add_rect(s_problem_vi, bx + 0.32, 2.34, 0.65, 0.055, top_col)
        s_problem_vi.shapes.add_picture(str(icons[icon_k]), Inches(bx + 0.32), Inches(2.60), Inches(0.34), Inches(0.34))
        add_textbox(s_problem_vi, bx + 0.78, 2.58, bw - 1.10, 0.42, [[(heading, True, C_NAVY)]], size=22, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
        add_textbox(
            s_problem_vi, bx + 0.32, 3.24, bw - 0.64, 3.00,
            [[(b, False, C_NAVY)] for b in bullets],
            size=20, space_after=16, line_spacing=1.16,
        )

    s_formulation = make_slide(prs, 5, "Zero-shot TTS và TTS đa ngôn ngữ")
    add_textbox(
        s_formulation, 0.70, 1.56, 11.933, 0.36,
        [[("Mục tiêu: đọc đúng văn bản, tạo tiếng nói tự nhiên và giữ đặc trưng giọng mẫu (nếu có).", False, C_GRAY)]],
        size=16, italic=False, space_after=0,
    )
    steps3 = [
        ("1. Đầu vào", "Văn bản; giọng mẫu (nếu có)"),
        ("2. Chuẩn hoá", "Chuẩn hoá; G2P nếu cần"),
        ("3. Mô hình âm học", "Mel, latent hoặc audio token"),
        ("4. Giải mã", "Tạo sóng âm đầu ra"),
    ]
    chip_w = 2.68
    chip_gap = (CONTENT_W - 4 * chip_w) / 3.0
    for i, (head, sub) in enumerate(steps3):
        cx = MARGIN_X + i * (chip_w + chip_gap)
        is_end = (i in (0, 3))
        add_card(s_formulation, cx, 2.08, chip_w, 1.25, fill=C_WHITE, border=C_BLUE if is_end else C_BORDER, border_pt=1.25 if is_end else 1.0, radius=0.06)
        add_textbox(
            s_formulation, cx + 0.14, 2.18, chip_w - 0.28, 1.05,
            [[(head, True, C_BLUE if is_end else C_NAVY)], [(sub, False, C_GRAY)]],
            size=16, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=4,
        )
        if i < 3:
            add_connector(s_formulation, cx + chip_w + 0.06, 2.70, cx + chip_w + chip_gap - 0.06, 2.70, color=C_BLUE, width_pt=1.5)

    for col_idx, icon_k, heading, bullets in [
        (0, "mic", "Zero-shot TTS", [
            "Dùng một đoạn giọng mẫu ngắn, thường 3–10 giây.",
            "Đọc văn bản mới theo giọng mẫu mà không cần huấn luyện lại.",
        ]),
        (6, "globe", "TTS đa ngôn ngữ", [
            "Một mô hình hoặc quy trình chung cho nhiều ngôn ngữ.",
            "Khó khăn: thiếu dữ liệu, khác biệt chữ viết và hệ âm vị.",
        ]),
    ]:
        bx = col_x(col_idx)
        bw = col_w(6)
        add_card(s_formulation, bx, 3.76, bw, 2.80, fill=C_WHITE, border=C_BORDER, border_pt=1.0, radius=0.04)
        add_rect(s_formulation, bx + 0.28, 3.94, 0.60, 0.055, C_BLUE)
        s_formulation.shapes.add_picture(str(icons[icon_k]), Inches(bx + 0.28), Inches(4.16), Inches(0.32), Inches(0.32))
        add_textbox(s_formulation, bx + 0.72, 4.14, bw - 1.00, 0.38, [[(heading, True, C_NAVY)]], size=20, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
        add_textbox(
            s_formulation, bx + 0.28, 4.70, bw - 0.56, 1.72,
            [[(b, False, C_NAVY)] for b in bullets],
            size=19, space_after=12, line_spacing=1.20,
        )

    # Section 02: Khảo sát các nghiên cứu liên quan
    add_section_divider(prs, "02", "Khảo sát các nghiên cứu liên quan")

    s_survey = make_slide(prs, 5, "Các hướng tiếp cận trong TTS hiện đại")
    add_textbox(s_survey, 0.70, 1.58, 11.933, 0.34, [[("Ba hướng zero-shot TTS và một hướng mở rộng đa ngôn ngữ:", False, C_GRAY)]], size=16, italic=False, space_after=0)

    arch = [
        ("AR trên audio token", "VoiceCraft [1]"),
        ("NAR liên tục", "F5-TTS [4]"),
        ("NAR trên audio token", "MaskGCT [3], OmniVoice [5]"),
        ("TTS đa ngôn ngữ", "MMS / VITS [2]"),
    ]
    aw = (CONTENT_W - 3 * 0.16) / 4
    for i, (h_txt, s_txt) in enumerate(arch):
        cur_x = MARGIN_X + i * (aw + 0.16)
        add_card(s_survey, cur_x, 2.00, aw, 0.86, fill=C_WHITE, border=C_BORDER, radius=0.04)
        add_textbox(s_survey, cur_x + 0.08, 2.06, aw - 0.16, 0.74,
                    [[(h_txt, True, C_NAVY)], [(s_txt, False, C_GRAY)]],
                    size=13.5, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=2)

    t_survey_data = [
        ["Bài báo", "Nơi công bố", "Phương pháp chính", "Đóng góp nổi bật"],
        ["VoiceCraft [1]", "ACL 2024", "Mô hình AR trên audio token", "Speech editing và zero-shot TTS"],
        ["MMS [2]", "JMLR 2024", "wav2vec 2.0 tự giám sát và VITS", "Mở rộng dữ liệu và mô hình lên 1.107 ngôn ngữ"],
        ["MaskGCT [3]", "ICLR 2025", "Masked generation, 2 giai đoạn", "Không cần căn chỉnh âm vị khi sinh"],
        ["F5-TTS [4]", "ACL 2025", "Flow matching trên mel spectrogram", "Sway Sampling; RTF 0,15"],
        ["OmniVoice [5]", "Interspeech 2026", "Diffusion language model, 1 giai đoạn", "Khởi tạo từ Qwen3-0.6B cho 646 ngôn ngữ"],
    ]
    add_styled_table(
        s_survey, 0.70, 3.04, CONTENT_W, 3.34,
        [2.05, 2.05, 3.85, 3.983], t_survey_data, font_size=13.8,
        cell_fills={(2, 3): C_AMBER_TINT, (5, 3): C_AMBER_TINT},
        bold_cells={(2, 0), (5, 0)},
    )
    add_textbox(
        s_survey, 0.70, 6.50, CONTENT_W, 0.30,
        [[("AR: tự hồi quy · NAR: không tự hồi quy · G2P: chữ sang âm vị · RTF: hệ số thời gian thực.", False, C_GRAY)]],
        size=12, space_after=0,
    )

    s_vi_support = make_slide(prs, 3, "Lựa chọn mô hình cho tiếng Việt")
    t_vi_data = [
        ["Mô hình", "Nhân bản giọng", "Số ngôn ngữ", "Thiết bị¹", "Checkpoint tiếng Việt"],
        ["VoiceCraft [1]", "Có", "1 (Anh)", "GPU", "Chưa có bản chính thức"],
        ["F5-TTS [4]", "Có", "2 (Anh, Trung)", "GPU", "Chưa có bản chính thức"],
        ["MaskGCT [3]", "Có", "2 (Anh, Trung)", "GPU", "Chưa có bản chính thức"],
        ["OmniVoice [5]", "Có (3–10 giây)", "646 ngôn ngữ", "GPU", "Có (~8.482 giờ huấn luyện)"],
        ["MMS [2]", "Không (1 giọng)", "1.107 ngôn ngữ", "CPU", "Có (checkpoint vie)"],
    ]
    add_styled_table(
        s_vi_support, 0.70, 1.56, CONTENT_W, 4.10,
        [2.20, 2.15, 2.20, 1.45, 3.933], t_vi_data, font_size=15,
        bold_rows={4, 5},
        cell_fills={(4, 4): C_BLUE_TINT, (5, 4): C_BLUE_TINT},
        center_cols={3},
    )
    add_card(s_vi_support, 0.70, 5.90, CONTENT_W, 0.80, fill=C_NAVY, border=None, radius=0.06)
    add_textbox(
        s_vi_support, 0.98, 5.94, CONTENT_W - 0.56, 0.72,
        [[
            ("Hai mô hình được chọn: ", True, C_GOLD),
            ("MMS-TTS có checkpoint vie; OmniVoice hỗ trợ voice cloning tiếng Việt. ¹Thiết bị dự kiến, không phải yêu cầu bắt buộc.", False, C_WHITE),
        ]],
        size=17, anchor=MSO_ANCHOR.MIDDLE, space_after=0,
    )

    s_en_bench = make_slide(prs, 3, "Kết quả trên các bộ dữ liệu chuẩn")
    add_textbox(s_en_bench, col_x(0), 1.68, col_w(5), 1.25, [[("1,30%", True, C_BLUE)]], size=74, space_after=0, line_spacing=1.0)
    add_textbox(s_en_bench, col_x(0), 3.00, col_w(5), 0.42, [[("WER", True, C_NAVY)]], size=26, space_after=0)
    add_textbox(s_en_bench, col_x(0), 3.44, col_w(5), 0.46, [[("WER của OmniVoice trên LibriSpeech-PC [5].", False, C_GRAY)]], size=16, space_after=0)
    add_rect(s_en_bench, col_x(0), 4.06, col_w(5), 0.015, C_BORDER)
    add_textbox(
        s_en_bench, col_x(0), 4.24, col_w(5), 2.25,
        [
            [("MaskGCT có SIM-o cao hơn F5-TTS, nhưng WER cũng cao hơn trong phép so sánh này.", False, C_NAVY)],
            [("OmniVoice đạt WER thấp nhất trong ba mô hình trên cả ba bộ thử.", False, C_NAVY)],
        ],
        size=20, space_after=14, line_spacing=1.22,
    )

    ch_en_data = CategoryChartData()
    ch_en_data.categories = ["LibriSpeech-PC", "Seed-TTS (Anh)", "Seed-TTS (Trung)"]
    ch_en_data.add_series("F5-TTS", (1.89, 1.85, 1.53))
    ch_en_data.add_series("MaskGCT", (2.26, 2.88, 2.40))
    ch_en_data.add_series("OmniVoice", (1.30, 1.60, 0.84))
    ch_en_frame = s_en_bench.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(col_x(5)), Inches(1.62), Inches(col_w(7)), Inches(4.75), ch_en_data)
    style_column_chart(ch_en_frame.chart, "Tỉ lệ lỗi từ (WER, %) ↓", [C_BAR_GRAY1, C_BAR_GRAY2, C_BLUE], max_scale=3.45, num_fmt='0.00"%"')
    add_textbox(s_en_bench, col_x(5), 6.48, col_w(7), 0.30, [[("Nguồn: Đánh giá trên cùng giao thức trong Zhu et al., 2026 [5].", False, C_GRAY)]], size=12, space_after=0)

    # Section 03: Phân tích MMS-TTS và OmniVoice
    add_section_divider(prs, "03", "Phân tích MMS-TTS và OmniVoice")

    s_arch = make_slide(prs, 5, "Kiến trúc suy luận của MMS-TTS và OmniVoice")

    add_card(s_arch, 0.70, 1.62, CONTENT_W, 2.42, fill=C_WHITE, border=C_BORDER, border_pt=1.0, radius=0.04)
    add_textbox(
        s_arch, 0.95, 1.74, 11.40, 0.42,
        [[
            ("MMS-TTS [2] — VITS [6]: ", True, C_NAVY),
            ("một mô hình VITS cho mỗi ngôn ngữ, không cần giọng mẫu.", False, C_GRAY),
        ]],
        size=15, space_after=0,
    )
    mms_blocks = [
        ("1. Ký tự / uroman", "Văn bản đầu vào"),
        ("2. Mã hoá văn bản", "Không cần G2P"),
        ("3. Dự đoán độ dài", "Stochastic duration"),
        ("4. Reverse flow", "Biểu diễn latent"),
        ("5. Giải mã HiFi-GAN", "Sóng âm 16 kHz"),
    ]
    bw = 2.08
    bgap = (11.43 - 5 * bw) / 4.0
    for i, (h_t, s_t) in enumerate(mms_blocks):
        bx = 0.95 + i * (bw + bgap)
        is_end = (i == 4)
        add_card(s_arch, bx, 2.34, bw, 1.15, fill=C_NAVY if is_end else C_BG_LIGHT, border=None if is_end else C_BORDER, border_pt=1.0, radius=0.06)
        add_textbox(
            s_arch, bx + 0.08, 2.42, bw - 0.16, 0.98,
            [[(h_t, True, C_WHITE if is_end else C_NAVY)], [(s_t, False, C_LIGHT_BLUE if is_end else C_GRAY)]],
            size=14, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=3,
        )
        if i < 4:
            add_connector(s_arch, bx + bw + 0.03, 2.91, bx + bw + bgap - 0.03, 2.91, color=C_GRAY, width_pt=1.5)
    add_textbox(s_arch, 0.95, 3.60, 11.40, 0.34, [[("Checkpoint vie: một giọng nam cố định; bảng ký tự thiếu f, j, w, z.", False, C_GRAY)]], size=13, space_after=0)

    add_card(s_arch, 0.70, 4.24, CONTENT_W, 2.52, fill=C_WHITE, border=C_BLUE, border_pt=1.25, radius=0.04)
    add_textbox(
        s_arch, 0.95, 4.36, 11.40, 0.42,
        [[
            ("OmniVoice [5] — Diffusion language model: ", True, C_BLUE),
            ("sinh audio token trực tiếp, không cần tầng semantic token trung gian.", False, C_GRAY),
        ]],
        size=15, space_after=0,
    )
    omni_blocks = [
        ("1. Text + giọng mẫu", "Subword + Higgs Audio"),
        ("2. Token đích", "Khởi tạo toàn mask"),
        ("3. Transformer", "Khởi tạo từ Qwen3"),
        ("4. 8 prediction heads", "Unmask qua 8–32 bước"),
        ("5. Codec decoder", "Waveform 24 kHz"),
    ]
    for i, (h_t, s_t) in enumerate(omni_blocks):
        bx = 0.95 + i * (bw + bgap)
        is_key = (i == 2)
        is_out = (i == 4)
        fill_c = C_NAVY if is_key else (C_BLUE if is_out else C_BLUE_TINT)
        txt_h = C_WHITE if (is_key or is_out) else C_NAVY
        txt_s = C_LIGHT_BLUE if is_key else (C_WHITE if is_out else C_GRAY)
        add_card(s_arch, bx, 4.96, bw, 1.15, fill=fill_c, border=None if (is_key or is_out) else C_BORDER, border_pt=1.0, radius=0.06)
        add_textbox(
            s_arch, bx + 0.08, 5.04, bw - 0.16, 0.98,
            [[(h_t, True, txt_h)], [(s_t, False, txt_s)]],
            size=14, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=3,
        )
        if i < 4:
            add_connector(s_arch, bx + bw + 0.03, 5.53, bx + bw + bgap - 0.03, 5.53, color=C_BLUE, width_pt=1.5)
    add_textbox(s_arch, 0.95, 6.22, 11.40, 0.38, [[("Huấn luyện: masking trên toàn bộ codebook; loss tính trên các token bị che. [5]", False, C_NAVY)]], size=13, space_after=0)

    s_cmp = make_slide(prs, 4, "Đặc điểm của hai mô hình")
    t_cmp_data = [
        ["Khía cạnh so sánh", "MMS-TTS [2]", "OmniVoice [5]"],
        ["Kiến trúc", "VITS, sinh một lượt", "Diffusion LM, lặp 8–32 bước trong Vọng"],
        ["Phần cứng", "CPU trong Vọng", "GPU (MPS hoặc CUDA) trong Vọng"],
        ["Giọng nói", "Một giọng nam cố định (16 kHz)", "Nhân bản giọng 3–10 giây, thiết kế giọng (24 kHz)"],
        ["Dữ liệu tiếng Việt", "Một bản ghi Tân Ước", "Khoảng 8.482 giờ đa nguồn"],
        ["Điểm yếu thực tế", "Đọc sai từ tiếng Anh và chữ số", "Có thể đọc sai số hoặc tạo khoảng lặng dài"],
    ]
    add_styled_table(
        s_cmp, 0.70, 1.56, CONTENT_W, 4.10,
        [2.45, 4.45, 5.033], t_cmp_data, font_size=15,
        col0_fill=C_ZEBRA,
        cell_fills={(2, 1): C_BLUE_TINT, (3, 2): C_BLUE_TINT, (4, 2): C_BLUE_TINT, (5, 1): C_AMBER_TINT, (5, 2): C_AMBER_TINT},
    )
    add_card(s_cmp, 0.70, 5.90, CONTENT_W, 0.80, fill=C_NAVY, border=None, radius=0.06)
    add_textbox(
        s_cmp, 0.98, 5.94, CONTENT_W - 0.56, 0.72,
        [[("Vấn đề khi triển khai: ", True, C_GOLD), ("Cần chuẩn hoá số cho cả hai mô hình; xử lý thêm khoảng lặng, nhất là với OmniVoice.", False, C_WHITE)]],
        size=18, anchor=MSO_ANCHOR.MIDDLE, space_after=0,
    )

    s_omni_win = make_slide(prs, 3, "OmniVoice trên FLEURS tiếng Việt")
    add_textbox(s_omni_win, col_x(0), 1.56, col_w(5), 1.05, [[("2,63%", True, C_BLUE)]], size=70, space_after=0, line_spacing=1.0)
    add_textbox(s_omni_win, col_x(0), 2.74, col_w(5), 0.38, [[("CER trên FLEURS tiếng Việt", True, C_NAVY)]], size=20, space_after=0)
    add_textbox(s_omni_win, col_x(0), 3.14, col_w(5), 0.44, [[("646 ngôn ngữ · 581 nghìn giờ mở [5].", False, C_GRAY)]], size=15, space_after=0)
    add_rect(s_omni_win, col_x(0), 3.66, col_w(5), 0.015, C_BORDER)
    add_textbox(
        s_omni_win, col_x(0), 3.78, col_w(5), 1.88,
        [
            [("MiniMax-Multilingual-24 (tiếng Việt): WER 1,37%, SIM-o 0,804 [5].", False, C_NAVY)],
            [("CER đo qua ASR; thấp hơn bản ghi thật không đồng nghĩa với giọng tự nhiên hơn.", False, C_GRAY)],
        ],
        size=17, space_after=10, line_spacing=1.18,
    )
    add_card(s_omni_win, col_x(0), 5.76, col_w(5), 0.88, fill=C_AMBER_TINT, border=C_AMBER, border_pt=1.0, radius=0.05)
    s_omni_win.shapes.add_picture(str(icons["alert"]), Inches(col_x(0) + 0.18), Inches(6.05), Inches(0.30), Inches(0.30))
    add_textbox(s_omni_win, col_x(0) + 0.60, 5.83, col_w(5) - 0.75, 0.74, [[("Bài báo ghi nhận hạn chế khi đọc số và biểu thức toán.", True, C_NAVY)]], size=18, anchor=MSO_ANCHOR.MIDDLE, space_after=0)

    ch_fl_data = CategoryChartData()
    ch_fl_data.categories = ["Trung bình 102 ngôn ngữ", "Tiếng Việt (FLEURS)"]
    ch_fl_data.add_series("Giọng thật (Ground-truth)", (5.11, 3.49))
    ch_fl_data.add_series("OmniVoice", (4.00, 2.63))
    ch_fl_frame = s_omni_win.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(col_x(5)), Inches(1.62), Inches(col_w(7)), Inches(4.70), ch_fl_data)
    style_column_chart(ch_fl_frame.chart, "Tỉ lệ lỗi ký tự CER (%) ↓ trên FLEURS-102", [C_BAR_GRAY1, C_BLUE], max_scale=6.2, num_fmt='0.00"%"', label_size=13)
    add_textbox(s_omni_win, col_x(5), 6.45, col_w(7), 0.35, [[("Nguồn: Bảng 4 & Bảng 10 trong Zhu et al., 2026 [5] (giọng thật có tạp âm thực tế).", False, C_GRAY)]], size=12, space_after=0)

    # Section 04: Ứng dụng Vọng và demo
    add_section_divider(prs, "04", "Ứng dụng Vọng và demo")

    s_vong = make_slide(prs, 5, "Kiến trúc và quy trình xử lý của Vọng")
    add_textbox(s_vong, 0.70, 1.40, CONTENT_W, 0.42,
                [[("Cùng một quy trình tiền xử lý, hai engine tổng hợp tiếng nói.", False, C_GRAY)]], size=16, space_after=0)

    def flow_box(slide, x, y, w, h, heading, detail, accent=False):
        add_card(slide, x, y, w, h, fill=C_NAVY if accent else C_WHITE,
                 border=None if accent else C_BORDER, radius=0.04)
        add_textbox(slide, x + 0.12, y + 0.08, w - 0.24, h - 0.16,
                    [[(heading, True, C_WHITE if accent else C_NAVY)],
                     [(detail, False, C_LIGHT_BLUE if accent else C_GRAY)]],
                    size=15, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=4)

    flow_box(s_vong, 0.70, 2.48, 2.00, 1.10, "Trình duyệt", "Văn bản / giọng mẫu")
    flow_box(s_vong, 3.02, 2.48, 2.00, 1.10, "FastAPI + SSE", "Hàng đợi job")
    flow_box(s_vong, 5.34, 2.48, 2.20, 1.10, "Tiền xử lý", "Chuẩn hoá, tách câu")
    flow_box(s_vong, 8.02, 1.94, 2.00, 0.98, "MMS-TTS", "CPU / giọng cố định")
    flow_box(s_vong, 8.02, 3.14, 2.00, 0.98, "OmniVoice", "GPU / voice cloning", True)
    flow_box(s_vong, 10.46, 2.48, 2.17, 1.10, "Hậu xử lý", "Ghép câu, nghỉ, WAV")
    for x1, x2 in [(2.70, 3.02), (5.02, 5.34)]:
        add_connector(s_vong, x1+0.03, 3.03, x2-0.03, 3.03)
    for yy in (2.43, 3.63):
        add_connector(s_vong, 7.56, 3.03, 7.78, 3.03, arrow=False)
        add_connector(s_vong, 7.78, 3.03, 7.78, yy, arrow=False)
        add_connector(s_vong, 7.78, yy, 7.99, yy)
        add_connector(s_vong, 10.05, yy, 10.23, yy, arrow=False)
        add_connector(s_vong, 10.23, yy, 10.23, 3.03, arrow=False)
    add_connector(s_vong, 10.23, 3.03, 10.43, 3.03)
    add_rect(s_vong, 0.70, 4.42, CONTENT_W, 0.015, C_BORDER)
    items = [
        ("Chuẩn hoá tiếng Việt", "Số, ngày giờ, đơn vị, viết tắt."),
        ("Xử lý khoảng lặng", "Mẫu OmniVoice: rút ngắn khoảng lặng xuống ≤ 400 ms; ngưỡng thích ứng theo câu."),
        ("Khoảng nghỉ và cache", "Chèn đúng thời lượng [nghỉ]; lưu giọng, prompt, câu và kết quả."),
    ]
    for i, (h, d) in enumerate(items):
        x, w = col_x(i*4), col_w(4)
        add_textbox(s_vong, x, 4.65, w, 0.48, [[(h, True, C_BLUE)]], size=20, space_after=0)
        add_textbox(s_vong, x, 5.23, w, 1.45, [[(d, False, C_NAVY)]], size=18, space_after=0, line_spacing=1.17)

    s_ui = make_slide(prs, 2, "Giao diện và chức năng chính")
    add_card(s_ui, 0.70, 1.64, 6.85, 5.10, fill=C_NAVY, border=C_BORDER, border_pt=1.0, radius=0.04, shadow=True)
    s_ui.shapes.add_picture(str(icons["studio_clean"]), Inches(0.86), Inches(1.73), Inches(5.10), Inches(4.92))

    callout_specs = [
        (6.83, 2.22, "1", 3.30, 2.22),
        (6.83, 3.38, "3", 5.56, 3.38),
        (6.83, 5.42, "2", 5.64, 5.42),
    ]
    for bx, by, num, tx, ty in callout_specs:
        add_connector(s_ui, bx, by + 0.19, tx, ty + 0.19, color=C_GOLD if num == "3" else C_LIGHT_BLUE, width_pt=1.5, arrow=True)
        badge = s_ui.shapes.add_shape(MSO_SHAPE.OVAL, Inches(bx), Inches(by), Inches(0.38), Inches(0.38))
        badge.fill.solid()
        badge.fill.fore_color.rgb = C_GOLD if num == "3" else C_BLUE
        badge.line.color.rgb = C_WHITE
        badge.line.width = Pt(1.25)
        disable_shadow(badge)
        tfb = badge.text_frame
        tfb.margin_left = tfb.margin_right = tfb.margin_top = tfb.margin_bottom = Inches(0)
        tfb.vertical_anchor = MSO_ANCHOR.MIDDLE
        pb = tfb.paragraphs[0]
        pb.alignment = PP_ALIGN.CENTER
        set_bu_none(pb)
        add_run(pb, num, size=14, bold=True, color=C_NAVY if num == "3" else C_WHITE)

    right_steps = [
        ("1 · Đầu vào", "8 giọng FLEURS [9], tải file hoặc thu tối đa 30 giây."),
        ("2 · Xử lý", "Chọn mô hình, điều chỉnh tham số và theo dõi tiến độ."),
        ("3 · Kết quả", "Nghe kết quả, tải WAV và xem RTF."),
    ]
    for idx, (head, desc) in enumerate(right_steps):
        ry = 1.90 + idx * 1.62
        num_str, name_str = head.split(" · ")
        add_textbox(s_ui, 8.48, ry, 0.58, 0.65, [[(num_str, True, C_BLUE)]], size=38, space_after=0, line_spacing=0.95)
        add_textbox(s_ui, 9.10, ry + 0.08, 3.53, 0.44, [[(f"· {name_str}", True, C_NAVY)]], size=22, space_after=0)
        add_textbox(s_ui, 8.48, ry + 0.66, 4.15, 0.78, [[(desc, False, C_GRAY)]], size=19, space_after=0, line_spacing=1.20)

    s_audio = make_slide(prs, 4, "Demo: So sánh tiếng nói tổng hợp")
    add_textbox(s_audio, 0.70, 1.58, 11.933, 0.34, [[("Nhập cùng văn bản vào hai mô hình và nghe kết quả trên Vọng.", False, C_GRAY)]], size=16, italic=False, space_after=0)

    scenarios = [
        ["Tình huống", "Văn bản đầu vào", "Điểm cần nghe"],
        ["Số và đơn vị", "Nhiệt độ 30°C, độ ẩm 80%.", "Đọc đủ số và đơn vị"],
        ["Xen tiếng Anh", "Chiều nay team có meeting.", "Phát âm từ tiếng Anh"],
        ["Khoảng nghỉ", "Xin chào. [nghỉ 1.5s] Tiếp theo.", "Dừng đúng thời lượng"],
    ]
    add_styled_table(s_audio, 0.70, 2.05, CONTENT_W, 3.75, [2.55, 5.35, 4.033],
                     scenarios, font_size=19, col0_fill=C_BLUE_TINT)
    add_textbox(s_audio, 0.70, 6.00, CONTENT_W, 0.65,
                [[("Thực hiện demo trực tiếp trên Vọng hoặc phát WAV đã chuẩn bị. Không dùng kết quả cache khi đo RTF.", False, C_GRAY)]],
                size=16, space_after=0)

    # Section 05: Experimental evidence (all numbers from the group's report).
    add_section_divider(prs, "05", "Thiết lập và kết quả thực nghiệm")
    s_setup = make_slide(prs, 4, "Thiết lập thực nghiệm")
    add_textbox(s_setup, 0.70, 1.42, 5.65, 0.90, [[("10 câu · 680 ký tự", True, C_BLUE)]], size=40, space_after=0)
    add_textbox(s_setup, 0.70, 2.38, 5.65, 0.42, [[("5 nhóm, mỗi nhóm 2 câu", True, C_NAVY)]], size=22, space_after=0)
    groups = ["Câu thông thường", "Số và ngày giờ", "Xen tiếng Anh", "Câu dài", "Thanh điệu"]
    for i, g in enumerate(groups):
        add_textbox(s_setup, 0.82, 3.02 + i*0.57, 5.30, 0.48, [[(f"{i+1:02d}   {g}", False, C_NAVY)]], size=19, space_after=0)
    setup = [
        ["Điều kiện", "Cấu hình"],
        ["Thiết bị", "Mac M3 Pro: CPU / MPS float32"],
        ["MMS-TTS", "Tham số mặc định"],
        ["OmniVoice", "8, 16, 32 bước; τ = 0,1; CFG = 2"],
        ["Giọng mẫu", "Nữ, FLEURS, 7,4 giây (OmniVoice)"],
        ["Kiểm soát", "Seed 42; không lấy kết quả từ cache"],
        ["Phạm vi đo", "API Vọng, gồm tiền và hậu xử lý"],
    ]
    add_styled_table(s_setup, col_x(6), 1.48, col_w(6), 4.78,
                     [1.62, col_w(6)-1.62], setup, font_size=15)
    add_textbox(s_setup, 0.70, 6.42, CONTENT_W, 0.42,
                [[("CER/WER: Whisper · SIM: ECAPA-TDNN · MOS dự đoán: SQUIM · RTF: thời gian sinh / độ dài âm thanh.", False, C_GRAY)]],
                size=13, space_after=0)

    s_norm = make_slide(prs, 3, "Ảnh hưởng của chuẩn hoá văn bản tiếng Việt")
    add_textbox(s_norm, 0.70, 1.43, col_w(5), 0.45, [[("MMS-TTS · CER nhóm số", True, C_NAVY)]], size=20, space_after=0)
    add_textbox(s_norm, 0.70, 1.93, col_w(5), 0.86, [[("74,8% → 7,4%", True, C_AMBER)]], size=44, space_after=0)
    add_textbox(s_norm, 0.70, 2.94, col_w(5), 0.48, [[("OmniVoice · 16 bước", True, C_NAVY)]], size=20, space_after=0)
    add_textbox(s_norm, 0.70, 3.45, col_w(5), 0.72, [[("21,5% → 4,9%", True, C_BLUE)]], size=39, space_after=0)
    add_rect(s_norm, 0.70, 4.35, col_w(5), 0.015, C_BORDER)
    add_textbox(s_norm, 0.70, 4.57, col_w(5), 0.35, [[("Ví dụ chuẩn hoá", True, C_NAVY)]], size=18, space_after=0)
    add_textbox(s_norm, 0.70, 5.05, col_w(5), 1.45,
                [[("Nhiệt độ 30°C, độ ẩm 80%.", False, C_GRAY)],
                 [("→ Nhiệt độ ba mươi độ xê, độ ẩm tám mươi phần trăm.", False, C_NAVY)]],
                size=18, space_after=8, line_spacing=1.13)
    norm_data = CategoryChartData()
    norm_data.categories = ["MMS-TTS", "OmniVoice 16 bước"]
    norm_data.add_series("Không chuẩn hoá", (74.8, 21.5))
    norm_data.add_series("Có chuẩn hoá", (7.4, 4.9))
    norm_chart = s_norm.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(col_x(5)), Inches(1.50), Inches(col_w(7)), Inches(4.80), norm_data)
    style_column_chart(norm_chart.chart, "CER (%) ↓ — Nhóm số, ngày giờ", [C_BAR_GRAY2, C_BLUE], max_scale=88, num_fmt='0.0"%"', label_size=14)
    add_textbox(s_norm, col_x(5), 6.42, col_w(7), 0.35, [[("Nguồn: Thực nghiệm của nhóm, 2 câu thuộc nhóm số và ngày giờ.", False, C_GRAY)]], size=12, space_after=0)

    s_res = make_slide(prs, 3, "Đánh đổi giữa chất lượng và tốc độ")
    t_res_data = [
        ["Chỉ số", "MMS-TTS", "Omni 8", "Omni 16", "Omni 32"],
        ["CER (%) ↓", "10,0", "4,3", "6,3", "2,9"],
        ["WER (%) ↓", "16,7", "6,4", "8,8", "5,4"],
        ["RTF ↓", "0,10", "0,50", "0,95", "1,84"],
        ["SIM ↑", "0,19", "0,71", "0,73", "0,72"],
        ["MOS dự đoán ↑", "2,27", "2,57", "2,83", "2,40"],
    ]
    best = {(1,4), (2,4), (3,1), (4,3), (5,3)}
    left_w = col_w(7)
    add_styled_table(s_res, 0.70, 1.50, left_w, 3.73,
                     [1.80] + [(left_w-1.80)/4]*4, t_res_data, font_size=15,
                     bold_cells=best, cell_fills={k:C_BLUE_TINT for k in best}, right_cols={1,2,3,4})
    add_textbox(s_res, 0.70, 5.48, left_w, 1.03,
                [[("8 bước cho RTF 0,50 và CER 4,3%; 32 bước cho CER thấp nhất nhưng chậm hơn thời gian thực.", False, C_NAVY)]],
                size=19, space_after=0, line_spacing=1.13)
    rtf_data = CategoryChartData()
    rtf_data.categories = ["8 bước", "16 bước", "32 bước"]
    rtf_data.add_series("RTF", (0.50, 0.95, 1.84))
    rtf_chart = s_res.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(col_x(7)), Inches(1.50), Inches(col_w(5)), Inches(4.20), rtf_data)
    style_column_chart(rtf_chart.chart, "RTF của OmniVoice ↓", [C_BLUE], max_scale=2.2, num_fmt="0.00", label_size=14)
    rtf_chart.chart.has_legend = False
    add_textbox(s_res, col_x(7), 5.87, col_w(5), 0.65, [[("Tăng số bước không bảo đảm mọi chỉ số chất lượng đều tăng.", False, C_GRAY)]], size=16, space_after=0)
    add_textbox(s_res, 0.70, 6.65, CONTENT_W, 0.23, [[("Nguồn: Thực nghiệm của nhóm trên 10 câu; mỗi cấu hình chạy một lần.", False, C_GRAY)]], size=12, space_after=0)

    # Qualitative evidence: preserve the original per-group comparison and add actual observed errors.
    s_err = make_slide(prs, 3, "Phân tích lỗi theo nhóm câu")
    ch_err_data = CategoryChartData()
    ch_err_data.categories = ["Thường", "Số, ngày giờ", "Xen tiếng Anh", "Câu dài", "Thanh điệu"]
    ch_err_data.add_series("MMS-TTS", (0.0, 7.4, 28.4, 6.4, 16.3))
    ch_err_data.add_series("OmniVoice 32 bước", (6.0, 1.2, 0.0, 0.9, 11.6))
    err_chart = s_err.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.70), Inches(1.50), Inches(col_w(7)), Inches(4.90), ch_err_data)
    style_column_chart(err_chart.chart, "CER (%) ↓ sau chuẩn hoá", [C_BAR_GRAY2, C_BLUE], max_scale=34, num_fmt='0.0"%"', label_size=12)
    x = col_x(7); w = col_w(5)
    for i, (head, detail) in enumerate([
        ("MMS-TTS", "CER 28,4% ở nhóm xen tiếng Anh; bảng ký tự thiếu f, j, w, z."),
        ("OmniVoice", "Có trường hợp mất chữ cuối: “80%” thiếu “phần trăm” ở 8 và 16 bước."),
        ("Thanh điệu", "Cả hai còn lỗi; một phần sai khác có thể đến từ Whisper."),
    ]):
        y=1.58+i*1.57
        add_textbox(s_err, x, y, w, 0.40, [[(head, True, C_BLUE)]], size=19, space_after=0)
        add_textbox(s_err, x, y+0.48, w, 0.99, [[(detail, False, C_NAVY)]], size=17, space_after=0, line_spacing=1.13)
    add_textbox(s_err, 0.70, 6.58, CONTENT_W, 0.28, [[("Nguồn: Bộ thử của nhóm; các lỗi được quan sát qua âm thanh và kết quả nhận dạng.", False, C_GRAY)]], size=12, space_after=0)

    add_section_divider(prs, "06", "Hạn chế và hướng phát triển")
    s_lim = make_slide(prs, 4, "Hạn chế và hướng phát triển")
    cols_lim = [
        (0, C_AMBER, "alert", "Hạn chế", [
            "Chỉ 10 câu, một giọng mẫu và một lần chạy mỗi cấu hình.",
            "CER/WER phụ thuộc ASR; MOS mới là điểm dự đoán.",
            "Vẫn có lỗi mất chữ cuối; RTF phụ thuộc thiết bị.",
        ]),
        (6, C_BLUE, "arrow_up", "Hướng phát triển", [
            "Mở rộng bộ thử, giọng mẫu và số lần chạy.",
            "Tổ chức đánh giá MOS với người nghe tiếng Việt.",
            "Khảo sát tham số, văn bản dài và khả năng fine-tuning.",
        ]),
    ]
    for col_i, bar_col, ik, head, items in cols_lim:
        bx = col_x(col_i)
        bw = col_w(6)
        add_card(s_lim, bx, 1.80, bw, 4.60, fill=C_WHITE, border=C_BORDER, border_pt=1.0, radius=0.05)
        add_rect(s_lim, bx + 0.34, 2.08, 0.65, 0.06, bar_col)
        add_textbox(s_lim, bx + 0.34, 2.30, bw - 0.68, 0.48, [[(head, True, C_NAVY)]], size=24, space_after=0)
        for j, txt in enumerate(items):
            iy = 3.06 + j * 1.05
            s_lim.shapes.add_picture(str(icons[ik]), Inches(bx + 0.34), Inches(iy + 0.06), Inches(0.32), Inches(0.32))
            add_textbox(s_lim, bx + 0.80, iy, bw - 1.14, 0.88, [[(txt, False, C_NAVY)]], size=20, space_after=0, line_spacing=1.20)

    # Takeaways
    s_key = make_slide(prs, 1, "Kết luận", title_size=32, dark=True)
    s_key.shapes.title.left, s_key.shapes.title.top, s_key.shapes.title.width, s_key.shapes.title.height = Inches(0.70), Inches(0.42), Inches(11.933), Inches(0.95)
    takeaways = [
        ("01", "Khảo sát 5 công trình và lựa chọn MMS-TTS, OmniVoice để thử nghiệm tiếng Việt."),
        ("02", "Vọng tích hợp hai mô hình, chuẩn hoá văn bản và kiểm soát khoảng nghỉ."),
        ("03", "Trong bộ thử 10 câu, chuẩn hoá giảm rõ CER nhóm số; OmniVoice có SIM cao hơn với giọng mẫu."),
    ]
    for idx, (num, txt) in enumerate(takeaways):
        ty = 1.85 + idx * 1.65
        add_textbox(s_key, col_x(0), ty, col_w(2) - 0.20, 1.15, [[(num, True, C_LIGHT_BLUE)]], size=60, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
        add_textbox(s_key, col_x(2) - 0.25, ty, col_w(10) + 0.25, 1.15, [[(txt, False, C_WHITE)]], size=24, anchor=MSO_ANCHOR.MIDDLE, space_after=0, line_spacing=1.22)
        if idx < 2:
            add_rect(s_key, 0.70, ty + 1.38, CONTENT_W, 0.014, C_DARK_DIVIDER)
    add_textbox(s_key, 0.70, 7.02, 9.50, 0.28, [[("Vọng  /  Đồ án Xử lý tiếng nói", False, C_LIGHT_TEXT)]], size=11, space_after=0)

    # Closing
    s_end = make_slide(prs, 0, "Cảm ơn quý thầy cô đã lắng nghe", title_size=44, dark=True)
    t_end = s_end.shapes.title
    t_end.left, t_end.top, t_end.width, t_end.height = Inches(0.70), Inches(3.05), Inches(11.933), Inches(1.30)
    t_end.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    t_end.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    # References
    s_ref = make_slide(prs, 4, "Tài liệu tham khảo")
    refs = [
        ("[1]", " P. Peng, P.-Y. Huang, S.-W. Li, A. Mohamed, and D. Harwath, ", '"VoiceCraft: Zero-Shot Speech Editing and Text-to-Speech in the Wild,"', " in Proc. ACL (Long Papers), pp. 12442–12462, 2024."),
        ("[2]", " V. Pratap, A. Tjandra, B. Shi, P. Tomasello, A. Babu, S. Kundu, et al., ", '"Scaling Speech Technology to 1,000+ Languages,"', " Journal of Machine Learning Research (JMLR), vol. 25, no. 97, pp. 1–52, 2024."),
        ("[3]", " Y. Wang, H. Zhan, L. Liu, R. Zeng, H. Guo, J. Zheng, Q. Zhang, X. Zhang, S. Zhang, and Z. Wu, ", '"MaskGCT: Zero-Shot Text-to-Speech with Masked Generative Codec Transformer,"', " in Proc. ICLR, 2025."),
        ("[4]", " Y. Chen, Z. Niu, Z. Ma, K. Deng, C. Wang, J. Zhao, K. Yu, and X. Chen, ", '"F5-TTS: A Fairytaler that Fakes Fluent and Faithful Speech with Flow Matching,"', " in Proc. ACL (Long Papers), pp. 6255–6271, 2025."),
        ("[5]", " H. Zhu, L. Ye, W. Kang, Z. Yao, L. Guo, F. Kuang, Z. Han, W. Zhuang, L. Lin, and D. Povey, ", '"OmniVoice: Towards Omnilingual Zero-Shot Text-to-Speech with Diffusion Language Models,"', " in Proc. Interspeech, 2026, arXiv:2604.00688."),
        ("[6]", " J. Kim, J. Kong, and J. Son, ", '"Conditional Variational Autoencoder with Adversarial Learning for End-to-End Text-to-Speech,"', " in Proc. ICML, 2021."),
        ("[7]", " Qwen Team, ", '"Qwen3 Technical Report,"', " arXiv preprint arXiv:2505.09388, 2025."),
        ("[8]", " Boson AI, ", '"Higgs Audio V2: Redefining Expressiveness in Audio Generation,"', " GitHub repository, 2025."),
        ("[9]", " A. Conneau, M. Ma, S. Khanuja, Y. Zhang, V. Axelrod, S. Dalmia, et al., ", '"FLEURS: Few-shot Learning Evaluation of Universal Representations of Speech,"', " in Proc. IEEE SLT, pp. 798–805, 2022."),
    ]
    for col_slice, cx in [(refs[:5], col_x(0)), (refs[5:], col_x(6))]:
        tb = s_ref.shapes.add_textbox(Inches(cx), Inches(1.56), Inches(col_w(6)), Inches(5.20))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
        for r_i, (num, auth, title_q, venue) in enumerate(col_slice):
            p = tf.paragraphs[0] if r_i == 0 else tf.add_paragraph()
            p.space_after = Pt(10)
            p.line_spacing = 1.18
            set_bu_none(p)
            add_run(p, num, size=12, bold=True, color=C_BLUE)
            add_run(p, auth, size=12, color=C_NAVY)
            add_run(p, title_q, size=12, italic=True, color=C_NAVY)
            add_run(p, venue, size=12, color=C_GRAY)

    prs.save(str(OUT_PPTX))
    print(f"Saved {OUT_PPTX} ({len(prs.slides)} slides, {OUT_PPTX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_presentation()
