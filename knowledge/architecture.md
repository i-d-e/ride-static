---
title: Architecture
project:
  name: ride-static
  repository: https://github.com/i-d-e/ride-static
method:
  name: Promptotyping
  url: https://dhcraft.org/excellence/blog/Promptotyping
status: active
created: 2026-04-28
updated: 2026-12-11
version: 0.2
topics:
  - "[[Static Site Generation]]"
  - "[[TEI]]"
  - "[[Domain Modelling]]"
knowledge-sources:
  standards:
    TEI P5: https://tei-c.org/release/doc/tei-p5-doc/en/html/
    RIDE ODD: https://github.com/i-d-e/ride/blob/main/schema/ride.odd
  institutions:
    IDE: https://www.i-d-e.de/
related:
  - "[[specification]]"
  - "[[interface]]"
  - "[[pipeline]]"
  - "[[data]]"
  - "[[schema]]"
---

# Architecture

> Design intent for the static-site generator. Hand-written and revised when reality diverges from these assumptions.
>
> Anchored to [[specification]] (product specification). Visual and interaction design live in [[interface]], and the operational build and deployment pipeline lives in [[pipeline]].

## Eigenbegriffe

Project-internal terms (*Promptotyping*, *Wissensdokument*, *Sonderfall-Branch*, *Element-Mapping*, *K-Ref*, *Apparate-Block*) are defined once in [[INDEX#Glossary]]. Sibling documents link there instead of redefining them. *Sonderfall-Branch* and *Element-Mapping* are applied in context in the [Domain model](#domain-model) and [Element-Mapping](#element-mapping) sections below.

## Stakeholders and how they touch the system

Five stakeholder roles determine where inputs enter and which outputs must remain stable.

| Role | What they do | Where they enter the system |
|---|---|---|
| Editorial team (IDE) | Curate review submissions, maintain editorial TEI pages, and update issue metadata | `pages/*.xml`, `issues/{N}/metadata.yaml`, and the upstream `i-d-e/ride` and `i-d-e/ride-editors` repositories |
| Reviewers | Author reviews in TEI per `ride.odd` | Upstream `i-d-e/ride` bundles (`../ride/issues/issue{NN}/{slug}/`) or local draft bundles (`issues/{N}/reviews/{slug}/review.xml`), constrained by [[schema]] |
| Readers | Read reviews, follow citations, search across the corpus, and export citations | Deployed site (review pages, aggregation pages, search box, citation export) |
| Indexers and harvesters | Pull metadata into discovery layers (DOI, Google Scholar, library catalogues) | `/api/corpus.json`, `/oai/`, `/sitemap.xml`, JSON-LD per review page, stable URLs per [[url-scheme|docs/url-scheme.md]] |
| Maintainers | Add TEI element support, adjust visual design, and handle corpus anomalies | `src/parser/`, `src/model/`, `src/render/`, `templates/html/partials/render.html`, `static/css/ride.css`, and `knowledge/` |

Two axes of stakeholder load shape the architecture:

- Reader traffic dominates, so the build produces static pages with no server runtime and no JavaScript framework. The *Apparate-Block* layout ([[interface#6]]) and per-paragraph copy-link anchors ([[interface#11]]) depend on IDs and link buckets carried by the domain model (`Paragraph.xml_id`, `Figure.xml_id`, `Reference.bucket`).
- Editorial content is maintained in TEI pages and review sources. Visual adjustments change `templates/html/partials/render.html` and `static/css/ride.css`. New structural semantics require corresponding model and parser changes.

## Inputs and outputs

Inputs:

- `../ride/issues/issue{NN}/{slug}/{slug}-tei.xml` and `pictures/` (sibling `i-d-e/ride` checkout, overridable via `RIDE_ROOT`), the published TEI reviews, master PDFs, and per-issue figures
- `issues/{N}/reviews/{slug}/review.xml` with optional `pictures/`, optional local draft review bundles
- `issues/{N}/metadata.yaml`, fallback per-issue editorial metadata (DOI, editors, contribution order)
- `schema/ride.odd`, `schema/ride.rng`, and `schema/ride-pages.rng`, schema customisations and compiled Relax NG files
- `pages/<slug>.xml`, editorial pages in TEI validated against `schema/ride-pages.rng`
- `content/`, home widgets, factsheet help files, UI string overrides, and Markdown fallback views
- `inventory/*.json`, regenerated corpus inventory feeding `knowledge/data.md` and `knowledge/schema.md`

Outputs:

- `site/`, static HTML pages, CSS, fonts, JavaScript, and copied review figures under `site/issues/{N}/{review_id}/figures/`
- `site/issues/{N}/{review_id}/factsheet/index.html`, standalone Factsheet full page with the per-question questionnaire (R18)
- Direct download links on review pages, factsheets, and MARCXML `856 $u` records pointing to `https://raw.githubusercontent.com/i-d-e/ride/master/issues/issue{NN}/{slug}/{slug}-tei.xml` and `{slug}.pdf`
- `site/pagefind/`, Pagefind search bundle generated after `python -m src.build`
- `site/api/corpus.json` and `site/api/build-info.json`, full-corpus JSON dump and build diagnostics report with top-level `licence: {name, url}` (R15, N4, N6, N7)
- `site/oai/`, OAI-PMH static snapshot (A5)
- `site/sitemap.xml`, emitted when `--base-url` is set (A5)
- `site/feed/atom.xml`, `site/feed/rss.xml`, and `site/feed/rdf.xml`, syndication feeds with legacy-path copies, gated on `--base-url` ([[redirects-feeds]])
- `site/data/explore/index.html` and `site/data/explorer.json`, interactive exploration page and flat per-review dump ([[exploration]])
- `site/data/ride-corpus.bib` and `site/data/ride-corpus.csl.json`, corpus-wide bibliography exports from `src/render/bibexport.py`
- Legacy WordPress meta-refresh redirect stubs written in place at their legacy paths under `site/` (R17)

## Layers

The productive pipeline consists of four layers. Discovery (`scripts/` to `inventory/` and generated `knowledge/`) operates outside the productive pipeline as a build-time knowledge base.

```mermaid
flowchart TB
    subgraph PRE["Precondition: Discovery (build-time knowledge, outside productive pipeline)"]
        SCRIPTS["scripts/: inventory, structure, sections, taxonomy, render_*"] --> INV["inventory/*.json, knowledge/data.md, knowledge/schema.md"]
    end
    subgraph S["1. Sources (read-only)"]
        TEI["../ride/issues/ (published TEI, PDFs, pictures) + local drafts & metadata.yaml"]
        SCHEMA["schema/ride.odd, ride.rng, ride-pages.rng"]
        PAGES["pages/*.xml (TEI editorials) + content/*.md (fallback)"]
    end
    subgraph M["2. Domain model"]
        PARSER["src/parser/"] --> MODEL["Review, Section, Block, Page (frozen dataclasses)"]
    end
    subgraph R["3. Renderers and interfaces"]
        OUT["HTML, JSON-LD, corpus.json, OAI-PMH, feeds, Pagefind"]
    end
    subgraph B["4. Build and deploy"]
        GHA["GitHub Actions"] --> GHP["GitHub Pages"]
    end
    TEI --> PARSER
    SCHEMA --> PARSER
    PAGES --> PARSER
    MODEL --> OUT --> GHA
    INV -. knowledge base .-> PARSER
```

## Domain model

Templates and renderers never touch raw XML. They consume frozen Python dataclasses produced by `src/parser/`. All sequence fields use `tuple[...]` for immutability and hashability, as required by `CLAUDE.md`. Presentation concerns stay in templates and CSS rather than in the model.

- `Review` represents one review file with `id`, `issue`, `title`, `language`, `publication_date`, `licence`, `doi: Optional[str]` (required for published reviews per [[specification#R2 Rezension zitieren]], optional for drafts), `publication_status` (`draft` or `published` from `revisionDesc/@status`, defaulting to `published`), `editors`, `authors`, `keywords`, `questionnaires`, `front` (always carrying the `type="abstract"` section), `body`, `back`, `figures`, `notes`, `amendments`, `bibliography`, and `related_items`.
- `Questionnaire` carries the `<num>`-based classification payload plus `questions: tuple[QuestionnaireQuestion, ...]` feeding the Factsheet full page (R18). Each `QuestionnaireQuestion` holds `section_label`, `question_label`, `question_text`, `criteria_ref`, `selected`, `anomaly`, and `criteria_ref_label`. Almost every review carries a single taxonomy, and multi-taxonomy distributions are recorded in [[data]].
- `RelatedItem` carries `type` (`reviewed_resource` or `reviewing_criteria`), `bibl_text`, `title`, `publication_date`, `bibl_targets`, `last_accessed`, and `personnel` (`(resp, persName)` pairs from `bibl/respStmt`). `<bibl>` appears in three corpus locations: `<listBibl>/<bibl>` in `<back>` parses via `parse_bibliography` into `Review.bibliography`, `<cit>/<bibl>` parses via `parse_bibl` into `Citation.bibl`, and `<relatedItem>/<bibl>` retains the `RelatedItem` wrapper for its `@type` semantics.
- `Section` is recursive and carries `xml_id` (synthesised from position when missing), `type` (`abstract`, `bibliography`, `appendix`, or `None`), `heading: tuple[Inline, ...] | None`, `level` (1–3 per `ride.div-nesting`), `blocks`, and `subsections`.
- `Block` comprises `Paragraph`, `List`, `Table`, `Figure` (`graphic` or `code_example` for `<figure>/<eg>`), and `Citation`. `<note>` and `<code>` are always inline, and `<head>` is consumed as the section heading.
- `Inline` comprises `Text`, `Emphasis`, `Highlight`, `Reference`, `Note`, `InlineCode`, and `Amendment`. `Amendment` (`<mod change="#revisionN">`) models post-publication corrections: `children` hold the `<add>` replacement shown in running text, while `deleted` (`<del>`) and `note` move to the Amendments apparate panel, enriched with `date` and `resp` from `<revisionDesc>`. A standalone `<del>` (strikethrough inside a quoted transcription) stays plain-text passthrough. Unexpected children of `<mod>` raise an error.
- `Author` and `Editor` carry normalised authority identifiers (`identifier_url` and `identifier_authority` in `orcid`, `gnd`, `viaf`) classified by `src/parser/metadata.py::classify_identifier`, which degrades invalid refs to `None`.
- `src/model/walk.py` (`iter_blocks`, `iter_inline_groups`) provides the single shared depth-first traversal used by `src/parser/aggregate.py` and `src/render/explorer.py`.
- `Page` represents an editorial page parsed from `pages/<slug>.xml` by `src/parser/page.py` and validated against `schema/ride-pages.rng`. It carries header metadata (`slug`, `title`, `source_url`, `licence`, `journal_title`, `editors`), block types (`Section`, `Para`, `BulletList`, `ListItem`, `Table`, `Row`, `Cell`, `CodeBlock`), and inline types (`Text`, `Ref`, `PersName`, `Email`, `Hi`, `Lb`, `Code`).

Known corpus anomalies from [[data]] and [[schema]] are handled through explicit *Sonderfall-Branches*:

| Anomaly | Parser branch |
|---|---|
| Reviews without `<back>` (counts in [[data]]) | `Review.bibliography = ()`, `Review.back = ()` |
| `<num value="3">` | Raw value kept in `QuestionnaireAnswer.value`. Factsheet sets `anomaly=True` and drops selection, and charts count it separately |
| `<list rend="numbered">` or `"unordered"` | Normalise to `ordered` or `bulleted` |
| `<ref type="crosssref">` | Normalise to `crossref` |
| Duplicated `<sourceDesc>` (`wwr`) | Ignored because the parser does not read `<sourceDesc>` |
| `<body>` starting with `<p>` or `<cit>` (counts in [[data]]) | Wrap leading blocks in implicit section `sec-1` while preserving following `<div>` sections (see [[parity]]) |
| `<ref target="#K…">` (counts in [[data#Reference resolution]]) | Resolve against the criteria document at the taxonomy's `@xml:base` |
| `<ref target="#abb…">` and other dangling internal prefixes (counts in [[data#Reference resolution]]) | Emit a build warning and render as plain text |

Unknown structures raise an error, and silent coercion is forbidden.

## Renderers

HTML rendering (`render/html.py`, `render/factsheet.py`, `render/aggregations.py`) uses Jinja templates in `templates/html/`. Visual and interaction design is fixed in [[interface]], and templates implement that specification mechanically. Published reviews do not generate PDFs in `ride-static`. Their PDF and TEI XML downloads link directly to the master files in `i-d-e/ride` (built by the editors' own PDF workflow). Browser printing is handled by the `@media print` block in `static/css/ride.css`, which strips navigation and sidebar chrome and surfaces the print-only DOI line (`<p class="ride-review__doi-print">`).

Templates format `Review`, `Section`, and `Block` instances without touching XML. *Apparate-Block* layout (References, Figures, Notes, and conditional Amendments as parallel sub-blocks) lives in the renderer rather than the model ([[interface#6 Apparate als parallele Blöcke]]).

Three content loaders feed the surrounding editorial and navigation structure:

- `render/navigation.py` parses `config/navigation.yaml` into immutable `NavItem` tuples and resolves data-driven children (`children_kind: issues`) into `SiteConfig.navigation`.
- `render/editorial.py` loads `content/home/*.md` as `HomeWidget` objects and `content/*.md` as fallback `EditorialPage` objects. Editorial prose pages are rendered from TEI under `pages/` (`render/page.py` through `editorial.html`) by default (`tei_editorials=True`). The remaining Markdown editorials are the two generator-native data views (`data/charts`, `data/questionnaires`), and `--no-tei-editorials` forces the legacy Markdown fallback.
- `render/issues_config.py` loads `issues/{N}/metadata.yaml` per issue and raises `IssueConfigError` if YAML and parsed corpus disagree.

The build runs in two passes. The parse pass collects every review and its workflow status. The render pass produces public outputs from published reviews, and `--include-drafts` adds individually addressable, marked preview pages for drafts while keeping navigation, aggregations, public Pagefind, sitemap, feeds, OAI-PMH, redirects, and machine interfaces restricted to published reviews.

```
templates/html/
  base.html               page chrome, OG metadata, lang propagation
  index.html              home page (current issue and selected reviews)
  issues.html             issues overview
  issue.html              single issue with TOC and contributor cards
  review.html             single review (header split, abstract, body, sidebar)
  factsheet.html          Factsheet full page (R18)
  tags.html, tag.html     tag overview and per-tag aggregation
  reviewers.html, reviewer.html
  resources.html          reviewed resources table
  editorial.html          editorial pages (TEI Page and Markdown fallback)
  partials/
    render.html           sole runtime dispatcher on dataclass name, emits BEM classes
    section.html          recursive section
    apparate.html         parallel block: references, figures, notes, amendments
    factsheet.html        questionnaire payload shared by sidebar box and full page
    review_card.html      review entry on issue and aggregation pages
    issue_entry.html      rich issue-listing entry (wordcloud, citation, excerpt)
```

Charts are emitted directly as inline SVG by `render/charts.py` rather than through a template.

### Wordcloud thumbnails

Per-review wordcloud thumbnails under `static/images/wordclouds/{review_id}.{ext}` are consumed by `render/aggregations.py` (`_wordcloud_url`) and shown on issue and aggregation entries. `scripts/wordclouds.py` generates deterministic thumbnails from `//tei:body//text()` with a fixed seed. The build invokes it automatically for local review bundles, while published reviews use committed thumbnails until wordclouds move into `i-d-e/ride`. A review without a matching image renders without a thumbnail.

## Search and cross-references

Pagefind ([[specification#A4 Volltextsuche]]) generates the full-text search index against rendered HTML in `site/` and serves queries client-side via `static/js/pagefind.js`.

`<ref @target>` resolution runs at build time in four buckets (specified in [[pipeline#Reference resolution]] and acceptance-tested against [[specification#R1 Rezension lesen]]):

1. Local anchor present in the per-review `xml_id` index renders as an in-page HTML anchor.
2. `#K…` prefix resolves to `{xml:base}#K…` on the external criteria document.
3. External `http(s)://` URL passes through unchanged.
4. Any other target emits a build-time warning and renders as plain text.

## Data interfaces

Four distinct machine interfaces serve non-browser consumers:

| Interface | Audience | Purpose | Output |
|---|---|---|---|
| Syndication feeds | Humans via feed readers | Subscribe to newest reviews | `site/feed/{atom,rss,rdf}.xml` |
| OAI-PMH | Repositories and aggregators | Datestamp-based metadata harvesting | `site/oai/` |
| Sitemap | Search-engine crawlers | URL discovery | `site/sitemap.xml` |
| JSON-LD and corpus dump | Search engines and data consumers | Embedded `schema.org` semantics and full dataset | Per-review JSON-LD and `site/api/corpus.json` |

Atom (RFC 4287) and RSS 2.0 are advertised in page-head autodiscovery links. RSS 1.0/RDF carries Dublin Core for WordPress parity on direct URLs only. Feeds, sitemap, and OAI-PMH require `--base-url`, while JSON-LD and `corpus.json` are always written. Rationale and legacy-path copies live in [[redirects-feeds]].

## Element-Mapping

`templates/html/partials/render.html` is the sole runtime dispatcher binding immutable domain dataclasses (`Block` and `Inline`) to HTML markup and BEM classes in `static/css/ride.css`. `tests/test_tei_coverage.py` verifies that every domain type is handled.

Presentation changes edit `templates/html/partials/render.html` and `static/css/ride.css`. New structural semantics require a dataclass in `src/model/` and a parser branch in `src/parser/` before adding a dispatcher case. This separation implements the four extension levels in [[specification#N2 Erweiterbarkeit auf vier Ebenen]], documented step by step in `docs/extending.md`.

## Build and runtime boundary

The site is fully static. All parsing, aggregation, feed generation, and search indexing run at build time, leaving no server or database at runtime.

### Parser and discovery-script boundary

Both `scripts/` and `src/parser/` traverse the TEI corpus for different consumers. `scripts/*.py` generates coarse corpus-wide JSON inventories under `inventory/*.json` to feed `knowledge/data.md` and `knowledge/schema.md`. `src/parser/*.py` produces precise per-review domain objects consumed by HTML and machine-interface renderers (for example attributing each `<num>` strictly to its leaf category). Inventory-driven tests pin parser counts against the inventory so drift surfaces as a test failure.

## Key design decisions

- Templates and renderers consume immutable domain dataclasses and never touch raw TEI.
- Parser behaviour is inventory-driven. New elements or attributes in the corpus appear in `inventory/` before parser support is added.
- Known corpus quirks become named *Sonderfall-Branches*, and unknown structures raise an error.
- Integration tests parse real TEI files from `../ride/issues/` via `src/_corpus.py` rather than constructing synthetic `Review` or `Section` dataclasses. Pure-function unit tests use synthetic inputs only when no richer corpus form applies (see `CLAUDE.md`).
- `knowledge/*.md` is committed so every clone carries the corpus knowledge, while `inventory/*.json` is gitignored and regeneratable.
- `BuildInfo` emits commit and date provenance to the HTML footer, `site/api/build-info.json`, and a devtools `console.info` banner from one source (N4).
- `LICENCE_NAME` and `LICENCE_URL` in `src/render/corpus_dump.py` populate `corpus.json` and `build-info.json`, while OAI-PMH `<dc:rights>` reads `Review.licence` from TEI (N6).

## Repository layout

The authoritative directory layout lives in `CLAUDE.md` and is not duplicated here. Architecture-relevant entry points are `src/_corpus.py`, `src/model/`, `src/parser/`, `src/render/`, `src/build.py`, `templates/html/partials/render.html`, `pages/*.xml`, `issues/{N}/metadata.yaml`, optional local draft bundles under `issues/{N}/reviews/`, the sibling master corpus at `../ride/issues/`, generated `inventory/`, and committed `knowledge/`.

## Promptotyping knowledge base

The repository's `knowledge/` folder serves as context for human contributors and coding agents and is organized into three layers:

1. Deterministically generated references (`[[data]]` and `[[schema]]`), rendered from `inventory/*.json` by `scripts/render_data.py` and `scripts/render_schema.py`. They carry `generated:`, `source:`, and `inputs:` frontmatter and are never edited by hand.
2. Hand-curated design and operational documents (`[[specification]]`, `[[architecture]]`, `[[interface]]`, `[[pipeline]]`, `[[workflow]]`, `[[redirects-feeds]]`, `[[oai-pmh-statisch]]`, `[[exploration]]`, `[[parity]]`), linked via wikilinks to the empirical evidence in `[[data]]` and `[[schema]]`.
3. Session-by-session narration in [Journal](journal.md), recording goals, completed work, decisions, open items, and the next entry point.

Reading paths and the shared glossary are maintained in [[INDEX]].
