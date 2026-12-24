"""Measure peak memory and CPU time of the raster export worker per variant.

Runs tools/render_animation.lua unchanged under tools/probe_export.lua, so
garbage-collector settings and the engine's Form deflate cache can be varied
without editing either. A variant is a comma list: default, nocache, pause=N,
stepmul=N, collect=N, vmmap=N; prefix it with LABEL@DIR: for another engine tree.
default is the worker as it is, with its own stepmul=1000; pause and stepmul
replace the worker's setting, and stepmul=200 is texlua's own default.
The manifest is the .floral-animation-manifest of an earlier raster build.

Peak footprint (macOS) counts compressed and swapped pages; RSS does not, and
reads low on a machine short of memory. Compare CPU seconds under load, not wall.
Variants are interleaved. Logs and results.json go to --outdir.
"""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import statistics

from measure_raster_build import RSS_PATTERN, RSS_UNIT, TIME_COMMAND
from run_group import run_group

ROOT = Path(__file__).resolve().parents[1]
MIB = 2**20
TIMES = r"([\d.,]+) real\s+([\d.,]+) user\s+([\d.,]+) sys"


def parse_variant(text, engine):
    """Return label, engine and probe options of a --variant argument."""
    label = text
    if "@" in text:
        label, rest = text.split("@", 1)
        path, _, text = rest.rpartition(":")
        engine = Path(path)
    return label, engine.resolve(), text


def parse_time(text):
    """Read BSD or GNU time output; the locale may use a decimal comma."""
    match = re.search(TIMES, text)
    if match:
        wall, user, system = (float(value.replace(",", ".")) for value in match.groups())
    else:
        wall = None
        user, system = (float(re.search(rf"{name} time \(seconds\): ([\d.]+)", text)[1])
                        for name in ("User", "System"))
    rss = re.search(RSS_PATTERN, text)
    footprint = re.search(r"(\d+)\s+peak memory footprint", text)
    return {"wall": wall, "cpu": round(user + system, 2),
            "rss_mib": round(int(rss[1]) * RSS_UNIT / MIB, 1),
            "footprint_mib": round(int(footprint[1]) / MIB, 1) if footprint else None}


def run(name, engine, options, manifest, args):
    work = args.outdir / "work"
    shutil.rmtree(work, ignore_errors=True)
    (work / "cache").mkdir(parents=True)
    (work / "scratch").mkdir()
    report, log = args.outdir / f"{name}.time", args.outdir / f"{name}.tsv"
    load = os.getloadavg()[0]
    # The time command wraps texlua itself: the footprint covers its direct child only.
    # Its output is kept: texlua writes Lua errors to stdout.
    run_group([*TIME_COMMAND, "-o", str(report), "texlua", str(ROOT / "tools/probe_export.lua"),
               str(ROOT / "tools/render_animation.lua"), options, str(log), str(engine / "lua"),
               str(manifest), str(work / "cache"), str(work / "scratch"), "144"],
              timeout=args.timeout).check_returncode()
    rows = [line.split("\t") for line in log.read_text().splitlines()[1:]]
    shutil.rmtree(work)
    return {**parse_time(report.read_text()), "heap_mib": max(float(row[2]) for row in rows),
            "samples": len(rows), "load": round(load, 1)}


def spread(runs, key):
    values = [entry[key] for entry in runs if entry[key] is not None]
    return f"{statistics.median(values):.0f} ({min(values):.0f}-{max(values):.0f})" if values else "n/a"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--engine", type=Path, required=True, help="frozen tikz-flora tree")
    parser.add_argument("--variant", action="append", help="may be repeated; default: default")
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--steps", type=int, help="samples per interval, to shorten a run")
    parser.add_argument("--timeout", type=int, default=1200, help="seconds per run")
    parser.add_argument("--outdir", type=Path, default=ROOT / "build/export-measurements")
    args = parser.parse_args()
    args.outdir = args.outdir.resolve()
    args.outdir.mkdir(parents=True, exist_ok=True)
    text = args.manifest.read_text()
    if args.steps:
        text = re.sub(r"\bsteps = \d+", f"steps = {args.steps}", text)
    manifest = args.outdir / "manifest"
    manifest.write_text(text)
    variants = [parse_variant(item, args.engine) for item in args.variant or ["default"]]
    results = {label: [] for label, _, _ in variants}
    for number in range(1, args.runs + 1):
        for label, engine, options in variants:
            results[label].append(run(f"{label}-{number}", engine, options, manifest, args))
            (args.outdir / "results.json").write_text(json.dumps(results, indent=2) + "\n")
            print(label, number, results[label][-1], flush=True)
    print(f"\n{'variant':20}{'footprint MiB':>20}{'RSS MiB':>20}{'Lua heap MiB':>20}{'CPU s':>16}")
    for label, runs in results.items():
        print(f"{label:20}{spread(runs, 'footprint_mib'):>20}{spread(runs, 'rss_mib'):>20}"
              f"{spread(runs, 'heap_mib'):>20}{spread(runs, 'cpu'):>16}")


if __name__ == "__main__":
    main()
