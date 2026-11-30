"""Build the PropManager OJT viva deck from the project's UI design system.

Colours are taken from src/styles.css (default brand theme):
  deep green #365F53, dark green #294B42, off-white #FAFEF9,
  sage #E6EEE8, ink #263342, amber #B5884F, coral #B96E62.
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUT = ROOT / "PropManager_Viva_Deck.pptx"

GREEN = RGBColor(0x36, 0x5F, 0x53)
GREEN_DARK = RGBColor(0x29, 0x4B, 0x42)
OFFWHITE = RGBColor(0xFA, 0xFE, 0xF9)
SAGE = RGBColor(0xE6, 0xEE, 0xE8)
SAGE_2 = RGBColor(0xF0, 0xF4, 0xF0)
INK = RGBColor(0x26, 0x33, 0x42)
MUTED = RGBColor(0x6E, 0x7A, 0x74)
LINE = RGBColor(0xDD, 0xE4, 0xDE)
AMBER = RGBColor(0xB5, 0x88, 0x4F)
CORAL = RGBColor(0xB9, 0x6E, 0x62)
NAVY = RGBColor(0x31, 0x4B, 0x66)
CHAMPAGNE = RGBColor(0xE6, 0xD2, 0xAA)

HEAD_FONT = "Manrope"
BODY_FONT = "Aptos"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def slide(bg=OFFWHITE):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = bg
    return s


def text(s, value, x, y, w, h, size=18, bold=False, color=INK,
         align=PP_ALIGN.LEFT, font=BODY_FONT, valign=MSO_ANCHOR.TOP,
         italic=False, line_spacing=1.15):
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
        for run in p.runs:
            run.font.name = font
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.italic = italic
            run.font.color.rgb = color
    return box


def rect(s, x, y, w, h, fill, line=None, rounded=False, line_width=1):
    shape = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_width)
    if rounded:
        try:
            shape.adjustments[0] = 0.12
        except (IndexError, AttributeError):
            pass
    return shape


def glyph(s, x, y, size, tile=None, stroke=OFFWHITE, width=2.2):
    """Draw the house mark with connectors so it stays vector/themeable."""
    if tile:
        rect(s, x, y, size, size, tile, rounded=True)
    u = size / 36.0
    def p(px, py):
        return x + px * u, y + py * u
    def line(a, b):
        ax, ay = p(*a); bx, by = p(*b)
        c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(ax), Inches(ay), Inches(bx), Inches(by))
        c.line.color.rgb = stroke
        c.line.width = Pt(width)
        return c
    line((6.5, 16.2), (18, 7))
    line((18, 7), (29.5, 16.2))
    line((6.5, 16.2), (6.5, 29.5))
    line((29.5, 16.2), (29.5, 29.5))
    line((12.2, 29.5), (12.2, 17.8))
    line((12.2, 17.8), (23.8, 17.8))
    line((23.8, 17.8), (23.8, 29.5))
    line((4.5, 29.5), (31.5, 29.5))
    line((25.4, 12.7), (28.2, 12.7))
    line((28.2, 12.7), (28.2, 15.8))
    dot = s.shapes.add_shape(MSO_SHAPE.OVAL, *[Inches(v) for v in p(21.5 - .85, 23.5 - .85)], Inches(1.7 * u), Inches(1.7 * u))
    dot.fill.solid(); dot.fill.fore_color.rgb = stroke; dot.line.fill.background()


def picture_cover(s, path, x, y, w, h):
    with Image.open(path) as im:
        iw, ih = im.size
    shape = s.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    ratio_img = iw / ih
    ratio_box = w / h
    if ratio_img > ratio_box:
        keep = ratio_box / ratio_img
        shape.crop_left = shape.crop_right = (1 - keep) / 2
    else:
        keep = ratio_img / ratio_box
        shape.crop_top = shape.crop_bottom = (1 - keep) / 2
    return shape


def footer(s, n, dark=False):
    c = SAGE if dark else MUTED
    text(s, "PropManager  ·  OJT final demo  ·  Aranya Datta", 0.55, 7.05, 8, 0.25, 9, color=c)
    text(s, f"{n:02d} / 11", 12.0, 7.05, 0.8, 0.25, 9, color=c, align=PP_ALIGN.RIGHT)


def kicker(s, label, color=GREEN, x=0.7, y=0.45):
    text(s, label, x, y, 11, 0.3, 11, bold=True, color=color)


def heading(s, title, y=0.85, size=32, color=INK, x=0.7, w=12):
    text(s, title, x, y, w, 0.85, size, bold=True, color=color, font=HEAD_FONT)


def bullet_card(s, x, y, w, h, title, body, accent=GREEN):
    rect(s, x, y, w, h, OFFWHITE, line=LINE, rounded=True)
    rect(s, x, y, 0.07, h, accent)
    text(s, title, x + 0.24, y + 0.18, w - 0.45, 0.4, 15, bold=True, color=accent, font=HEAD_FONT)
    text(s, body, x + 0.24, y + 0.63, w - 0.45, h - 0.75, 12.5, color=INK, line_spacing=1.25)


# 1 — Title
s = slide(GREEN)
glyph(s, 0.9, 1.55, 1.5, tile=OFFWHITE, stroke=GREEN, width=2.4)
text(s, "propmanager", 2.65, 1.72, 8, 0.9, 46, bold=True, color=OFFWHITE, font=HEAD_FONT)
text(s, "Property care, considered.", 2.7, 2.62, 8, 0.5, 20, color=CHAMPAGNE, font=HEAD_FONT, italic=True)
rect(s, 0.9, 3.45, 11.5, 0.03, CHAMPAGNE)
text(s, "A rental and property-care platform for renters, owners and brokers",
     0.95, 3.8, 11.4, 0.8, 22, color=OFFWHITE)
text(s, "Aranya Datta  ·  B.Tech CSE, 1st year  ·  Polaris School of Technology",
     0.95, 4.8, 11.4, 0.5, 15, color=SAGE)
text(s, "Four-week On-Job Training  ·  Final demo submission  ·  Built with Sayali",
     0.95, 5.35, 11.4, 0.5, 14, color=SAGE)
text(s, "Deployed on Vercel with Neon Postgres", 0.95, 6.5, 11, 0.4, 12, color=CHAMPAGNE)

# 2 — Problem
s = slide(OFFWHITE)
kicker(s, "THE PROBLEM")
heading(s, "Every repair starts with a person — not a ticket.")
bullet_card(s, 0.7, 2.0, 5.8, 1.55, "Today", "Calls, messages and spreadsheets split one repair across three people. Nobody shares the same record.")
bullet_card(s, 6.75, 2.0, 5.8, 1.55, "With PropManager", "Renters, owners and brokers work from one shared record, with status, history and a clear next step.", accent=GREEN)
text(s, "“A repair is a worry until it becomes a plan.”", 0.75, 4.15, 11.8, 0.9, 28, bold=True,
     color=GREEN_DARK, font=HEAD_FONT, italic=True, align=PP_ALIGN.CENTER)
text(s, "Role-aware views keep each person focused — on the same truth.",
     1.5, 5.25, 10.3, 0.5, 16, color=MUTED, align=PP_ALIGN.CENTER)
footer(s, 2)

# 3 — Solution / personas
s = slide(SAGE_2)
kicker(s, "THE SOLUTION")
heading(s, "One platform, three role-aware views")
cards = [
    ("Renter", "Browse homes, apply, report issues, follow the timeline and see the ledger.", GREEN),
    ("Owner", "Manage listings and units, accept applications, see portfolio health and commissions.", AMBER),
    ("Broker", "Triage issues, manage the board, coordinate technicians and lead the organization.", NAVY),
]
for i, (title, body, col) in enumerate(cards):
    x = 0.7 + i * 4.15
    rect(s, x, 2.05, 3.85, 3.75, OFFWHITE, line=LINE, rounded=True)
    rect(s, x, 2.05, 3.85, 0.09, col)
    glyph(s, x + 0.3, 2.45, 0.75, tile=SAGE, stroke=col, width=2.6)
    text(s, title, x + 0.3, 3.45, 3.2, 0.5, 22, bold=True, color=col, font=HEAD_FONT)
    text(s, body, x + 0.3, 4.05, 3.2, 1.5, 13, color=INK, line_spacing=1.3)
text(s, "Same workflow. Different permissions. No data leaks between roles.",
     0.75, 6.2, 11.8, 0.45, 15, color=GREEN_DARK, align=PP_ALIGN.CENTER, bold=True)
footer(s, 3)

# 4 — Architecture
s = slide(OFFWHITE)
kicker(s, "ARCHITECTURE")
heading(s, "Browser → Vercel → Flask → Neon")
boxes = [
    ("Browser", "Vite + vanilla JS\nLeaflet maps", GREEN),
    ("Vercel", "Static site\n/api/:path* rewrite", NAVY),
    ("Flask function", "api/index.py\nRole checks + SQL", GREEN_DARK),
    ("Neon Postgres", "Pooled connection\nSingapore region", AMBER),
]
for i, (title, body, col) in enumerate(boxes):
    x = 0.65 + i * 3.2
    rect(s, x, 2.35, 2.8, 2.25, OFFWHITE, line=LINE, rounded=True)
    rect(s, x, 2.35, 2.8, 0.08, col)
    text(s, title, x + 0.18, 2.65, 2.45, 0.5, 17, bold=True, color=col, font=HEAD_FONT)
    text(s, body, x + 0.18, 3.3, 2.45, 1.0, 12.5, color=INK)
    if i < 3:
        a = s.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(x + 2.87), Inches(3.2), Inches(0.28), Inches(0.5))
        a.fill.solid(); a.fill.fore_color.rgb = SAGE; a.line.fill.background()
text(s, "One domain keeps cookies same-origin — so sessions and CSRF work without CORS.",
     0.7, 5.35, 11.9, 0.5, 15, color=GREEN_DARK, bold=True, align=PP_ALIGN.CENTER)
text(s, "SQLite remains the local default; Postgres is used in production because Vercel's filesystem is read-only.",
     1.2, 6.0, 10.9, 0.6, 12.5, color=MUTED, align=PP_ALIGN.CENTER)
footer(s, 4)

# 5 — Owner
s = slide(OFFWHITE)
kicker(s, "WALKTHROUGH · OWNER")
heading(s, "Portfolio, applications and obligations")
picture_cover(s, ASSETS / "owner.jpeg", 0.7, 1.75, 7.4, 4.6)
rect(s, 8.4, 1.75, 4.2, 4.6, SAGE_2, line=LINE, rounded=True)
text(s, "Rohan Kapoor", 8.7, 2.05, 3.6, 0.5, 20, bold=True, color=GREEN_DARK, font=HEAD_FONT)
for i, t in enumerate([
    "Eight properties with unit-level inventory",
    "Accept an application → unit assigned, timeline updated",
    "Renter and broker notified automatically",
    "Commission ledger: obligations only, no money moves",
]):
    text(s, "•  " + t, 8.7, 2.8 + i * 0.85, 3.55, 0.75, 13, color=INK)
footer(s, 5)

# 6 — Renter
s = slide(OFFWHITE)
kicker(s, "WALKTHROUGH · RENTER")
heading(s, "Discovery, requests and history")
picture_cover(s, ASSETS / "renter.jpeg", 0.7, 1.75, 7.4, 4.6)
rect(s, 8.4, 1.75, 4.2, 4.6, SAGE_2, line=LINE, rounded=True)
text(s, "Meera Iyer", 8.7, 2.05, 3.6, 0.5, 20, bold=True, color=GREEN_DARK, font=HEAD_FONT)
for i, t in enumerate([
    "Browse Homes: filters, map pins, shortlists",
    "Request a viewing → becomes an org Website lead",
    "Report a problem with category and importance",
    "Status history in plain language; monthly ledger",
]):
    text(s, "•  " + t, 8.7, 2.8 + i * 0.85, 3.55, 0.75, 13, color=INK)
footer(s, 6)

# 7 — Broker
s = slide(OFFWHITE)
kicker(s, "WALKTHROUGH · BROKER")
heading(s, "One operations dashboard")
picture_cover(s, ASSETS / "broker_queue.jpeg", 0.7, 1.75, 7.4, 4.6)
rect(s, 8.4, 1.75, 4.2, 4.6, SAGE_2, line=LINE, rounded=True)
text(s, "Asha Mehta", 8.7, 2.05, 3.6, 0.5, 20, bold=True, color=GREEN_DARK, font=HEAD_FONT)
for i, t in enumerate([
    "Priority queue: urgency, impact, wait time",
    "Similar reports + distinct residents as guidance",
    "Board: Pending → In Progress → Resolved / Skipped",
    "Skipping requires a reason. Human decides.",
]):
    text(s, "•  " + t, 8.7, 2.8 + i * 0.85, 3.55, 0.75, 13, color=INK)
footer(s, 7)

# 8 — Security
s = slide(SAGE_2)
kicker(s, "SECURITY & DATA")
heading(s, "Protections are in the API, not just the screen")
items = [
    ("Argon2id", "Memory-hard password hashes with salt."),
    ("Sessions", "Opaque tokens; only SHA-256 hashes stored."),
    ("Cookies", "HttpOnly · Secure · SameSite=Lax."),
    ("CSRF + RBAC", "Double-submit token; role checks on every route."),
]
for i, (t, b) in enumerate(items):
    x = 0.7 + (i % 2) * 6.15
    y = 2.0 + (i // 2) * 2.15
    bullet_card(s, x, y, 5.8, 1.8, t, b)
text(s, "Parameterized SQL prevents injection. CORS is avoided by same-origin Vercel routing.",
     0.75, 6.5, 11.8, 0.4, 14, color=GREEN_DARK, align=PP_ALIGN.CENTER, bold=True)
footer(s, 8)

# 9 — Performance
s = slide(OFFWHITE)
kicker(s, "PERFORMANCE WORK")
heading(s, "A measured fix, not a guess")
text(s, "The Vercel function ran in Virginia while Neon was in Singapore — about 230 ms per query.",
     0.75, 1.9, 11.8, 0.5, 15, color=INK)
rect(s, 0.75, 2.7, 5.6, 2.4, RGBColor(0xFB, 0xEF, 0xED), line=CORAL, rounded=True)
text(s, "BEFORE", 1.05, 3.0, 5, 0.4, 12, bold=True, color=CORAL)
text(s, "2.5 s", 1.05, 3.5, 5, 1.0, 46, bold=True, color=CORAL, font=HEAD_FONT)
text(s, "typical API response", 1.05, 4.5, 5, 0.4, 13, color=MUTED)
rect(s, 6.95, 2.7, 5.6, 2.4, SAGE, line=GREEN, rounded=True)
text(s, "AFTER  ·  regions: [\"sin1\"]", 7.25, 3.0, 5, 0.4, 12, bold=True, color=GREEN)
text(s, "0.2 s", 7.25, 3.5, 5, 1.0, 46, bold=True, color=GREEN, font=HEAD_FONT)
text(s, "same region as the database", 7.25, 4.5, 5, 0.4, 13, color=MUTED)
text(s, "~10× faster", 0.75, 5.5, 11.8, 0.7, 30, bold=True, color=GREEN_DARK,
     font=HEAD_FONT, align=PP_ALIGN.CENTER)
text(s, "Also: connection pooling · batched DDL · session cache · parallel frontend requests",
     0.75, 6.4, 11.8, 0.45, 13.5, color=MUTED, align=PP_ALIGN.CENTER)
footer(s, 9)

# 10 — Known issues
s = slide(OFFWHITE)
kicker(s, "KNOWN ISSUES & LIMITATIONS")
heading(s, "What is honest about the current stage")
rect(s, 0.7, 1.85, 5.8, 4.35, SAGE_2, line=LINE, rounded=True)
text(s, "Documented gaps", 1.0, 2.1, 5.2, 0.5, 19, bold=True, color=GREEN_DARK, font=HEAD_FONT)
for i, t in enumerate([
    "Technicians: directory exists, assignment is manual",
    "Portfolio insights: not functional yet",
    "Opening a property shows a minor spelling error",
    "No payments, no row-level tenant isolation",
    "No email/SMS; no encryption-at-rest claim",
]):
    text(s, "•  " + t, 1.0, 2.85 + i * 0.62, 5.15, 0.55, 12.5, color=INK)
rect(s, 6.75, 1.85, 5.8, 4.35, OFFWHITE, line=LINE, rounded=True)
text(s, "Next steps", 7.05, 2.1, 5.2, 0.5, 19, bold=True, color=AMBER, font=HEAD_FONT)
for i, t in enumerate([
    "Automated technician matching by trade and availability",
    "Build insights from existing analytics data",
    "Correct the property-detail text",
    "Organization-level row isolation",
    "Payments and notification channels",
]):
    text(s, "→  " + t, 7.05, 2.85 + i * 0.62, 5.15, 0.55, 12.5, color=INK)
text(s, "Reporting a known defect shows testing discipline — it is not a hidden failure.",
     0.75, 6.45, 11.8, 0.4, 14, color=GREEN_DARK, align=PP_ALIGN.CENTER, bold=True)
footer(s, 10)

# 11 — Closing
s = slide(GREEN)
glyph(s, 0.9, 1.5, 1.35, tile=OFFWHITE, stroke=GREEN, width=2.4)
text(s, "Thank you", 2.5, 1.62, 9, 0.9, 44, bold=True, color=OFFWHITE, font=HEAD_FONT)
rect(s, 0.9, 3.15, 11.5, 0.03, CHAMPAGNE)
text(s, "One home. One shared record. One clear next step.",
     0.95, 3.65, 11.4, 0.9, 28, bold=True, color=CHAMPAGNE, font=HEAD_FONT)
text(s, "PropManager  ·  Aranya Datta  ·  Polaris School of Technology",
     0.95, 5.0, 11.4, 0.5, 16, color=SAGE)
text(s, "Built, secured and deployed over four weeks of on-job training.",
     0.95, 5.55, 11.4, 0.5, 14, color=SAGE)

prs.save(OUT)
print(f"Saved {OUT} with {len(prs.slides)} slides")
