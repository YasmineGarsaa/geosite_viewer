"""One look for all thesis documents and figures: the colours of the Geosite Viewer app.

    from thesis_style import restyle, use_matplotlib, C
    restyle("writing/Some.docx")      # fonts, heading colours, table headers, captions, A4 page – text is not changed
    use_matplotlib()                  # same fonts and colours for charts

Run this file directly to restyle every document in writing/:   python thesis_style.py
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[4]
WRITING = ROOT / "writing"          # thesis chapters and what goes to the supervisor
WORKING = ROOT / "working_docs"     # planning and background documents


class C:
    """Palette (same as the app). Use these names in figures too."""
    GREEN = "2B6A4A"        # main colour: headings, table headers, main lines
    GREEN_DARK = "1E4D36"
    GREEN_LIGHT = "E8F1EC"  # light fills
    BLUE = "1F4E79"         # second colour: highlights, Hungary
    BLUE_LIGHT = "DBE8F5"
    SAND = "C9A46B"
    BROWN = "7A5A3A"
    GREY = "5D665F"         # captions, notes
    INK = "1F2A2E"          # body text
    LINE = "C9D1CB"         # table borders, grid lines
    # five platforms, always the same colour in every figure
    PLATFORM = {"three.js": GREEN, "model-viewer": BLUE, "Potree": SAND, "Sketchfab": BROWN, "V3Geo": GREY}


def hexc(c):
    return "#" + c


FONT = "Calibri"
# heading colours used by older documents (Word's default blues) -> our green
OLD_BLUES = {"2E74B5", "365F91", "4F81BD", "1F4E79", "0F4761", "17365D", "2E75B6", "1F3864", "2F5496", "4472C4"}


def _font(style_or_run_font, name=FONT):
    style_or_run_font.name = name
    rpr = style_or_run_font.element.get_or_add_rPr() if hasattr(style_or_run_font, "element") else None
    if rpr is not None:
        fonts = rpr.find(qn("w:rFonts"))
        if fonts is None:
            fonts = OxmlElement("w:rFonts"); rpr.insert(0, fonts)
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            fonts.set(qn(a), name)
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if fonts.get(qn(a)) is not None:
                del fonts.attrib[qn(a)]


def _style(doc, name, size, color, bold=None, italic=None, before=None, after=None):
    try:
        s = doc.styles[name]
    except KeyError:
        return
    f = s.font
    _font(f)
    f.size = Pt(size)
    f.color.rgb = RGBColor.from_string(color)
    if bold is not None: f.bold = bold
    if italic is not None: f.italic = italic
    pf = s.paragraph_format
    if before is not None: pf.space_before = Pt(before)
    if after is not None: pf.space_after = Pt(after)


def _shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def _borders(table):
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    b = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:space"), "0"); e.set(qn("w:color"), C.LINE)
        b.append(e)
    tblPr.append(b)


def _has_picture(row):
    return any(el.tag.endswith("}drawing") for el in row._tr.iter())


def restyle(path):
    """Apply the common look to one .docx in place. Only formatting changes; the text stays as it is."""
    path = Path(path)
    doc = Document(path)

    # page: A4, keep orientation and margins
    for sec in doc.sections:
        land = sec.orientation == WD_ORIENT.LANDSCAPE or (sec.page_width and sec.page_height and sec.page_width > sec.page_height)
        sec.page_width, sec.page_height = (Cm(29.7), Cm(21.0)) if land else (Cm(21.0), Cm(29.7))

    # styles
    _style(doc, "Normal", 10.5, C.INK)
    _style(doc, "Title", 22, C.GREEN, bold=True, after=4)
    _style(doc, "Subtitle", 12, C.GREY, italic=False)
    _style(doc, "Heading 1", 15, C.GREEN, bold=True, before=14, after=4)
    _style(doc, "Heading 2", 12.5, C.GREEN_DARK, bold=True, before=10, after=3)
    _style(doc, "Heading 3", 11, C.GREY, bold=True, before=8, after=2)
    _style(doc, "Caption", 9.5, C.GREY, italic=True, bold=False)
    for name in ("List Bullet", "List Number", "List Paragraph"):
        try: _font(doc.styles[name].font)
        except KeyError: pass

    for p in doc.paragraphs:
        sname = p.style.name if p.style is not None else ""
        heading = sname.startswith(("Heading", "Title"))
        caption = not heading and (sname == "Caption" or (len(p.text) < 320 and re.match(r"(Figure|Table) \d+(\.\d+)?[:.]", p.text)))
        for r in p.runs:
            f = r.font
            if f.name and f.name != FONT and not (f.name or "").startswith(("Consolas", "Courier", "Segoe UI Symbol")):
                _font(f)
            if heading:
                f.color.rgb = None; f.size = None; f.name = None
            elif f.color is not None and f.color.type is not None and f.color.rgb is not None and str(f.color.rgb) in OLD_BLUES:
                f.color.rgb = RGBColor.from_string(C.GREEN)   # big coloured title runs in generated docs
            if caption:
                f.italic = True; f.size = Pt(9.5); f.color.rgb = RGBColor.from_string(C.GREY)

    # big document titles written as plain paragraphs (large bold run near the top) -> green like the headings
    for p in doc.paragraphs[:4]:
        for r in p.runs:
            if r.font.size is not None and r.font.size.pt >= 16:
                r.font.color.rgb = RGBColor.from_string(C.GREEN)
        if p.style is not None and p.style.name == "Title":
            for r in p.runs:
                r.font.color.rgb = RGBColor.from_string(C.GREEN)

    # tables: thin grey borders, green header row with white bold text (not for picture tables)
    for t in doc.tables:
        if len(t.rows) < 2 or _has_picture(t.rows[0]) or not any(c.text.strip() for c in t.rows[0].cells):
            continue
        _borders(t)
        for c in t.rows[0].cells:
            _shade(c, C.GREEN)
            for p in c.paragraphs:
                for r in p.runs:
                    r.font.bold = True; r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        for row in t.rows[1:]:
            for c in row.cells:
                tcPr = c._tc.tcPr
                shd = tcPr.find(qn("w:shd")) if tcPr is not None else None
                if shd is not None and (shd.get(qn("w:fill")) or "").upper() not in ("", "AUTO", "FFFFFF"):
                    _shade(c, C.GREEN_LIGHT)          # any old highlight colour -> light green
                for p in c.paragraphs:
                    for r in p.runs:
                        if r.font.color is not None and r.font.color.type is not None and str(r.font.color.rgb) in OLD_BLUES:
                            r.font.color.rgb = RGBColor.from_string(C.GREEN)
    doc.save(path)


def use_matplotlib():
    """Same font and colours for matplotlib figures (no title inside the picture: the caption is in the document)."""
    import matplotlib as mpl
    mpl.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Calibri", "Carlito", "DejaVu Sans"],
        "font.size": 10, "text.color": hexc(C.INK), "axes.labelcolor": hexc(C.INK),
        "axes.edgecolor": hexc(C.LINE), "xtick.color": hexc(C.GREY), "ytick.color": hexc(C.GREY),
        "axes.prop_cycle": mpl.cycler(color=[hexc(x) for x in (C.GREEN, C.BLUE, C.SAND, C.BROWN, C.GREY)]),
        "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.08,
    })


if __name__ == "__main__":
    for f in sorted([*WRITING.glob("*.docx"), *WORKING.glob("*.docx")]):
        if f.name.startswith("~$"):
            continue
        restyle(f)
        print("restyled", f.name)
