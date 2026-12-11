# ride-static

Static-site generator for [ride.i-d-e.de](https://ride.i-d-e.de), the review journal *RIDE. A review journal for digital editions and resources* published by the Institut für Dokumentologie und Editorik (IDE).

The generator is written in Python with Jinja templates and builds a fully static website with no database or server runtime. Published review data stays in its own repository without duplication:

- [i-d-e/ride](https://github.com/i-d-e/ride) holds the master data for every published review (`issues/issue{NN}/{slug}/` with TEI XML, PDF, and `pictures/`).
- `ride-static` holds the parser, HTML templates, CSS, editorial TEI pages (`pages/`), schema (`schema/`), automated tests, and the GitHub Actions deployment workflow.
- `i-d-e/ride-editors` (private) holds confidential pre-publication drafts before release.

The build produces review pages, factsheets, issue overviews, tag and reviewer indices, a reviewed-resources table, interactive data charts and exploration views, a client-side Pagefind search index, Atom/RSS/RDF feeds, JSON-LD, an OAI-PMH snapshot, a sitemap, and redirects for legacy WordPress URLs. Published TEI XML and PDF download links point directly to `i-d-e/ride`, while figures are copied into `site/` during the build so embedded images load from the journal domain.

## How the pieces fit together

```text
  inputs
    ../ride/issues/issue{NN}/{slug}/   master TEI XML, PDF, pictures/
    issues/{N}/metadata.yaml           fallback per-issue metadata
    pages/*.xml                        editorial pages in TEI (ride-pages.rng)
    content/strings.yaml               editable UI labels
    config/navigation.yaml             global menu structure
    schema/{ride.odd, ride.rng}        review validation contract
                      │
                      ▼
  ride-static (Python + Jinja)
    src/parser/        TEI XML → immutable domain model
    src/render/        domain model → HTML, feeds, OAI-PMH, JSON-LD, redirects
    src/validate.py    Relax NG + ODD Schematron validation
    src/build.py       end-to-end build CLI
                      │
                      ▼
  outputs (site/ on GitHub Pages)
    issues/{N}/{id}/                   review HTML, factsheet/, figures/
    issues/, tags/, reviewers/, resources/, data/
    feed/, oai/, sitemap.xml, api/{corpus,build-info}.json
    pagefind/                          client-side search index
    static/{css, js, images}
```

## Editorial workflow

### Publish a review or a new issue

1. Add the review folder to [i-d-e/ride](https://github.com/i-d-e/ride) under `issues/issue{NN}/{slug}/` containing `{slug}-tei.xml`, `{slug}.pdf`, and `pictures/`.
2. For a new issue, add a `metadata.yaml` file in `issues/issue{NN}/metadata.yaml` (in `i-d-e/ride`, or as fallback in `ride-static/issues/{N}/metadata.yaml`):

   ```yaml
   issue: '23'
   title: 'Issue 23: Scholarly Editions'
   doi: 10.18716/ride.a.23
   status: regular              # or "rolling" for open volumes
   publication_date: 2026-09
   editors:
     - name: Ulrike Henny-Krahmer
       affiliation: Universität Rostock
       orcid: https://orcid.org/0000-0003-2852-065X
     - name: Finnja Borchardt
       role: assistant
   ```

   Only `issue` is required. Optional keys are `title`, `doi`, `status`, `publication_date`, `description`, `editors`, and `contribution_order`. Unknown keys fail the build so typos are caught early.
3. On the next build (triggered manually or via `repository_dispatch` from `i-d-e/ride`), the home page, issue list, reviewer list, tags, feeds, sitemap, search index, and OAI-PMH snapshot update automatically.

Wordcloud thumbnails currently live under `static/images/wordclouds/{review_id}.png` until moved into `i-d-e/ride`. Regenerate one locally with `uv run python scripts/wordclouds.py --review <slug>`.

### Preview unpublished reviews privately

Confidential reviews must stay in the private `i-d-e/ride-editors` repository so unfinished TEI files are not visible on public GitHub. A draft review uses `<revisionDesc status="draft">` and a provisional `xml:id` in the form `draft.{lowercase-slug}` (DOI may be omitted).

- **Local preview:** Run `uv run python -m src.build --include-drafts` followed by `uv run python -m http.server -d site` and open `http://localhost:8000/drafts/` or `http://localhost:8000/issues/{N}/{draft-id}/`.
- **Shared non-public preview (open in Issue #5):** Because GitHub Pages has no password protection below GitHub Enterprise, the intended setup for author and editor review is to run the `--include-drafts` build from the private `i-d-e/ride-editors` repository and deploy it to a password-protected preview host (such as a protected directory on the IDE server or a preview subdomain behind Cloudflare Access). Once approved, moving the review folder into the public `i-d-e/ride` repository publishes it automatically.

Draft pages carry a visible draft notice and `noindex, nofollow`, and they stay excluded from issue pages, navigation, search, feeds, sitemap, OAI-PMH, corpus exports, and redirects.

### Edit editorial pages, labels, and navigation

- **Editorial pages (About, Team, Imprint, Criteria, Guidelines):** Stored as TEI XML under `pages/` and validated against `schema/ride-pages.rng`. File paths mirror URLs (`pages/about/team.xml` becomes `/about/team/`). Data-driven pages (`data/charts`, `data/questionnaires`) and home-page widgets stay Markdown under `content/`.
- **Navigation and UI labels:** Global menus live in `config/navigation.yaml`, and interface labels can be overridden in `content/strings.yaml`. Both files are validated during the build.
- **HTML and CSS rendering:** Article and factsheet HTML live in compact Jinja templates (`templates/html/review.html`, `templates/html/factsheet.html`, `templates/html/partials/render.html`) styled by `static/css/ride.css`. Every change is checked automatically by the test suite across all issues. For structurally new TEI elements, see `docs/extending.md`.

### Public workflow examples

Three explicitly approved, AI-assisted self-audits remain under `issues/19/reviews/` as public draft-workflow examples ([`/drafts/`](https://i-d-e.github.io/ride-static/drafts/)). They are marked `noindex`, excluded from all formal publication outputs, and serve only to demonstrate the bundle preview mechanism.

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

- [CONTRIBUTING.md](CONTRIBUTING.md): local setup, project conventions, schema compilation, and wordcloud regeneration.
- [CLAUDE.md](CLAUDE.md): repository layout, script register, and agent working rules.
- [docs/extending.md](docs/extending.md) and [docs/url-scheme.md](docs/url-scheme.md): extending TEI rendering and the versioned URL contract.
- [knowledge/INDEX.md](knowledge/INDEX.md): project knowledge base (`architecture`, `pipeline`, `specification`, `interface`, `workflow`, `parity`, `oai-pmh-statisch`, generated `data` and `schema`) and [knowledge/journal.md](knowledge/journal.md).
- Per-directory READMEs: `src/README.md`, `scripts/README.md`, `config/README.md`, `static/README.md`.

## Licence

Pipeline code, generated HTML output, and review images carry separate licences. See `CONTRIBUTING.md` for details.
