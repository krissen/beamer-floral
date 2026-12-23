# Performance

Build times and file sizes for beamer-floral, with the method that produced
them and the commands to repeat each table. The [user guides](../user/) link
here for the figures.

Flora is detailed artwork, so a deck with flora is slower to build and far
larger than plain Beamer. Three things bring that down: `reuse` (one drawing
per page class), a `pattern` (small vector pages), and `growth=off` (no
per-stage drawings). The tables below show by how much.

## Method

All figures were measured with TeX Live 2025 and tikz-flora `60a153d`, the engine pin of the theme at the time, with two exceptions. The `reuse` columns of the adaptive and `reuse` tables were measured again with tikz-flora `39cfd26` (measured on `5c6a5a3`, whose tree it shares), the pin with which each reused page carries its own running-head mark, painted over the shared drawing. The pattern column was measured again with `4f00ddb`, which sizes a pattern's cells to its field. The machine was shared, so times carry some noise; file sizes do not depend on load.

**Warm and cold.** A cold build starts from an empty output directory. A warm
build is a second full `latexmk` compile of the unchanged document with the
flora caches kept: everything but `<job>-flora/` and `<job>.floral-cache` is
deleted first, so every pass runs again with the cache from the first compile
in place. Adaptive frames are read back from the cache as well, which is why
a warm adaptive build is much closer to a warm `reuse` build than a cold one.

**Benchmark documents.**

- `test/reuse-benchmark.tex` for the build-time tables: 16:9, floral theme,
  with a chosen number of frames and overlays per frame, and optionally a
  section page every few frames. The four decks below are 10 frames of two
  overlays (21 pages), 40 frames of one overlay (41 pages), 30 frames of
  three overlays (91 pages) and the same with 6 section pages (97 pages).
  The pattern decks use `PATTERN=asanoha` and no `reuse`.
- `test/size-benchmark.tex` for the file-size table: a title page and ten
  frames of two overlays, 21 PDF pages, with identical content in each
  variant. Timed variants use the defaults of 8 seconds and 20 fps, and
  raster samples are 144 dpi.

**Each figure is a range** over two passes of the builds, three for the pattern column. The 1-minute load average at the start of the builds was 3.3-26.7 (4.9-14.5 for the remeasured `reuse` columns, 5.3-11.2 for the pattern column), even with the other heavy jobs paused. Pattern passes that started under a load above 50 were discarded.

## Build times: adaptive and `reuse`

Flora normally adapts to each frame; `reuse` draws one picture per page class
(see [Reusing one drawing](../user/reuse.md)). Each cell is
the build time and the PDF size.

Warm builds:

| Deck | Adaptive | `reuse=content` | `reuse=all` |
|---|---:|---:|---:|
| Title and 10 frames of two overlays, 21 pages | 3.8-4.4 s, 21.5 MB | | 3.8-4.6 s, 3.4 MB |
| Title and 40 one-overlay frames, 41 pages | 4.6-5.2 s, 62.0 MB | 4.3-4.7 s, 8.6 MB | 4.3-4.7 s, 3.4 MB |
| Title and 30 frames of three overlays, 91 pages | 5.9-6.2 s, 48.8 MB | | 5.7-6.3 s, 3.4 MB |
| As above with 6 section pages, 97 pages | 23.2-25.7 s, 57.0 MB | 12.4-15.6 s, 16.7 MB | 12.5-14.8 s, 4.7 MB |

Cold builds, adaptive against `reuse=all`:

| Deck | Adaptive | `reuse=all` |
|---|---:|---:|
| 21 pages | 14.3-16.2 s | 5.7-6.1 s |
| 41 pages | 36.6-42.3 s | 5.9-6.4 s |
| 91 pages | 33.4-36.5 s | 7.2-8.2 s |
| 97 pages | 76.1-89.9 s | 14.9-17.3 s |

Baselines: Beamer without floral takes 3.3-3.4 s on the 21-page deck, and the
97-page deck takes 12.4-13.8 s with flora off.

## Build times: flora and patterns

A pattern page is a small vector drawing, so the file stays small without
`reuse` (see [Patterns](../user/patterns.md)). Cold builds, with the PDF
size:

| Deck | Flora | `pattern=asanoha` |
|---|---:|---:|
| Title and 10 frames of two overlays, 21 pages | 14.3-16.2 s, 21.5 MB | 5.7-8.0 s, 0.38 MB |
| Title and 40 one-overlay frames, 41 pages | 36.6-42.3 s, 62.0 MB | 8.9-13.5 s, 1.46 MB |
| Title and 30 frames of three overlays, 6 section pages, 97 pages | 76.1-89.9 s, 57.0 MB | 36.5-46.7 s, 1.39 MB |

The engine sizes a pattern's cells to the field they stand in, so a slide holds more and smaller cells than it did up to the pin `39cfd26`: about twice the strokes on a page of the 21-page deck. Built in turn with that pin, under the same load, the three pattern decks took 4.8-5.9 s, 6.3-8.7 s and 28.2-34.6 s cold, and their files were about half the size. Warm builds took about as long with either pin. A `scale` above 1 gives larger and fewer cells.

## File size

Overlays of a static frame share one copy of the flora; growing flora needs a
separate drawing for each stage. The document is the 21-page one described
under Method.

| Variant | PDF size |
|---|---:|
| Beamer without floral | 0.05 MB |
| `growth=off` | 21.5 MB |
| `growth=overlays` | 47.5 MB |
| `growth=timed`, vector | 89.4 MB |
| `growth=timed`, raster | 113.4 MB |

Your own figures will depend on the density, layout and number of pages. A
raster build also keeps its sample cache on disk, 109 MB for this document.
Share a talk with `\florasetup{growth=off}` if size matters more than the
animation.

### Embedded GIF playback

`\usepackage[gif]{beamer-floral-animation}` embeds each interval's GIF in the
PDF (see [GIF playback](../user/growth.md#gif-playback-for-viewers-without-javascript)).
A single title page with `growth=timed` at the defaults of 8 seconds and
20 fps, `seed=3`, the default density and 144 dpi samples, built with
tikz-flora `39cfd26`:

| Measure | Value |
|---|---:|
| Samples | 161 |
| The interval's GIF | 9.8 MB |
| PDF size | 9.6 MB, about 1.2 MB per second |
| Cold build | 4 min 0 s, on a shared machine under load |

The size depends on the composition. The build is
`python3 tools/build_animation.py --engine <tikz-flora> --outdir <dir> <deck>.tex`
and `python3 tools/check_gif_pdf.py <dir>/<deck>.pdf --pages 1 --mode embedded`
passed on the result.

## Repeating the measurements

The tools write under `build/`, which is not tracked. All of them need a
tikz-flora tree: a checkout, or a frozen copy of one revision. Measure against
a frozen copy when comparing runs, so that a change in the engine cannot
shift the figures:

```sh
mkdir -p build/engine-60a153d
git -C <tikz-flora> archive 60a153d | tar -x -C build/engine-60a153d
git -C <tikz-flora> rev-parse 60a153d > build/engine-60a153d/engine-commit.txt
```

`tools/measure_sizes.py` and `tools/measure_raster_build.py` record the engine
revision in their `results.json`. Both read `engine-commit.txt` first, since
the copy has no `.git` of its own. Without it, `measure_sizes.py` asks git
for the engine's `HEAD`, which fails on a copy without `.git`, and
`measure_raster_build.py` falls back to git, then to the directory name with a
warning. `tools/measure_reuse.py` takes the engine from `TIKZFLORA` but does
not record its revision: note the revision yourself, for instance in the
label or the name of the engine directory.

### Build times

`tools/measure_reuse.py` builds one deck cold and then warm. It takes a label,
a variant and the number of frames and overlays per frame; the engine and the
other settings go in environment variables. One command runs one config, so a
table is a series of commands:

```sh
export TIKZFLORA=$PWD/build/engine-60a153d

python3 tools/measure_reuse.py p-21-adaptive adaptive 10 2             # adaptive, 21 pages
REUSE=all python3 tools/measure_reuse.py p-21-all adaptive 10 2        # reuse=all
REUSE=content python3 tools/measure_reuse.py p-41-content adaptive 40 1
S=5 python3 tools/measure_reuse.py p-97-adaptive adaptive 30 3         # a section page every 5 frames
PATTERN=asanoha python3 tools/measure_reuse.py p-21-pattern adaptive 10 2
python3 tools/measure_reuse.py p-21-none none 10 2                     # Beamer without floral
S=5 python3 tools/measure_reuse.py p-97-off off 30 3                   # flora off, 97 pages
```

`REUSE` sets the `reuse` value, `PATTERN` a pattern, and `S` puts a section
page every S frames. The 21-, 41-, 91- and 97-page decks are `10 2`, `40 1`,
`30 3` and `30 3` with `S=5`. Each build waits until the 1-minute load average
is below `--max-load` (default 4, for at most `--wait` seconds) and records
the load before and after. Peak memory comes from `/usr/bin/time -l`, so the
tool needs macOS. Rows are appended to `build/reuse-benchmark/results.jsonl`
and printed as JSON; compare passes by running a config twice under different
labels.

To compare two engine pins, export the theme at each pin with `git archive` as well, since the theme refuses an engine older than its pin, and run the tool from each export with `TIKZFLORA` set to its engine. Alternate the two sides deck by deck, so that both meet the same load, and compare the `user` field (CPU time) beside `wall`: it varies less with the load.

### File sizes

`tools/measure_sizes.py` builds `test/size-benchmark.tex` in each variant
(`none`, `static`, `overlays`, `vector`, `raster`) and prints the page count,
size and build time. `--variant` measures only the named variants and may be
repeated, which gives one config per command. The tool rewrites `results.json`
in its `--outdir` on every run, so a per-variant run needs its own `--outdir`
or the earlier rows are lost. Use one of these two alternatives, not both,
since together they build every variant twice.

All variants in one run, into the default `--outdir`:

```sh
python3 tools/measure_sizes.py --engine build/engine-60a153d
```

Or one variant per run, each with its own `--outdir` (the 60a153d figures were
measured this way):

```sh
for v in none static overlays vector raster; do
  python3 tools/measure_sizes.py --engine build/engine-60a153d \
    --variant $v --outdir build/size-60a153d/$v
done
```

The `growth=off` row of the table is the `static` variant. Without `--outdir`, results go to
`build/size-benchmark/results.json`, with the commit, the engine revision and
the TeX version. The raster variant builds through `tools/build_animation.py`
and, with the vector variant, is the slowest: both timed variants took about
10-12 minutes on the loaded machine of these runs (605 s and 715 s), raster
somewhat longer. That is not a typical figure.

### Raster builds

`tools/measure_raster_build.py` measures cold and warm raster builds with the
time of each step, peak memory and peak disk. It takes a frozen engine and
must not be pointed at a checkout under development:

```sh
python3 tools/measure_raster_build.py --engine build/engine-60a153d --fixture slides
```

The `slides` fixture is the document of the file-size table built with the
raster backend; `--fixture title` measures a single dense title page, and
`--source` measures a document of your own. `--dpi` (default 144) and
`--jobs` (default 2, concurrent raster jobs) set the sample resolution and
parallelism. Results go to `build/raster-measurements/results.json`, written
after every build. Its disk figure is the peak size of the whole output tree
in MiB, which is not the same as the 109 MB sample cache above.

### Export memory

`tools/measure_export.py` runs only the worker that writes one PDF per raster sample, and compares variants of it: garbage-collector settings, a full collect before every Nth sample, the engine's Form deflate cache switched off, or another engine tree. It takes the `.floral-animation-manifest` of an earlier raster build:

```sh
python3 tools/measure_export.py <outdir>/<deck>.floral-animation-manifest --engine build/engine-60a153d \
  --variant default --variant stepmul=200 --variant nocache --variant trial@build/engine-trial:default
```

Each row gives the median and range of five interleaved runs. Read the peak footprint rather than RSS on macOS: RSS leaves out compressed and swapped pages and is too low when memory is short. Read CPU seconds rather than wall time on a loaded machine. `--steps 40` shortens the run, which `nocache` needs, and `vmmap=N` saves the allocator's own summary after sample N. `default` is the worker as it is. `pause=N` and `stepmul=N` replace the worker's own setting.

The worker sets Lua's collector to `stepmul=1000`. On the dense title (161 samples, tikz-flora `4f00ddb`, macOS, 2026-12-24) that lowered the median peak footprint from 672 MiB with texlua's default of 200 (`--variant stepmul=200`) to 355 MiB, with the same CPU time within the spread.
