# ride-static

Static site for [ride.i-d-e.de](https://ride.i-d-e.de) (RIDE — Reviews in Digital Editions, published by IDE) built from the TEI corpus.

## Pipeline

TEI XML (`../ride/issues/`) → Python/Jinja → static HTML, JSON, feeds, OAI-PMH, deployed via GitHub Actions. Published TEI XML and PDF downloads link directly to `i-d-e/ride`.

## Hard rules

- **TDD with real-corpus drive.** Every script and parser module ships with pytest coverage. **Integration tests use the real corpus** under `issues/{N}/reviews/` — parse a real review and assert the resulting domain shape, rather than constructing `Review`/`Section`/`Block` instances directly from synthetic dataclass values. Synthetic-from-dataclass construction is technical debt: it locks tests to the model contract while bypassing the parser, hiding parser regressions. **Pure-function unit tests** (regex, classifier, formatter) may use synthetic inputs because the function signature is the only data form richer than that — document this in the test docstring. **Edge cases that genuinely do not exist in the corpus** (truly unparseable URLs, future-proofing branches) keep a synthetic fixture but the docstring names the case as an explicit exception. Real-corpus tests skip cleanly when the corpus is absent so the unit suite runs on a partial checkout.
- **`knowledge/` is a clean Obsidian-style vault — Markdown plus referenced image attachments.** Generated JSON belongs in `inventory/`. Cross-references inside the vault use `[[wikilink]]` notation. Hand-written filenames are lowercase. Image attachments (e.g. `image-<name>.png`) live next to the Markdown that references them, the conventional Obsidian-vault layout. Diagrams that can be expressed as text use Mermaid fenced blocks rather than binary images, so they stay diffable and render in Obsidian and on GitHub. Hand-written docs do not hardcode **measured** quantities (corpus counts, occurrence totals, line counts) — those live in the generated `data.md`/`schema.md` or in `inventory/`, and hand-written docs link to them. Only **deliberate** numbers (design tokens, thresholds, requirement IDs) appear as literals, because they change only by decision.
- **`inventory/` is gitignored** (visible, no leading dot). Always regeneratable from scripts.
- **Anomalies are explicit.** Known data quirks (no `<back>`, `<num value="3">`, `<list rend="numbered">`, etc. — see `knowledge/data.md`) become named branches in the parser. Unknown ones must raise.
- **Journal at the end of every session.** Append a new dated entry to `knowledge/journal.md` (top of the entries section, five fixed fields) before closing a working session. Format documented at the top of `knowledge/journal.md`. The journal complements memory and git: it captures *why* and *next-step*, not just *what changed*.

## Layout

```
ride-static/
  scripts/                Stage 0 / Stage 1 — discovery and knowledge generation
    _tei.py               shared TEI helpers (namespace constants, localname, normalize)
    inventory.py, structure.py, sections.py, odd_extract.py    (corpus inventory)
    ids.py, refs.py, taxonomy.py                                (content audits)
    p5_fetch.py, cross_reference.py                             (spec join)
    render_data.py, render_schema.py                            (Markdown render)
  src/                    Stage 2+ — parser, model, render
    model/                domain types (Review, Person, Editor, …)
    parser/               TEI → domain
    render/, build.py     html, factsheet, aggregations, explore, oai, build CLI
                          (refs resolution and asset rewriting live in parser/, not here)
  templates/html/         Jinja templates (incl. explore.html for /data/explore/)
  static/                 css/, js/ (incl. js/vendor/ for bundled libs), images/
  config/                 navigation.yaml, legacy-findings.json, legacy-urls.json
  pages/                  editorial pages as TEI (editorial, team, imprint, …); profile schema/ride-pages.rng
  content/                editorial Markdown: home widgets, Markdown fallback (about, data charts/questionnaires), factsheet-help/ criteria definitions
  issues/{N}/             TEI corpus, grouped per issue
    metadata.yaml         editorially curated issue metadata (DOI, editors, …)
    reviews/*-tei.xml     legacy TEI review files
    reviews/{slug}/       review bundle with review.xml and pictures/
  schema/                 ride.odd + ride.rng (reviews) + ride-pages.rng (editorial pages)
  inventory/              Generated JSON artifacts — gitignored
    _cache/               Cached upstream downloads (e.g. p5subset.xml)
  knowledge/              Obsidian-style vault, .md only, wikilinks for cross-refs
    INDEX.md              vault index — document matrix, reading paths, glossary
    data.md               corpus structure reference (generated)
    schema.md             ride.odd reference (generated)
    architecture.md       design intent — data flow, domain model (hand-written)
    pipeline.md           build & deploy plan with 15-phase plan (hand-written)
    specification.md      product requirements, user stories, fixed design decisions
    interface.md          visual & interaction design, layout, typography, a11y
    exploration.md        proposal + plan for the interactive explore and story views (status partial)
    redirects-feeds.md    legacy-URL redirects and syndication-feed rationale (hand-written)
    workflow.md           target publication workflow + legacy-stack replacement inventory (hand-written)
    journal.md            session-by-session narrative
  docs/
    extending.md          how to add a new TEI element or render variant
    url-scheme.md         versioned URL contract
    upstream-workflows/   copy-ready dispatch senders for ride and ride-editors
  tests/                  pytest, run from repo root
  site/                   build output, gitignored
  README.md               short orientation for new visitors
  CONTRIBUTING.md         setup, conventions, hard rules
  CLAUDE.md               this file
```

The knowledge vault groups by purpose:

| Group | Files | Source |
|---|---|---|
| Corpus reference | `data.md`, `schema.md` | generated by `scripts/render_*.py` from `inventory/*.json` |
| Design intent | `architecture.md`, `pipeline.md`, `redirects-feeds.md`, `workflow.md` | hand-written |
| Product specification | `specification.md`, `interface.md`, `exploration.md` | hand-written |

Cross-references inside `knowledge/` use **Obsidian wikilinks** (`[[filename]]` or `[[filename#anchor]]`). The vault is not opened in Obsidian as the daily editor, but the link syntax keeps it portable and lets the docs form a navigable web rather than isolated files.

Generated docs (`data.md`, `schema.md`) must not be edited by hand — changes go into `scripts/render_data.py` / `render_schema.py`. Hand-written docs are the only place where wikilinks may be added directly.

Published TEI reviews, PDFs, and per-issue pictures live in the sibling `i-d-e/ride` repo (`../ride/issues/issue{NN}/{slug}/`, overridable via `RIDE_ROOT`):

- `../ride/issues/issue{NN}/{slug}/{slug}-tei.xml`, `{slug}.pdf`, `pictures/` — published reviews, PDFs, and figures; corpus size is a measured quantity, see `knowledge/data.md`
- `issues/{N}/metadata.yaml` — per-issue editorial metadata (DOI, editors, contribution order, …)
- `schema/ride.odd` — RIDE-specific TEI ODD
- `schema/ride.rng` — compiled RelaxNG used by `src/validate.py`
- `pages/*.xml` — editorial pages as TEI (the non-review RIDE pages), profile `schema/ride-pages.rng`

Path lookups go through `src/_corpus.py` (`iter_tei_files`, `find_tei`, `ride_tei_url`, `ride_pdf_url`, `CORPUS_ROOT`, `RIDE_ROOT`, `SCHEMA_ODD`, …). Published TEI XML and PDF downloads link directly to `i-d-e/ride`; figures are copied into `site/` during the build. Local draft review bundles remain under `issues/{N}/reviews/{slug}/review.xml`.

## Stage 0/1 outputs

Each script in `scripts/` exposes `run(...)` for testing plus a thin `main()` that writes to `inventory/` (or `knowledge/` for renderers, `static/` for the wordcloud maintenance script):

| Script | Output | Purpose |
|---|---|---|
| `inventory.py` | `elements.json`, `attributes.json` | element/attribute usage, value distributions, presence ratios |
| `odd_extract.py` | `odd-summary.json` | modules, elementSpec customisations, Schematron rules |
| `structure.py` | `structure.json` | per-element children, child sequences, ancestor paths |
| `sections.py` | `sections.json` | `<div type>` + `<head>`-tree per review |
| `p5_fetch.py` | `tei-spec.json` | TEI P5 spec slice for elements actually used (cached at `inventory/_cache/p5subset.xml`) |
| `cross_reference.py` | `cross-reference.json` | empirical × P5 × ODD diff |
| `ids.py` | `ids.json` | per-file `xml:id` audit (parse errors, format violations against Schematron patterns) |
| `refs.py` | `refs.json` | classifies `<ref @target>` as internal / external_url / other; flags dangling internal anchors and bucket them by prefix |
| `taxonomy.py` | `taxonomy.json` | RIDE criteria taxonomies grouped by `@xml:base`, plus per-review category answers (`@value` 0/1) |
| `render_data.py` | `knowledge/data.md` | structure-and-knowledge reference for code that walks the corpus |
| `render_schema.py` | `knowledge/schema.md` | RIDE-specific schema reference, including ODD-vs-corpus diffs |
| `parity.py` (with `parity_fetch.py`) | `inventory/parity/report.json`, `summary.md`; with `--write-legacy-urls` the committed `config/legacy-urls.json` | parity check against the live ride.i-d-e.de, cached under `inventory/_cache/parity/` (see `knowledge/parity.md`) |
| `wordclouds.py` | bundle output under `site/static/images/wordclouds/{id}.png`; legacy CLI output under `static/images/wordclouds/{id}.png` | deterministic wordcloud thumbnail with fixed seed |

Run any: `uv run python scripts/<name>.py`. Run tests: `uv run python -m pytest tests/`. Install or synchronize dependencies with `uv sync --locked`; `pyproject.toml` and `uv.lock` are the dependency contract.

## Conventions

- Structuring attributes (`@type`, `@subtype`, `@role`, `@cert`, `@n`) get **complete** value lists in `elements.json` (no top-N truncation), flagged via `values_complete: true`.
- All extractor scripts use the same path-resolution pattern: `REPO_ROOT = Path(__file__).resolve().parent.parent`.
- Shared TEI helpers (namespace constants, `localname`, `normalize`) live in `scripts/_tei.py` — do not redefine them per script.
- Stage 2 parser uses lxml's namespace-prefixed `find()` and has its own helpers in `src/parser/common.py` (different paradigm from the iter-based scripts).
- Output JSON: `indent=2`, `ensure_ascii=False`.
- Domain types are immutable (`@dataclass(frozen=True)`), sequences typed as `tuple[...]` for hashability.
