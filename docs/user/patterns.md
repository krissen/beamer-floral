# Patterns

**Experimental.** Patterns are new in this package. Their appearance, keys
and values may change in a later version.

The engine can fill a page with a geometric pattern instead of flora. The
keys go in `\florasetup` or `\florathisframe`, like any other setting:

```tex
\florasetup{pattern=asanoha, edge=fade, hero=rosette}
\florathisframe{pattern=seigaiha, outer=margin, scale=1.5}   % this frame only
\florathisframe{pattern=none}                                % flora on this frame
```

![A frame with the asanoha pattern and a rosette](../img/patterns.png)

The catalogue of patterns and groups, and what each key does in each pattern, is in the [engine's README](https://github.com/krissen/tikz-flora/blob/beamer-floral/README.md#patterns) and is not repeated here. Without a `pattern` key the flora is unchanged.

## Keys

The pattern and its place:

| Key | Values | Effect |
|---|---|---|
| `pattern` | a pattern or group, `{name=weight, ...}`, or `none` | which pattern fills the page |
| `edge` | `dissolve` (default), `cell`, `fade`, `border`, `guilloche`; `rows` in a perimeter band | how the pattern meets the text |
| `outer` | `bleed` (default), `margin` | how it meets the paper's edge |
| `scale` | `0.25`–`4` | the cell size, as a factor of the size chosen for the field |
| `hero` | `none` (default), `rosette`, `phyllotaxis`, `rose`, `guilloche`, `turned_circles`, `circle_disc`, `cosmatesque` | one large motif in a top corner |

How it is drawn:

| Key | Values | Effect |
|---|---|---|
| `finish` | `filled` (default), `lines`, `lacquer` | filled cells, line work alone, or thin gold lines on a panel of the ground (`sikku_kolam` and `asanoha`) |
| `bands` | `auto` (default), `strap`, `line` | broad bands with a light core, or thin lines |
| `bandwidth` | `0.25`–`4` | the width of bands and lines, as a factor |
| `ground` | `auto` (default), `off`, `panel`, `motif`, `round`, `cells` | the surface under the cells, for the patterns that have one |
| `ends` | `auto` (default), `closed`, `bleed`, `whole`, `cut` | how lines end at the field's edge (`sikku_kolam`, `celtic_knot`, `truchet`) |
| `panels` | `auto` (default), `on`, `off` | `sikku_kolam` in symmetric panels or as one free drawing |
| `starfill` | `auto` (default), `whole`, `split` | the star of `khatam` in one colour or two |
| `gapfill` | `auto` (default), `field`, `paper` | what lies between the stars of `khatam` and `hexagram_lattice` |
| `alternate` | `auto` (default), `off`, `rows`, `three` | whether the stars of `hexagram_lattice` take turns in colour |
| `joint` | `auto` (default), `gap`, `flush`, `frame` | how the hexagons of `cosmatesque` meet |
| `cellcolour` | `auto` (default), `varied`, `single` | the colours of the smallest hexagons of `cosmatesque` |

## Colours

A pattern is painted in six roles: `band`, `core`, `fielda`, `fieldb`, `ground` and `accent`. Every `colourway` sets them all, and `patternpalette` changes single roles after it:

```tex
\florasetup{pattern=sikku_kolam, colourway=tsuki-mi}
\florathisframe{patternpalette={band=green, accent=gold}}
```

A role takes an ink group, one ink by name, `paper` or `gold`, and `ground` also `none`. `saturation` (0 to 1, default 0.5) sets how much colour the fields keep, and `lighten` (0 to 1, default 0) moves them toward the paper. The colourways `tsuki-mi` and `usu-zumi` are made for patterns.

## Small touches

All are off unless set, and the places follow the page's `seed`:

| Key | Values | Effect |
|---|---|---|
| `glint` | `off`, `on`, `core`, `cells`, `knobs` | where gold lies in the field |
| `herogilding` | `off`, `on` | the hero's lines in gold |
| `deviant` | `off`, `on`, `2`, `3`, `4` | that many cells turned and in another colour |
| `stray` | `off`, `on` | one cell come loose from the field's edge |

Not every pattern has a place for every touch. Such a page is painted as without the key, and the log says why.

## With the rest of the theme

Pattern pages are small vector drawings, so the file stays small without
`reuse`. Measured build times and PDF sizes, flora against pattern, are in
[performance](../dev/performance.md#build-times-flora-and-patterns).

- `growth=overlays` and `growth=timed` grow the pattern through the same
  progression as flora, with `hero` growing ring by ring from its centre.
  Cached raster playback keys on every pattern setting, so changing one
  rebuilds the samples.
- Pattern frames keep their own drawing under `reuse`. A reused drawing keeps
  the whole text block clear, which leaves a pattern almost nothing to fill,
  and a pattern is small and quick to draw without it (see
  [the measurements](../dev/performance.md#build-times-flora-and-patterns)). A
  frame with `\florathisframe{pattern=none}` is a flora frame and is reused
  as usual.
