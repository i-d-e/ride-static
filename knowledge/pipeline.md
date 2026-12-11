---
title: Pipeline
project:
  name: ride-static
  repository: https://github.com/i-d-e/ride-static
method:
  name: Promptotyping
  url: https://dhcraft.org/excellence/blog/Promptotyping
status: active
created: 2026-04-28
updated: 2026-12-11
version: 0.3
topics:
  - "[[Static Site Generation]]"
related:
  - "[[specification]]"
  - "[[architecture]]"
  - "[[interface]]"
  - "[[data]]"
  - "[[workflow]]"
---

# Pipeline

> Operational build, validation, and deployment reference. Hand-written and updated as the pipeline changes.
>
> Component coverage is anchored to [[specification]]. Architectural commitments live in [[architecture]], and open editorial decisions are tracked in [[workflow#Offene Redaktionsentscheidungen]].

## Local development

### Environment and review schema

`pyproject.toml` and `uv.lock` define the Python environment. `schema/ride.odd` is the editable review-schema source, and `schema/ride.rng` is its compiled Relax NG output:

```sh
uv sync --locked
uv run ruff check .
uv run python scripts/compile_schema.py --stylesheets ../tei-stylesheets
uv run python scripts/compile_schema.py --stylesheets ../tei-stylesheets --check
```

The schema compiler accepts TEI Stylesheets 7.60.0 and requires Java. CI checks out the pinned Stylesheets commit and fails when `schema/ride.odd` and `schema/ride.rng` diverge. Local draft review bundles use the current schema as a strict contract, while published historical reviews retain warnings for documented corpus drift.

### Discovery scripts

The discovery scripts form a small directed acyclic graph that refreshes `inventory/*.json` (gitignored) and the generated knowledge documents (`knowledge/data.md`, `knowledge/schema.md`) whenever the corpus or ODD changes:

```sh
# Tier 1: independent extractors (parallel-safe)
uv run python scripts/inventory.py        # elements.json, attributes.json
uv run python scripts/odd_extract.py      # odd-summary.json
uv run python scripts/structure.py        # structure.json
uv run python scripts/sections.py         # sections.json
uv run python scripts/ids.py              # ids.json (xml:id audit)
uv run python scripts/refs.py             # refs.json (link classification and dangling detection)
uv run python scripts/taxonomy.py         # taxonomy.json (criteria sets and per-review answers)

# Tier 2: requires elements.json and attributes.json
uv run python scripts/p5_fetch.py         # tei-spec.json (caches p5subset.xml in inventory/_cache/)

# Tier 3: requires elements.json, tei-spec.json, and odd-summary.json
uv run python scripts/cross_reference.py  # cross-reference.json

# Tier 4: Markdown renderers, require every JSON above
uv run python scripts/render_data.py      # knowledge/data.md
uv run python scripts/render_schema.py    # knowledge/schema.md
```

### Tests

```sh
uv run python -m pytest tests/
node --test tests/pagefind.test.cjs tests/oai-router.test.mjs tests/legacy-query.test.mjs
```

### Build the site

Published TEI reviews, PDFs, and per-issue pictures live in the sibling `i-d-e/ride` repository (`../ride/issues/issue{NN}/{slug}/`, overridable via `RIDE_ROOT`). Local `issues/` holds fallback `metadata.yaml` files and optional local draft review bundles (`issues/{N}/reviews/{slug}/review.xml`).

```sh
uv run python -m src.build                                                # parse ../ride/issues/ and render site/
uv run python -m src.build --output draft-site --include-drafts           # include local draft previews
uv run python -m src.build --base-url https://i-d-e.github.io/ride-static # set absolute deployment address
uv run python -m src.build --linkcheck                                    # probe external bibliography URLs (slow)
uv run python -m src.build --no-validate                                  # skip Relax NG and Schematron pre-flight
uv run python -m src.build --no-tei-editorials                            # fall back to legacy content/*.md editorials
uv run python -m src.build --reviews N                                    # parse only the first N reviews
uv run python -m src.build --matomo-url URL --matomo-site-id ID           # emit cookieless tracker snippet
```

Published review pages, factsheets, and MARCXML `856 $u` records link directly to `https://raw.githubusercontent.com/i-d-e/ride/master/issues/issue{NN}/{slug}/{slug}-tei.xml` and `{slug}.pdf`. `ride-static` does not generate PDFs, and browser printing uses `@media print` in `static/css/ride.css`. For local preview after a build, run `uv run python -m http.server -d site/`.

### Wordcloud thumbnails

Local review bundles generate their wordcloud thumbnail automatically during the build into `site/static/images/wordclouds/{review_id}.png` using a fixed seed. Published reviews read their committed thumbnails from `static/images/wordclouds/`. The CLI `uv run python scripts/wordclouds.py <tei-file>` regenerates committed thumbnails on demand.

## GitHub Actions workflow

A single workflow file `.github/workflows/build.yml` satisfies [[specification#N10 Single-Workflow-Build]]. It runs on pushes to `main` (code, templates, editorial TEI pages under `pages/**`, schema, local `issues/**`), on `workflow_dispatch`, and on `repository_dispatch` from the companion repositories. Pushes to `i-d-e/ride` fire `corpus-updated`, and pushes to `i-d-e/ride-editors` fire `editors-updated`. Sender templates live in `docs/upstream-workflows/`. Documentation-only edits under `knowledge/`, `docs/`, or `README.md` do not trigger a build, which `tests/test_workflow.py` verifies against repository paths.

```
1. Checkout ride-static (code, templates, schema, editorial TEI pages, local fallback metadata and drafts)
2. Checkout i-d-e/ride at sibling path ../ride (published TEI reviews, PDFs, and per-issue pictures)
3. Checkout pinned TEI Stylesheets commit (v7.60.0), set up uv with Python 3.11 and Java 17
4. Synchronize uv.lock, verify ODD/RNG synchronization, and run Ruff
5. Cache inventory/_cache/p5subset.xml and run pytest plus Node tests
6. Run discovery and render scripts (Tiers 1 to 4)
7. Build the public site into site/ with --base-url and --include-drafts
8. Run scripts/check_legacy.py against config/legacy-findings.json
9. Build draft-site/ with --include-drafts, index it with Pagefind 1.5.2, and upload draft-review-preview
10. Index site/ with Pagefind 1.5.2 (--force-language mul), upload the Pages artifact, and deploy
```

## Output structure

```
site/
  index.html                                        corpus front page
  issues/
    {N}/                                            issue TOC and reviews
      index.html
      <review-id>/
        index.html                                  review page (links to i-d-e/ride TEI XML and PDF)
        factsheet/index.html                        Factsheet full page (R18)
        figures/...                                 copied review figures
  tags/, tags/<id>/                                 tag overview and per-tag pages
  reviewers/, reviewers/<id>/                       reviewer overview and profiles
  resources/                                        reviewed resources table
  data/charts/, data/questionnaires/                editorial data pages
  data/explore/, data/explorer.json                 interactive exploration page and dump
  data/ride-corpus.bib, data/ride-corpus.csl.json   corpus bibliography export (Zotero mass import)
  api/corpus.json, api/build-info.json              machine artefacts (R15, N4, N7)
  oai/                                              OAI-PMH static snapshot
  feed/atom.xml, feed/rss.xml, feed/rdf.xml         syndication feeds (--base-url)
  sitemap.xml                                       crawler sitemap (--base-url)
  pagefind/                                         search bundle (built by npx pagefind)
  static/
    css/, js/, fonts/, images/
```

Legacy WordPress meta-refresh redirect stubs are written in place at their real legacy paths (for example `issues/issue-{N}/{slug}/index.html` and `data/by-tag/index.html`) rather than under a `redirects/` subtree. The three syndication feeds also copy their XML to legacy feed paths (`feed/`, `feed/rss/`, `feed/atom/`, `feed/rdf/`). Rationale is recorded in [[redirects-feeds]].

Review URLs follow `https://ride-static.example/issues/{issue_no}/{review_id}/`, where `{review_id}` is the TEI filename stem without `-tei.xml` (for example `1641-tei.xml` yields `1641`).

## Cross-cutting concerns

### Asset handling and figure lookup

Local review bundles resolve only safe relative `pictures/...` paths beside `review.xml`. Missing, external, or escaping references fail the build after diagnostics are written. Published reviews resolve figures from `../ride/issues/issue{NN:02d}/{slug}/pictures/` and copy resolved files into `site/issues/{N}/{review_id}/figures/`, setting `Figure.graphic_url` to `/issues/{N}/{review_id}/figures/{file}`.

Historical figure resolution preserves TEI source paths and applies known picture-directory aliases (`codex_siniaticus`, `walter-benjamin-digital`, `oxygen`, `patrick-confessio`) plus extensionless PNG lookup for Anemoskala. Exact original paths take precedence. Filenames are matched against the checkout's directory listing rather than through the filesystem because Windows ignores case while the Linux CI runner does not, and some checkout files end in `.PNG` where the TEI cites `.png`. An unambiguous case-only difference resolves and preserves the checkout's spelling. The missing original larepubblica figure is preserved under `static/images/legacy/ride.6.9/` with its source and checksum beside it. Builds perform no network image retrieval.

### Reference resolution

`src/parser/refs_resolver.py::resolve_references(review)` runs as a post-pass in `parse_review` and sets `Reference.bucket` on every `<ref>` with a `@target` (`None` when `@target` is absent):

- `local` matches `#xml-id` when the anchor exists in the review's `xml:id` index (sections, paragraphs, figures, notes, bibliography entries).
- `criteria` matches `#K…` references in `<teiHeader>/<catDesc>` (see [[data#Reference resolution]]) and dispatches to the external criteria document at the taxonomy's `@xml:base`.
- `external` passes through `http(s)://` URLs.
- `orphan` catches remaining targets (such as `mailto:`, bare bibkeys, and dangling `#abb…` anchors), emits a build warning, and renders as plain text.

Cross-review references in `<relatedItem>` become hyperlinks when the target exists in the corpus and otherwise remain plain bibliographic citations.

### Validation boundary and regression baseline

The pre-build validator (`src/validate.py`) runs XML parsing, Relax NG (`schema/ride.rng`), and a bounded ISO Schematron profile compiled directly from `schema/ride.odd` through lxml. The active profile executes the XPath-1-compatible rules `ride.sch-add-context`, `jtei.sch-graphic-context`, and `ride.sch-idno-publicationStmt`. Missing rules or schemas fail the build. Local draft bundles treat every schema and Schematron finding as an error, while published historical reviews report inherited corpus drift as warnings. The remaining ODD constraints (including XPath 2 rules, XSLT keys, and `jtei.sch-author`, which requires an email address despite the optional ODD content model) stay excluded pending an editorial decision.

`config/legacy-findings.json` records observed inherited validation warnings by source and message without granting editorial approval. After a complete build with the `i-d-e/ride` checkout, `uv run python scripts/check_legacy.py` rejects any new or multiplied warnings and any unresolved picture sources. Resolved warnings may disappear. Update the baseline only after investigating the underlying change.

### Provenance, licences, and analytics

A single constant pair `LICENCE_NAME = "CC-BY-4.0"` and `LICENCE_URL = "https://creativecommons.org/licenses/by/4.0/"` in `src/render/corpus_dump.py` populates the top-level `licence` field in `site/api/corpus.json` and `site/api/build-info.json` ([[specification#N6 Lizenzklarheit pro Artefakt]]). OAI-PMH `<dc:rights>` reads `Review.licence` from the TEI source, and the HTML footer states licence, ISSN, and imprint.

`BuildInfo` in `src/render/html.py` feeds build provenance into the HTML footer, `site/api/build-info.json`, and a devtools `console.info` banner gated on `commit_short` ([[specification#N4 Reproduzierbarkeit]]). `api/build-info.json` records the actual build timestamp separately from the source commit date and includes the `i-d-e/ride` checkout revision and dirty state so input provenance remains traceable.

Cookieless Matomo tracking ([[specification#R16 Tracking]]) is configured at deploy time via `--matomo-url` and `--matomo-site-id`. Both flags must be passed together. Local and default CI builds omit the snippet completely.

## Deployment and search

GitHub Pages hosts the public site at `<owner>.github.io/<repo>` using `--base-url`. Root-relative links in homepage widgets and both editorial formats pass through the shared deployment path resolver, leaving external URLs, fragments, and relative links unchanged. Empty or path-only prefixes omit `sitemap.xml` instead of emitting non-absolute URLs.

Pagefind is pinned at version 1.5.2 for both CI outputs. Its generated default UI exposes `window.PagefindUI`, which the local adapter loads explicitly. Both CI runs pass `--force-language mul` to build a single language-neutral index across English and German reviews ([[specification#R12 Volltextsuche]]). Without JavaScript, the search slot links to the review index. `node --test tests/pagefind.test.cjs` checks the bootstrap contract in CI.

## Staging and confidential previews

The editorial workflow requires a password-protected preview of unpublished reviews before rolling-release publication (Issue #5). Public repositories expose TEI sources in git history, and GitHub Pages provides no access control below GitHub Enterprise. Confidential drafts therefore belong in the private `i-d-e/ride-editors` repository and deploy via `--include-drafts` to a password-protected preview host, either an HTTP Basic Auth directory on the IDE server or a protected preview subdomain such as Cloudflare Access.

Local builds (`uv run python -m src.build --include-drafts`) and the downloadable CI artifact `draft-review-preview` provide the technical foundation. Drafts carry `revisionDesc/@status="draft"`, render with a visible draft banner and `noindex`, and stay excluded from issue lists, navigation, the public Pagefind index, sitemap, feeds, OAI-PMH, corpus dump, and redirects. The `/drafts/` overview collects preview links for each draft review, its factsheet, and its TEI source. The choice of protected preview host and publication sign-off remains open in [[workflow#Offene Redaktionsentscheidungen]].

## Resolved design decisions

| Decision | Resolution | Anchor |
|---|---|---|
| PDF delivery | Direct links to master PDFs in `i-d-e/ride`, browser print via `@media print` | [[specification#A6 PDF-Pfad]] |
| Search engine | Pagefind 1.5.2, build-time `--force-language mul` index, client-side runtime | [[specification#A4 Volltextsuche]] |
| Hosting platform | GitHub Pages for the public site, private `i-d-e/ride-editors` plus a protected host for confidential drafts | [[specification#2 Plattform und Architekturgrundsätze]] |
| Editorial format | TEI under `pages/` by default, with `content/*.md` fallback via `--no-tei-editorials` | [[specification#A3 Redaktionelle Texte]] |
| Tag source of truth | TEI only, WordPress retired post-consolidation | [[specification#A2 Datenquellen]] |
| Machine APIs | OAI-PMH static snapshot, JSON-LD, corpus JSON dump, sitemap, syndication feeds | [[specification#A5 Maschinenschnittstellen]] |

Open editorial and operational decisions (custom domain, protected preview host, CI handling of regenerated knowledge docs, large-artifact distribution, and WordPress consolidation scope) are tracked centrally in [[workflow#Offene Redaktionsentscheidungen]] and [[specification#8 Offene Fragen]].

## Component and requirement overview

Every implemented pipeline component maps to the clauses in [[specification]]. Current run state and session history live in `knowledge/journal.md`.

| Component | Modules and outputs | Specification coverage |
|---|---|---|
| Domain model and parsers | `src/model/`, `src/parser/` (sections, blocks, inlines, amendments, bibliography, questionnaires, pages) | R1, A2 |
| Reference resolver and figure pipeline | `src/parser/refs_resolver.py`, `src/parser/assets.py` (4-bucket refs, case-safe figure copy) | R1, R17 |
| Review and factsheet rendering | `src/render/html.py`, `src/render/factsheet.py`, `src/render/bibexport.py`, `templates/html/` | R1, R2, R3, R13, R18, A6 |
| Editorial and issue configuration | `src/parser/page.py`, `src/render/page.py`, `src/render/editorial.py`, `src/render/issues_config.py`, `src/render/navigation.py` | R10, R11, R11.5, A3 |
| Aggregations, charts, and explorer | `src/render/aggregations.py`, `src/render/charts.py`, `src/render/explorer.py`, `scripts/wordclouds.py` | R4, R5, R6, R7, R8, R9 |
| Full-text search | `npx pagefind@1.5.2 --force-language mul`, `static/js/pagefind.js` | R12, A4 |
| Machine interfaces and redirects | `src/render/oai_pmh.py`, `src/render/corpus_dump.py`, `src/render/feed.py`, `src/render/sitemap.py`, `src/render/redirects.py` | R15, R17, A5, N6 |
| Validation and build diagnostics | `src/validate.py`, `scripts/check_legacy.py`, `config/legacy-findings.json`, `site/api/build-info.json` | N3, N4, N7 |
| CI, deployment, and operations | `.github/workflows/build.yml`, cookieless Matomo flags, WCAG 2.2 AA templates | R14, R16, N5, N6, N10 |
