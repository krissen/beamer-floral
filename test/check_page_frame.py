"""Check the page frame (layout=perimeter) from the test documents' output.

Usage: check_page_frame.py page-frame.pdf page-frame.log page-frame-stock.log
(page-frame-stock.pdf is read from beside its log.)

On every framed page of test/page-frame.tex the band must be painted along all
four sides, the gap between it and the text must be empty, and every word, the
headline's included, must lie inside the gap. Pages with a layout of their own
must have the document's margins and headline back, and a frame's own settings hold
on all its pages and on no other frame's. The Floral theme leaves the band free, so its log
has no warning; test/page-frame-stock.tex must warn of its headline and
footline, of the band that is narrowed on frame 2 and of the flora that is too
narrow to be drawn on frame 3, and its PDF must have the band and the headline
at the paper's top.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

pdf, log, stock = (Path(a) for a in sys.argv[1:4])
DPI = 72
GAP = 4.0  # mm between the band and the text (frame_gap in beamer-floral.lua)
W, H = 160.0, 90.0
MM = 72 / 25.4
# page -> band in mm (0: not framed), least ink on each side of the band,
# whether the gap is empty, whether the page has a headline
FRAMED = {n: (12.0, 0.2, True, True) for n in (5, 9, 10, 14, 16)}
FRAMED |= {1: (12.0, 0.2, True, False), 2: (12.0, 0.2, True, False), 8: (12.0, 0.2, True, False),
           3: (12.0, 0.08, True, True), 4: (12.0, 0.2, True, True),
           6: (12.0, 0.2, False, True), 7: (8.0, 0.2, True, True)}
FRAMED |= {n: (12.0, 0.2, True, True) for n in range(17, 21)}
FRAMED |= {n: (8.0, 0.2, True, True) for n in range(25, 29)}
UNFRAMED = {11: 25.0, 12: None, 13: None, 15: 25.0,  # left margin in mm of the text, where checked
            21: 25.0, 22: 25.0, 23: 25.0, 24: 25.0, 29: None, 30: 25.0, 31: 25.0, 32: 25.0}
SURROUND = [*range(21, 25), *range(30, 33)]  # the pattern fills the page, not only a band
# A frame's own pattern is denser than the document's asanoha: shippo in a band,
# stars_8_4 round the text of a surround page.
OWN_BAND, OWN_SURROUND = (19, 20, 27, 28), (23, 24, 30, 31)
errors = []

def render(path):
    """A PDF's pages in grey: number -> (width, height, rows)."""
    with tempfile.TemporaryDirectory() as directory:
        subprocess.check_call(["pdftoppm", "-r", str(DPI), "-gray", str(path), f"{directory}/p"])
        out = {}
        for image in Path(directory).iterdir():
            header, rows = image.read_bytes().split(b"\n255\n", 1)
            out[int(image.stem.split("-")[1])] = (*map(int, header.split()[1:3]), rows)
    return out


pages = render(pdf)
if sorted(pages) != sorted([*FRAMED, *UNFRAMED]):
    errors.append(f"pages {sorted(pages)}, expected {sorted([*FRAMED, *UNFRAMED])}")


def share(page, x0, y0, x1, y1, below=235, rendered=pages):
    """The share of inked pixels in a rectangle given in mm from the top left."""
    width, _, rows = rendered[page]
    x0, y0, x1, y1 = (round(v * DPI / 25.4) for v in (x0, y0, x1, y1))
    dark = sum(rows[y * width + x] < below for y in range(y0, y1) for x in range(x0, x1))
    return dark / ((x1 - x0) * (y1 - y0))


def words(page):
    """The words of a page with their boxes in mm, from the top left."""
    text = subprocess.check_output(["pdftotext", "-f", str(page), "-l", str(page), "-bbox", str(pdf), "-"], text=True)
    return [(*(float(v) / MM for v in box), word) for *box, word in re.findall(
        r'xMin="([-\d.]+)" yMin="([-\d.]+)" xMax="([-\d.]+)" yMax="([-\d.]+)">([^<]*)</word>', text)]


def sides(a, b):
    """The four strips between the distances a and b from the paper's edge, corners left out."""
    return {"left": (a, b, b, H - b), "right": (W - b, b, W - a, H - b),
            "top": (b, a, W - b, b), "foot": (b, H - b, W - b, H - a)}


for page, (band, ink, clear, headline) in sorted(FRAMED.items()):
    if page not in pages:
        continue
    for side, strip in sides(0, band).items():
        got = share(page, *strip)
        if got < ink:
            errors.append(f"page {page}: the band's {side} side has {got:.3f} ink, need {ink}")
        if page in OWN_BAND and got < 0.65:
            errors.append(f"page {page}: the band's {side} side has {got:.3f} ink, not the frame's pattern")
    if clear:
        for side, strip in sides(band + 0.8, band + GAP - 0.8).items():
            got = share(page, *strip)
            if got > 0.005:
                errors.append(f"page {page}: {got:.3f} ink in the gap inside the band's {side} side")
    inner = band + GAP - 0.3
    found = words(page)
    if not found:
        errors.append(f"page {page}: no words")
    for x0, y0, x1, y1, word in found:
        # A word's box starts at its font's ascent, above its ink; the gap's
        # ink is measured above.
        if x0 < inner or y0 < inner - 1.5 or x1 > W - inner or y1 > H - inner:
            errors.append(f"page {page}: '{word}' at {x0:.1f},{y0:.1f}..{x1:.1f},{y1:.1f} mm reaches into the band")
    top = min((w for w in found), key=lambda w: w[1], default=None)
    if headline and top and top[4] != "First":
        errors.append(f"page {page}: the headline is not the first line inside the band")
    if page == 1:
        title = [w for w in found if w[4] == "Framed"]
        if not title or abs((title[0][0] + title[0][2]) / 2 - W / 2) > 0.6:
            errors.append(f"page {page}: the title is not centred")
    elif page != 2:
        left = min((w[0] for w in found if not (headline and w == top)), default=0)
        if abs(left - band - GAP) > 0.6:
            errors.append(f"page {page}: the text starts at {left:.1f} mm, expected {band + GAP} mm")
for page, left in sorted(UNFRAMED.items()):
    found = words(page)
    if page in SURROUND and share(page, 100, 40, 150, 70) < 0.1:
        errors.append(f"page {page}: the pattern does not fill the page")
    if page in SURROUND and (share(page, 100, 40, 150, 70) > 0.75) != (page in OWN_SURROUND):
        errors.append(f"page {page}: not the pattern of its frame")
    if page != 12 and not any(w[4] == "First" and w[1] < 5 for w in found):
        errors.append(f"page {page}: the headline is not at the top of the paper")
    title = [w for w in found if w[4] in ("Unframed", "Frame")]
    if left and (not title or abs(title[0][0] - left) > 0.6):
        errors.append(f"page {page}: the title starts at {title[0][0] if title else None}, expected {left} mm")


def warnings(path):
    """The log's beamer-floral warnings, unwrapped."""
    text = path.read_text(errors="replace").replace("\n(beamer-floral)", "")
    return [re.sub(r"\s+", " ", w) for w in re.findall(r"Package beamer-floral Warning:(.{0,200})", text.replace("\n", ""))]


if found := warnings(log):
    errors.append(f"{log.name}: unexpected warnings {found}")
found = warnings(stock)
for want in ("The headline lies in the band", "The footline lies in the band",
             "margin of frame 2 leaves room for a band of",
             "the band of frame 3 is 5.0 mm, under the 6 mm flora takes; it is not drawn"):
    if not any(want in w for w in found):
        errors.append(f"{stock.name}: no warning '{want}' in {found}")
if any(f"of frame {n} " in w for w in found for n in (1, 4)):
    errors.append(f"{stock.name}: a warning for frame 1 or 4, whose bands are drawn: {found}")
stock_pages = render(stock.with_suffix(".pdf"))
for side, strip in (("left", (0, 30, 12, 60)), ("right", (W - 12, 30, W, 60))):
    if share(1, *strip, rendered=stock_pages) < 0.2:
        errors.append(f"{stock.stem}.pdf: no band on the {side} side")
if share(1, 0, 0, W, 2, 100, stock_pages) < 0.95:
    errors.append(f"{stock.stem}.pdf: the headline does not start at the paper's top")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"the page frame holds on {len(FRAMED)} framed pages, and {len(UNFRAMED)} others have their own layout")
