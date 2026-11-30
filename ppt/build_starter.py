"""Build the 5-slide PropManager starter deck from the public site's design system."""
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUT = ROOT / "PropManager_Starter_5.pptx"

GREEN = RGBColor(0x36, 0x5F, 0x53)
GREEN_DARK = RGBColor(0x29, 0x4B, 0x42)
OFFWHITE = RGBColor(0xFA, 0xFE, 0xF9)
SAGE = RGBColor(0xE6, 0xEE, 0xE8)
SAGE2 = RGBColor(0xF0, 0xF4, 0xF0)
INK = RGBColor(0x26, 0x33, 0x42)
MUTED = RGBColor(0x6E, 0x7A, 0x74)
LINE = RGBColor(0xDD, 0xE4, 0xDE)
AMBER = RGBColor(0xB5, 0x88, 0x4F)
NAVY = RGBColor(0x31, 0x4B, 0x66)
CORAL = RGBColor(0xB9, 0x6E, 0x62)
FONT = "Aptos"
HEAD = "Manrope"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def slide(bg=OFFWHITE):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = bg
    return s


def text(s, value, x, y, w, h, size=16, bold=False, color=INK,
         align=PP_ALIGN.LEFT, font=FONT, valign=MSO_ANCHOR.TOP, italic=False, line_spacing=1.15):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = valign
    for i, line in enumerate(value.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        p.line_spacing = line_spacing
        for r in p.runs:
            r.font.name = font
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.italic = italic
            r.font.color.rgb = color
    return box


def rect(s, x, y, w, h, fill, line=None, rounded=False):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
                            Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1)
    if rounded:
        try:
            sh.adjustments[0] = 0.12
        except (IndexError, AttributeError):
            pass
    return sh


def glyph(s, x, y, size, tile=None, stroke=OFFWHITE, width=2.3):
    if tile:
        rect(s, x, y, size, size, tile, rounded=True)
    u = size / 36
    def p(a, b):
        return x + a * u, y + b * u
    def line(a, b):
        ax, ay = p(*a); bx, by = p(*b)
        c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(ax), Inches(ay), Inches(bx), Inches(by))
        c.line.color.rgb = stroke
        c.line.width = Pt(width)
    for pair in [((6.5, 16.2), (18, 7)), ((18, 7), (29.5, 16.2)),
                 ((6.5, 16.2), (6.5, 29.5)), ((29.5, 16.2), (29.5, 29.5)),
                 ((12.2, 29.5), (12.2, 17.8)), ((12.2, 17.8), (23.8, 17.8)),
                 ((23.8, 17.8), (23.8, 29.5)), ((4.5, 29.5), (31.5, 29.5)),
                 ((25.4, 12.7), (28.2, 12.7)), ((28.2, 12.7), (28.2, 15.8))]:
        line(*pair)
    dot = s.shapes.add_shape(MSO_SHAPE.OVAL, *[Inches(v) for v in p(20.65, 22.65)], Inches(1.7 * u), Inches(1.7 * u))
    dot.fill.solid(); dot.fill.fore_color.rgb = stroke; dot.line.fill.background()


def picture(s, path, x, y, w, h):
    with Image.open(path) as im:
        iw, ih = im.size
    sh = s.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    ri, rb = iw / ih, w / h
    if ri > rb:
        sh.crop_left = sh.crop_right = (1 - rb / ri) / 2
    else:
        sh.crop_top = sh.crop_bottom = (1 - ri / rb) / 2
    return sh


def footer(s, n):
    text(s, "PropManager · OJT starter deck · Aranya Datta", 0.55, 7.05, 9, 0.25, 9, color=MUTED)
    text(s, f"{n} / 5", 12.0, 7.05, 0.8, 0.25, 9, color=MUTED, align=PP_ALIGN.RIGHT)


def kicker(s, label, color=GREEN, x=0.7, y=0.45):
    text(s, label, x, y, 11, 0.3, 11, bold=True, color=color)


def heading(s, title, y=0.85, size=31, color=INK, w=12):
    text(s, title, 0.7, y, w, 0.9, size, bold=True, color=color, font=HEAD)


def card(s, x, y, w, h, title, body, accent=GREEN):
    rect(s, x, y, w, h, OFFWHITE, line=LINE, rounded=True)
    rect(s, x, y, 0.07, h, accent)
    text(s, title, x + 0.22, y + 0.16, w - 0.4, 0.38, 15, bold=True, color=accent, font=HEAD)
    text(s, body, x + 0.22, y + 0.6, w - 0.4, h - 0.7, 12.5, color=INK, line_spacing=1.28)


# 1 — Cover
s = slide(GREEN)
glyph(s, 0.85, 1.4, 1.55, tile=OFFWHITE, stroke=GREEN, width=2.4)
text(s, "propmanager", 2.65, 1.55, 9, 0.9, 46, bold=True, color=OFFWHITE, font=HEAD)
text(s, "Property care, considered.", 2.7, 2.45, 9, 0.5, 20, color=AMBER, font=HEAD, italic=True)
rect(s, 0.9, 3.35, 11.5, 0.03, AMBER)
text(s, "A rental and property-care platform for renters, owners and brokers",
     0.95, 3.72, 11.4, 0.9, 23, color=OFFWHITE)
text(s, "Aranya Datta · B.Tech CSE · Polaris School of Technology",
     0.95, 4.72, 11.4, 0.45, 15, color=SAGE)
text(s, "On-job training final demo · Vercel + Flask + Neon Postgres",
     0.95, 5.25, 11.4, 0.45, 14, color=SAGE)
text(s, "Sample data preloaded — every screen has real content",
     0.95, 6.35, 11, 0.4, 12.5, color=AMBER)

# 2 — Why
s = slide(SAGE2)
kicker(s, "THE PROBLEM → THE SOLUTION")
heading(s, "A repair is a person, not a ticket number.")
card(s, 0.7, 2.0, 5.8, 2.0, "Before", "Calls, messages and spreadsheets split one repair across three people. Nobody shares the same record.", accent=CORAL)
card(s, 6.75, 2.0, 5.8, 2.0, "With PropManager", "Renters, owners and brokers work from one shared record — with status, history and a clear next step.", accent=GREEN)
text(s, "One shared conversation. From first report to follow-up.", 0.75, 4.55, 11.8, 0.6, 24, bold=True,
     color=GREEN_DARK, font=HEAD, align=PP_ALIGN.CENTER)
for i, (t, b, c) in enumerate([
    ("Renter", "Browse, apply, report, follow", GREEN),
    ("Owner", "Portfolio, units, approvals, ledger", AMBER),
    ("Broker", "Priority queue, board, team, insights", NAVY),
]):
    x = 0.7 + i * 4.15
    rect(s, x, 5.4, 3.85, 1.1, OFFWHITE, line=LINE, rounded=True)
    text(s, t, x + 0.18, 5.55, 3.5, 0.35, 15, bold=True, color=c, font=HEAD)
    text(s, b, x + 0.18, 5.95, 3.5, 0.4, 11.5, color=MUTED)
footer(s, 2)

# 3 — Workspace tour
s = slide(OFFWHITE)
kicker(s, "WORKSPACE TOUR")
heading(s, "Three views, one truth", size=30)
picture(s, ASSETS / "owner.jpeg", 0.7, 1.8, 7.25, 4.55)
rect(s, 8.25, 1.8, 4.35, 4.55, SAGE2, line=LINE, rounded=True)
text(s, "Owner dashboard", 8.55, 2.05, 3.8, 0.45, 19, bold=True, color=GREEN_DARK, font=HEAD)
for i, t in enumerate([
    "8 properties and unit-level inventory",
    "Accept applications; assign a unit automatically",
    "Add property and maintenance requests",
    "Commission ledger — obligations only",
]):
    text(s, "•  " + t, 8.55, 2.72 + i * 0.82, 3.7, 0.7, 12.5, color=INK)
text(s, "Sample sign-in: rohan.owner@propmanager.demo · OwnerDemo@2026",
     8.55, 5.85, 3.7, 0.4, 10.5, color=MUTED)
footer(s, 3)

# 4 — Operations and discovery
s = slide(OFFWHITE)
kicker(s, "OPERATIONS & DISCOVERY")
heading(s, "Everything needed to keep a home moving", size=29)
picture(s, ASSETS / "map.jpeg", 0.7, 1.75, 5.85, 4.6)
picture(s, ASSETS / "broker.jpeg", 6.75, 1.75, 5.85, 4.6)
text(s, "Browse homes with map pins, filters and verified badges", 0.7, 6.45, 5.85, 0.35, 10.5, color=MUTED, align=PP_ALIGN.CENTER)
text(s, "Broker priority queue, board and live request status", 6.75, 6.45, 5.85, 0.35, 10.5, color=MUTED, align=PP_ALIGN.CENTER)
footer(s, 4)

# 5 — Under the hood + closing
s = slide(GREEN)
kicker(s, "BUILT TO LAST", color=AMBER, x=0.9)
heading(s, "Simple stack. Serious safeguards.", color=OFFWHITE, y=0.85, w=11.5)
boxes = [
    ("Browser", "Vite + vanilla JS", OFFWHITE),
    ("Vercel", "Static site + /api function", OFFWHITE),
    ("Flask", "Role checks + CSRF", OFFWHITE),
    ("Neon", "Pooled Postgres · Singapore", OFFWHITE),
]
for i, (t, b, c) in enumerate(boxes):
    x = 0.9 + i * 3.05
    rect(s, x, 2.05, 2.75, 1.35, GREEN_DARK, line=AMBER, rounded=True)
    text(s, t, x + 0.15, 2.2, 2.45, 0.35, 15, bold=True, color=c, font=HEAD)
    text(s, b, x + 0.15, 2.62, 2.45, 0.55, 11, color=SAGE)
    if i < 3:
        ch = s.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(x + 2.8), Inches(2.5), Inches(0.22), Inches(0.4))
        ch.fill.solid(); ch.fill.fore_color.rgb = AMBER; ch.line.fill.background()
text(s, "Argon2id · opaque server sessions · SHA-256 token hashes · HttpOnly cookies · CSRF · RBAC",
     0.9, 3.7, 11.6, 0.45, 13, color=SAGE, align=PP_ALIGN.CENTER)
rect(s, 0.9, 4.45, 11.5, 0.03, AMBER)
text(s, "Try the sample personas", 0.9, 4.7, 11, 0.4, 17, bold=True, color=AMBER, font=HEAD)
text(s, "rohan.owner@propmanager.demo · OwnerDemo@2026\nasha.broker@propmanager.demo · BrokerDemo@2026\nmeera.renter@propmanager.demo · RenterDemo@2026",
     0.9, 5.15, 11, 1.0, 13, color=SAGE, line_spacing=1.4)
text(s, "One home. One shared record. One clear next step.", 0.9, 6.5, 11, 0.5,
     20, bold=True, color=OFFWHITE, font=HEAD, align=PP_ALIGN.CENTER)

prs.save(OUT)
print(f"Saved {OUT} with {len(prs.slides)} slides")
