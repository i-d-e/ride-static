---
title: Index
project:
  name: ride-static
  repository: https://github.com/i-d-e/ride-static
method:
  name: Promptotyping
  url: https://dhcraft.org/excellence/blog/Promptotyping
status: active
created: 2026-05-09
updated: 2026-12-11
version: 0.3
language: en
related:
  - "[[specification]]"
  - "[[architecture]]"
  - "[[interface]]"
  - "[[pipeline]]"
  - "[[exploration]]"
  - "[[redirects-feeds]]"
  - "[[oai-pmh-statisch]]"
  - "[[workflow]]"
  - "[[data]]"
  - "[[schema]]"
  - "[[teicrafter-pilot]]"
  - "[[parity]]"
---

# knowledge/

This is the project-internal knowledge base for *ride-static*, the static-site generator for [ride.i-d-e.de](https://ride.i-d-e.de). It serves a human reviewer onboarding into the project, a coding agent reading the vault as context, and a maintainer returning after a break. The directory holds design-intent documents (specification, architecture, interface, pipeline) and generated corpus references (data, schema). Operational artefacts (code, templates, configuration, build output) live elsewhere in the repository and are not duplicated here.

## Documents

Reading order follows the Promptotyping functions rather than alphabetical order. Repository identity lives in [README.md](../README.md) and agent instructions live in [CLAUDE.md](../CLAUDE.md) at the repository root.

| Document | Function | Update rhythm |
|---|---|---|
| [[data]] | Material: empirical reality of the TEI corpus | regenerated when corpus changes (script-driven) |
| [[schema]] | Material: `ride.odd` customisations and schema-vs-corpus diff | regenerated when ODD changes (script-driven) |
| [[specification]] | Substance: epics and user stories of researchers and reviewers (US), requirements (R, N), design decisions (A), roles | incremental, when scope shifts |
| [[architecture]] | Construction: domain model, parser anomalies, render pipeline | when architectural commitments change |
| [[pipeline]] | Construction: local commands, discovery DAG, component map, CI workflow, staging model | when pipeline components or CI change |
| [[interface]] | Form: design stance, seven page types, parallel apparate, WCAG | when design decisions are revised |
| [[exploration]] | Form and construction: proposal and plan for interactive explore and story views | when the two data views are scoped or built |
| [[redirects-feeds]] | Construction: rationale and evidence for legacy-URL redirects and syndication feeds | when redirect or feed decisions change |
| [[oai-pmh-statisch]] | Construction: static exports, protocol limits, and conditional endpoint decision | when institutional consumer requirements are confirmed |
| [[parity]] | Evaluation: function inventory of the live site, static correspondence, parity check method | when the live site, an interface, or the parity check changes |
| [[workflow]] | Construction: target publication workflow, legacy-stack replacement inventory, open editorial decisions | when editorial decisions land or gaps close |
| [[teicrafter-pilot]] | Evaluation (historical pilot report): verified teiCrafter self-audit and end-to-end review ingestion | historical snapshot |
| [Publication process review](../snapshots/process-review-report-2026-10-17.md) | Dated evidence and decision basis for publication and editorial operation | snapshot, 17 October 2026 |
| [Journal](journal.md) | Genesis: session-by-session record (`Ziel/Erledigt/Entscheidungen/Offen/Nächster Einstieg`) | one entry per working session |

The two generated documents (`data`, `schema`) carry `generated:`, `source:`, and `inputs:` frontmatter and must not be edited by hand. Changes go into `scripts/render_data.py` and `scripts/render_schema.py`. Hand-written documents are the only place where wikilinks are added directly.

## Reading paths

- Onboarding a new contributor: [README.md](../README.md) → [[specification]] → [[architecture]] → [[interface]] → [Journal](journal.md). This sequence establishes what the project does, how it is built, how it looks, and where it stands.
- Understanding a corpus anomaly in code: [[data]] (locate the anomaly in *Document patterns* or *Reference resolution*) → [[architecture#Domain model]] (identify the parser branch) → the parser module under `src/parser/`.
- Adding or changing a TEI element rendering: [[architecture#Element-Mapping]] → [docs/extending.md](../docs/extending.md) → [[interface]] → tests under `tests/test_render_*.py`. Presentation changes edit `templates/html/partials/render.html` and `static/css/ride.css`, while new structural semantics also require a dataclass and parser function.
- Reproducing the build pipeline: [[pipeline#Local development]] → run the discovery scripts in dependency order → `uv run python -m src.build` → inspect `site/` and `site/api/build-info.json`. The pipeline is read-only against TEI sources.
- Migrating legacy URLs and feeds: [[redirects-feeds]] → [docs/url-scheme.md](../docs/url-scheme.md) → `src/render/redirects.py` and `src/render/feed.py`.
- Understanding the publication workflow and legacy-stack replacement: [[workflow]] → [[pipeline#Staging and confidential previews]] → [[redirects-feeds]].

## Convention

This knowledge base follows the Promptotyping Documents convention, using Markdown with frontmatter, wikilinks as connective tissue, function before filename, and inclusion by trigger rather than checklist. When output is factually wrong, check the knowledge documents. When output is formally wrong, check `CLAUDE.md`. When decision history is unclear, check [Journal](journal.md).

## Glossary

Project-defining terms used consistently across multiple documents. Sibling documents link here rather than redefining the term in place.

### Amendment

A post-publication correction to a review, recorded in TEI as `<mod change="#revisionN">` in the body with a matching `<change>` in `<revisionDesc>`. The replacement (`<add>`) is shown as an inline substitution in running text, while the original (`<del>`) and the reviewer's note plus its date move to a conditional Amendments apparate panel. A standalone `<del>` (a strikethrough in a reviewed edition's transcription) is unrelated and stays plain-text passthrough. It is modelled as an inline type with a `Review.amendments` aggregation and defined in [[architecture#Domain model]].

### Apparate-Block

The parallel sub-blocks at the end of a review (References, Figures, Notes) set side by side under a shared horizontal rule, each with its own `h3` sub-header. The parallel layout replaces the legacy site's sequential single-list rendering and separates citation evidence, visual apparatus, and commentary. A fourth panel, [Amendments](#amendment), appears only when a review carries post-publication corrections. Every figure number, footnote, reference, and amendment marker links back to its inline call site. Defined in [[interface#6 Apparate als parallele Blöcke]].

### Element-Mapping

The runtime dispatcher in `templates/html/partials/render.html` binds each immutable domain dataclass (`Block` and `Inline`) to its HTML structure and BEM CSS classes in `static/css/ride.css`. New structural semantics require a dataclass and parser branch before adding a dispatcher case.

### K-Ref

A `<ref target="#K…">` element in the corpus. Despite the `#` prefix, K-refs point to a RIDE criterion ID defined in the external criteria document at the matching `<taxonomy>/@xml:base` rather than a local anchor. K-refs are the dominant internal-prefix reference in the corpus and appear in `<teiHeader>/<catDesc>` rather than body text (exact counts in [[data#Reference resolution]]). The reference resolver categorises them as `Reference.bucket = "criteria"` and the renderer dispatches them to the external taxonomy URL. Defined in [[data#Reference resolution]].

### Promptotyping

Methodical practice of iterative prompting against a Large Language Model (LLM) in which compact Markdown knowledge documents are produced and curated to serve as context for agentic code generation. It differs from ad-hoc LLM use through structured preparation, persistent documentation, and verification at defined checkpoints. `ride-static` is built through Promptotyping, and this `knowledge/` folder is its project vault.

### Sonderfall-Branch

A named, comment-marked code path in the parser that handles a known corpus anomaly. Known anomalies become explicit branches, and unknown anomalies raise an error so silent coercion cannot produce wrong output. Examples include reviews without `<back>`, `<num value="3">`, and flat-content reviews without top-level `<div>` wrapping (counts in [[data#Document patterns]]). Catalogued in [[data#Document patterns]] and [[architecture#Domain model]].

### Wissensdokument / Knowledge Document

A Markdown document under `knowledge/` that is either deterministically generated from the corpus (`data.md`, `schema.md`) or hand-curated (`specification.md`, `architecture.md`, `interface.md`, `pipeline.md`, this index). Committed in the repository and read by both humans and coding agents as project context. Generated documents are never edited by hand.

## What is missing and why

- No separate `design.md`: [[interface]] currently holds both design stance (Section 2 *Designhaltung*) and UI realisation (layout, seven page types including the `/issues/{N}/{id}/factsheet/` full page, components, typography, accessibility). Splitting stance and UI into two files remains a deferred refactor.
- No `editorial-guidelines.md`: TEI review editing happens upstream in `i-d-e/ride`, so review editorial conventions belong there. Editorial site pages live as TEI in `pages/<slug>.xml` (validated against `schema/ride-pages.rng`, rendered via `src/render/page.py`), with `--no-tei-editorials` falling back to `content/*.md`.
- No `agents.md` or `team.md`: the project runs in single-agent mode with `CLAUDE.md` at the repository root.
