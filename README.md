# ride-static

Static-site generator for [ride.i-d-e.de](https://ride.i-d-e.de), the review journal *RIDE. A review journal for digital editions and resources* published by the Institut für Dokumentologie und Editorik (IDE).

Für die Redaktion gibt es einen deutschsprachigen Schritt-für-Schritt-Begleittext im Fließtext: [docs/redaktionsleitfaden.md](docs/redaktionsleitfaden.md).

The generator is written in Python with Jinja templates and builds a fully static website with no database or server runtime. Published review data stays in its own repository without duplication:

- [i-d-e/ride](https://github.com/i-d-e/ride) holds the master data for every published review (`issues/issue{NN}/{slug}/` with TEI XML, PDF, and `pictures/`).
- `ride-static` holds the parser, HTML templates, CSS, editorial TEI pages (`pages/`), schema (`schema/`), automated tests, and the GitHub Actions deployment workflow.
- `i-d-e/ride-editors` (private) holds confidential pre-publication drafts before release.

The build produces review pages, factsheets, issue overviews, tag and reviewer indices, a reviewed-resources table, interactive data charts and exploration views, a client-side Pagefind search index, Atom/RSS/RDF feeds, JSON-LD, an OAI-PMH snapshot, a sitemap, and redirects for legacy WordPress URLs. Published TEI XML and PDF download links point directly to `i-d-e/ride`, while figures are copied into `site/` during the build so embedded images load from the journal domain.

## How the pieces fit together

```mermaid
flowchart LR
  subgraph Sources["Sources"]
    R["i-d-e/ride: TEIs, PDFs, pictures"]
    E["ride-static: pages, templates, schema"]
    D["i-d-e/ride-editors: private drafts"]
  end

  B["ride-static build: validate, parse, render"]

  subgraph Outputs["Outputs"]
    S["Public site on GitHub Pages"]
    V["Protected preview host (Issue #5)"]
  end

  R --> B
  E --> B
  B --> S
  D -. "--include-drafts" .-> B
  B -. "drafts only" .-> V
```

## Editorial workflow

This section walks through the everyday tasks of the editorial team, what to change for each goal, and why the workflow is split this way.

### Publish a review

Add the review folder to [i-d-e/ride](https://github.com/i-d-e/ride) under `issues/issue{NN}/{slug}/` containing the TEI file (`{slug}-tei.xml`), the finished PDF (`{slug}.pdf`), and the `pictures/` folder.

Why: keeping all published data in `i-d-e/ride` avoids duplicate copies. The website reads the TEI directly from there, links the TEI and PDF downloads straight to the master files, and updates the issue page, reviewer list, tags, search, and feeds automatically on the next build.

### Start a new issue

Add a small `metadata.yaml` file in the issue folder (`issues/issue{NN}/metadata.yaml` in `i-d-e/ride`, or in `ride-static/issues/{N}/metadata.yaml` until moved there):

```yaml
issue: '23'
title: 'Issue 23: Scholarly Editions'
doi: 10.18716/ride.a.23
status: regular              # use "rolling" for open issues
publication_date: 2026-09
editors:
  - name: Ulrike Henny-Krahmer
    affiliation: Universität Rostock
    orcid: https://orcid.org/0000-0003-2852-065X
  - name: Finnja Borchardt
    role: assistant
```

Why: the TEI files describe individual reviews, while `metadata.yaml` provides the issue title, issue DOI, publication date, and editor list for the overview pages. Only `issue` is required; misspelled field names stop the build so mistakes do not go unnoticed.

### Check a review privately before publication

Keep unfinished reviews in the private `i-d-e/ride-editors` repository and mark the TEI header with `<revisionDesc status="draft">` (a provisional `xml:id` like `draft.my-review` is allowed, and the DOI can still be empty).

Why: anything committed to a public GitHub repository is readable by everyone, even if it is not linked on the website. Keeping drafts in the private repository protects unpublished texts, while the `draft` status tells the generator to exclude them from all public lists, feeds, and search. For shared checking by editors and authors, the draft build is meant to be published on a password-protected preview host (to be selected in Issue #5). Once approved, moving the folder to `i-d-e/ride` publishes the review.

To preview a draft locally on your own computer, run `uv run python -m src.build --include-drafts` followed by `uv run python -m http.server -d site` and open `http://localhost:8000/drafts/`.

### Edit website pages, menus, labels, or layout

- **About, Team, Imprint, Guidelines:** Edit the TEI files under `pages/`. The file path determines the web address, so `pages/about/team.xml` becomes `/about/team/`.
- **Navigation and interface wording:** Edit `config/navigation.yaml` to change the top menu, or `content/strings.yaml` to adjust headings and button labels.
- **Article and factsheet layout:** Edit the HTML templates under `templates/html/` (`review.html`, `factsheet.html`, `partials/render.html`) or the styling in `static/css/ride.css`.

Why this stays safe: every change in `ride-static` is automatically checked by a test suite across all published issues before going live, so an edit for a new issue cannot silently break an older one. For adding a brand-new TEI element, see `docs/extending.md`.

Note on [`/drafts/`](https://i-d-e.github.io/ride-static/drafts/): the three AI-assisted self-audits under `issues/19/reviews/` are public test examples that demonstrate the preview view without affecting any published issue.

## Local setup and build

Requirements: Python 3.11+, [uv](https://docs.astral.sh/uv/), git, and Node.js (optional, for the Pagefind search index and JS tests). Clone [i-d-e/ride](https://github.com/i-d-e/ride) alongside this repository (`../ride`), or point `RIDE_ROOT` to your local clone.

```sh
uv sync --locked
uv run ruff check .
uv run python -m pytest tests/
node --test tests/pagefind.test.cjs tests/oai-router.test.mjs tests/legacy-query.test.mjs
uv run python -m src.build
npx -y pagefind@1.5.2 --site site --force-language mul
uv run python -m http.server 8000 -d site
```

`src.build` parses the corpus, checks folder/ID/DOI consistency, renders `site/`, runs Relax NG and the selected ODD Schematron rules, and writes `site/api/build-info.json`. CI also runs `uv run python scripts/check_legacy.py` to detect new validation warnings or missing figures. `schema/ride.odd` is the editable schema source; `schema/ride.rng` is compiled from it (see `CONTRIBUTING.md`).

## Automated deployment

`.github/workflows/build.yml` runs on pushes to `main`, manual `workflow_dispatch`, and `repository_dispatch` events from `i-d-e/ride` (`corpus-updated`) or `i-d-e/ride-editors` (`editors-updated`). Sender workflow templates live in `docs/upstream-workflows/`.

The workflow checks out `ride-static`, `i-d-e/ride`, and the pinned TEI Stylesheets, verifies ODD/RNG synchronization, runs Ruff, pytest, Node tests, and the corpus discovery scripts, builds `site/` and the Pagefind index, uploads a downloadable `draft-review-preview` artifact, and deploys `site/` to GitHub Pages.

## Further reading

- [docs/redaktionsleitfaden.md](docs/redaktionsleitfaden.md): German narrative walkthrough of the editorial workflow (publishing a new issue, private previews, editing pages and layout).
- [CONTRIBUTING.md](CONTRIBUTING.md): local setup, project conventions, schema compilation, and wordcloud regeneration.
- [CLAUDE.md](CLAUDE.md): repository layout, script register, and agent working rules.
- [docs/extending.md](docs/extending.md) and [docs/url-scheme.md](docs/url-scheme.md): extending TEI rendering and the versioned URL contract.
- [knowledge/INDEX.md](knowledge/INDEX.md): project knowledge base (`architecture`, `pipeline`, `specification`, `interface`, `workflow`, `parity`, `oai-pmh-statisch`, generated `data` and `schema`) and [knowledge/journal.md](knowledge/journal.md).
- Per-directory READMEs: `src/README.md`, `scripts/README.md`, `config/README.md`, `static/README.md`.

## Licence

Pipeline code, generated HTML output, and review images carry separate licences. See `CONTRIBUTING.md` for details.
