"""Compare the pages of documents built with two revisions of the engine.

Each document is built from an empty directory with each engine, under the
same clock, and compared twice: the PDF's bytes after qpdf has normalized it
(object streams unpacked, a fixed ID), and every page's pixels. Use it before
the engine pin moves. Both engines should be frozen copies:

    git -C <tikz-flora> archive <rev> | tar -x -C build/engine-<rev>
    python3 tools/compare_engines.py build/engine-OLD build/engine-NEW \\
        test/reuse.tex test/growth.tex

Prints one line per document and writes OUTDIR/results.json; the builds stay
in OUTDIR/<old|new>/<document>/. The exit code is 1 when a build fails, and
with --expect-same also when the bytes or a page differ. Needs latexmk, qpdf
and pdftoppm.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from run_group import run_group

ROOT = Path(__file__).resolve().parents[1]


def build(engine, document, directory, timeout):
    """Build document into directory; return the PDF, or None with the reason."""
    shutil.rmtree(directory, ignore_errors=True)
    directory.mkdir(parents=True)
    env = {**os.environ, "TIKZFLORA": str(engine), "SOURCE_DATE_EPOCH": "1700000000",
           "FORCE_SOURCE_DATE": "1"}
    command = ["latexmk", "-lualatex", "-interaction=nonstopmode", "-halt-on-error",
               f"-outdir={directory}", str(document)]
    try:
        with (directory / "build.txt").open("w") as output:
            result = run_group(command, cwd=ROOT, env=env, stdout=output,
                               stderr=subprocess.STDOUT, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, f"stopped after {timeout} s"
    pdf = directory / f"{document.stem}.pdf"
    if result.returncode or not pdf.is_file():
        return None, f"latexmk failed ({result.returncode}), see {directory / 'build.txt'}"
    # The engine is found through an environment variable; make sure that the
    # build did not fall back to another checkout.
    log = (directory / f"{document.stem}.log").read_text(errors="replace").replace("\n", "")
    if str(engine) not in log:
        return None, f"the log does not name {engine}; another engine was loaded"
    return pdf, None


def normalized(pdf):
    result = subprocess.run(["qpdf", "--qdf", "--static-id", "--object-streams=disable",
                             str(pdf), "-"], stdout=subprocess.PIPE, check=True)
    return hashlib.sha256(result.stdout).hexdigest()


def pages(pdf, dpi):
    """One digest per page of its rendered pixels."""
    with tempfile.TemporaryDirectory() as directory:
        subprocess.run(["pdftoppm", "-r", str(dpi), str(pdf), f"{directory}/p"], check=True)
        return [hashlib.sha256(path.read_bytes()).hexdigest()
                for path in sorted(Path(directory).glob("p-*.ppm"))]


def compare(old, new, dpi):
    before, after = pages(old, dpi), pages(new, dpi)
    shared = min(len(before), len(after))
    return {"pages": [len(before), len(after)],
            "same_bytes": normalized(old) == normalized(new),
            "changed_pages": [n + 1 for n in range(shared) if before[n] != after[n]]
            + list(range(shared + 1, max(len(before), len(after)) + 1))}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("old", type=Path)
    parser.add_argument("new", type=Path)
    parser.add_argument("documents", type=Path, nargs="+")
    parser.add_argument("--outdir", type=Path, default=ROOT / "build/compare-engines")
    parser.add_argument("--dpi", type=int, default=100)
    parser.add_argument("--timeout", type=int, default=1800, help="seconds per build")
    parser.add_argument("--expect-same", action="store_true")
    args = parser.parse_args()
    engines = {"old": args.old.resolve(), "new": args.new.resolve()}
    for engine in engines.values():
        if not (engine / "lua/flora/init.lua").is_file():
            parser.error(f"{engine} is not a tikz-flora tree")
    outdir = args.outdir.resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    rows, failed, changed = [], False, False
    for document in args.documents:
        document = document.resolve()
        row, built = {"document": str(document)}, {}
        for name, engine in engines.items():
            built[name], error = build(engine, document, outdir / name / document.stem, args.timeout)
            if error:
                row[f"{name}_error"] = error
        if all(built.values()):
            row.update(compare(built["old"], built["new"], args.dpi))
            differs = bool(row["changed_pages"])
            verdict = (f"pages {row['pages'][0]}/{row['pages'][1]}, "
                       + ("same bytes" if row["same_bytes"] else "bytes differ") + ", "
                       + (f"changed pages {row['changed_pages']}" if differs else "same pixels"))
            changed = changed or differs or not row["same_bytes"]
        else:
            failed = True
            verdict = "; ".join(f"{k}: {v}" for k, v in row.items() if k.endswith("_error"))
        rows.append(row)
        print(f"{document.name}: {verdict}", flush=True)
        (outdir / "results.json").write_text(json.dumps(
            {"old": str(engines["old"]), "new": str(engines["new"]), "dpi": args.dpi,
             "rows": rows}, indent=1) + "\n")
    return 1 if failed or (args.expect_same and changed) else 0


if __name__ == "__main__":
    sys.exit(main())
