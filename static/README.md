# static/ — client assets copied verbatim to site/

No build step, no bundler. The build copies this tree into `site/static/`.

## css/

One stylesheet, `ride.css`. Design is driven by a `--ride-*` custom-property
token system (layout widths, colour, type scale) declared at `:root`; component
hooks follow the BEM convention that also names the classes the templates emit.
No preprocessor. The visual and interaction spec is `knowledge/interface.md`.

## js/

Plain ES modules loaded directly by the templates; no transpilation. Each module
is small and self-contained.

| Module | Responsibility |
|---|---|
| `cite-copy.js` | copies BibTeX or CSL-JSON for the current review from embedded `<script>` data blocks |
| `copy-link.js` | paragraph-permalink affordance: copies the absolute paragraph URL on click |
| `clipboard.js` | shared clipboard helper used by `cite-copy` and `copy-link`; async Clipboard API with a `<textarea>`/`execCommand` fallback for non-secure contexts |
| `explore.js` | interactive corpus exploration for `/data/explore/`; renders the facet browser and issue timeline with D3 from an inline JSON island |
| `legacy-query.js` | resolves legacy WordPress `/?p=` shortlinks and forwards `/?s=` queries on the home page |
| `nav.js` | exclusive-open for the `<details>` nav dropdowns (open one closes the rest, outside click / Escape close all); additive over the native no-JS behaviour |
| `pagefind.js` | defers loading of the Pagefind UI bundle into the navbar search container |

`vendor/d3.v7.min.js` is vendored (no CDN); `explore.js` consumes D3 as the
global that the classic `<script>` exposes.

## images/

Site chrome (`logo-ide.png`), `legacy/` (preserved figure fallback for `ride.6.9`), plus `wordclouds/`, the per-review thumbnail images named `ride.{issue}.{n}.png` (one `.jpg`). `scripts/wordclouds.py` generates deterministic thumbnails with a fixed seed (automatically for local review bundles, or via CLI for published reviews until wordclouds move into `i-d-e/ride`). A missing wordcloud is not an error; the renderer falls back cleanly.
