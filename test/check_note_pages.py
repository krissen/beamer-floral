"""Note pages must leave the slides alone and carry no flora.

Usage: python3 test/check_note_pages.py

Builds test/note-pages.tex three times: without the notes, with them, and
with them and flora off. Every page of the first must appear, pixel for
pixel and in order, in the second; the pages between them are the note pages
and must be those of the third. TIKZFLORA, or TEXINPUTS and FLORA_LUA,
select the engine as for any build.
"""

import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV = dict(os.environ)
if ENV.get("TIKZFLORA"):
    ENV["TEXINPUTS"] = f"{ENV['TIKZFLORA']}/tex//:" + ENV.get("TEXINPUTS", "")
    ENV["FLORA_LUA"] = f"{ENV['TIKZFLORA']}/lua"


def pages(directory, name, defines):
    for _ in range(2):
        run = subprocess.run(["lualatex", "-interaction=nonstopmode", "-halt-on-error",
                              f"-jobname={name}", f"-output-directory={directory}",
                              defines + r"\input{test/note-pages.tex}"],
                             cwd=ROOT, env=ENV, stdout=subprocess.PIPE, text=True, errors="replace")
        if run.returncode:
            raise SystemExit(f"{name} does not compile:\n{run.stdout[-2000:]}")
    subprocess.check_call(["pdftoppm", "-r", "40", str(Path(directory) / f"{name}.pdf"),
                           str(Path(directory) / f"{name}-page")])
    return [p.read_bytes() for p in sorted(Path(directory).glob(f"{name}-page-*"))]


with tempfile.TemporaryDirectory() as directory:
    slides = pages(directory, "slides", r"\def\NONOTES{}")
    noted = pages(directory, "noted", "")
    bare = pages(directory, "bare", r"\def\NOFLORA{}")

matched, notes = 0, []
for number, page in enumerate(noted, 1):
    if matched < len(slides) and page == slides[matched]:
        matched += 1
    else:
        notes.append((number, page))
if matched < len(slides):
    raise SystemExit(f"slide {matched + 1} changes when the notes are shown")
if any(page in bare for page in slides):
    raise SystemExit("a slide has no flora")
if not notes:
    raise SystemExit("the deck has no note pages")
flora = [number for number, page in notes if page not in bare]
if flora:
    raise SystemExit(f"note pages differ from the ones without flora: {flora}")
print(f"{len(slides)} slides unchanged, {len(notes)} note pages without flora")
