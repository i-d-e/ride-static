# Journal

Session-by-session record of work on ride-static. Append a new dated block at the **top** of the entries section after each working session. Five fixed fields, two to four lines each. Keep it terse: the goal is that a future contributor (or a future Claude session) reads the latest entry and knows in one minute where the project stands and what to do next.

## Entry format

```markdown
## YYYY-MM-DD — Short title

**Ziel:** Was war das Ziel der Session.
**Erledigt:** Was wurde abgeschlossen, mit Hinweisen auf Commits oder Dateien.
**Entscheidungen:** Welche Festlegungen wurden getroffen, mit knapper Begründung.
**Offen:** Was bleibt offen, was wurde nicht erreicht, welche Fragen sind ungeklärt.
**Nächster Einstieg:** Konkrete erste Aufgabe der nächsten Session.
```

Field rules:

- **Ziel** — eine Zeile, das zentrale Vorhaben der Session.
- **Erledigt** — was real beendet ist; halbfertige Arbeit gehört nach „Offen". Das Was-im-Detail (Dateien, Funktionen, Commit-Hashes, Test-Zahlen) lebt in git und im Code, nicht hier — das Journal trägt das Narrativ.
- **Entscheidungen** — neue Festlegungen, nicht Wiederholungen aus früheren Einträgen. Nenne den Grund.
- **Offen** — präzise und actionable; vermeide Schwammiges wie „weiter testen".
- **Nächster Einstieg** — eine konkrete Anfangsaufgabe, nicht eine Liste.

If a field is genuinely empty for a given session, write "—" rather than omitting it.

## Why this exists

Three persistence layers run in parallel for this project: `CLAUDE.md` for project conventions, the auto-memory under `~/.claude/projects/.../memory/` for facts that Claude carries across sessions, and git commits for code changes. None of these capture the **narrative** of a session: why did we choose this order, what was almost decided differently, what is left undone. The journal fills that gap. It is human-readable, in-repo, and visible to all contributors — including future Claude sessions that read it on startup.

---

## 2026-12-25 — Add epics and user stories of researchers and reviewers

**Ziel:** Give the specification epics and user stories that start from research and reviewing, following Scholar-Centred Design.
**Erledigt:** Added US-01 to US-11 with three personas to [[specification#Epics und User Stories]], derived from the editorial pages, [[exploration]] and [[workflow]]. The state of each story was read from code, templates and pages. No test or build was run.
**Entscheidungen:** R1 to R19 keep their wording and IDs as functional requirements, because tests, code and [[parity]] refer to them. The new section has no number, so existing section anchors stay valid.
**Offen:** All stories are agent proposals, and no occasion for their adoption by researchers is documented. The largest gaps are the comparison of two editions question by question and the way from a questionnaire answer to its passage in the review. The lists of wanted and assigned projects under `pages/` contradict each other in places.
**Nächster Einstieg:** Editorial check of `pages/reviewers/projects-for-review.xml` against `pages/projects-currently-under-review.xml`.

## 2026-12-11 — Clean up dead code, tighten and speed up tests, and curate documentation

**Ziel:** Remove obsolete files and WeasyPrint remnants left after the Issue #7 switch to `i-d-e/ride`, refactor the test suite to eliminate redundant full-corpus parses and low-value tests, and align the core documentation with the actual codebase.
**Erledigt:** Removed `mockup/`, unused `static/images/logo-ide-grey.png`, spec-only `config/element-mapping.yaml` (0 runtime callers) with `tests/test_element_mapping.py`, trivial `tests/test_model.py`, empty local dirs, unused helpers in `src/_corpus.py`, redundant `pdf_available` flags across templates/renderers, and WeasyPrint-only `@bottom-left`/`@bottom-right`/`string-set` rules in `static/css/ride.css`. Fixed `scripts/parity.py` to validate external `i-d-e/ride` TEI/PDF links and wired `RIDE_ROOT` into the six Tier-1 discovery scripts. Refactored `tests/conftest.py` (`corpus_reviews` derives from `corpus_parsed`, added session `jinja_env`), cached RelaxNG/Schematron compilation in `src/validate.py` and `tests/test_pages_schema.py`, merged `test_css_tokens.py` into `test_css_contract.py`, and migrated corpus-looping tests (`test_validate.py`, `test_js_modules.py`, `test_parser_review.py`, `test_parser_datasets.py`, `test_parser_assets.py`, `test_render_oai_pmh.py`) to shared session fixtures. Curated `README.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `docs/url-scheme.md`, `src/README.md`, `static/README.md`, `.github/workflows/build.yml`, and the full `knowledge/` folder (`INDEX.md`, `architecture.md`, `pipeline.md`, `specification.md`, `interface.md`, `exploration.md`, `workflow.md`, `parity.md`, `oai-pmh-statisch.md`, `teicrafter-pilot.md` marked historical), deleted the absorbed `knowledge/entscheidungsvorlage-editorial-dataviews.md`, and regenerated `knowledge/data.md` and `knowledge/schema.md` against the 119-review `i-d-e/ride` corpus (including Issue 23).
**Entscheidungen:** Deleted `config/element-mapping.yaml` because `src.build` never loaded it and `templates/html/partials/render.html` is the single real dispatcher. Deleted `knowledge/entscheidungsvorlage-editorial-dataviews.md` with Human User approval after verifying all decisions were absorbed. Kept standard browser `@media print` rules in `static/css/ride.css`.
**Offen:** Await editorial feedback on Issues #7 and #8; once decided, wire `questionnaire-{se,tc,te}-extended.xml` for Text Collections factsheet labels/help texts.
**Nächster Einstieg:** Integrate editorial feedback from Issues #7 and #8 (extended questionnaire XMLs, wordcloud/`metadata.yaml` paths in `i-d-e/ride`).

## 2026-12-11 — Read published TEIs and PDFs directly from i-d-e/ride (Issue #7)

**Ziel:** Stop duplicating published TEI files and PDFs in `ride-static` as requested in Issue #7, read the corpus directly from the sibling `i-d-e/ride` checkout, drop WeasyPrint PDF generation, and identify every concrete upstream issue before replying to the editors.
**Erledigt:** On branch `issue-7-ride-data-source`, switched `src/_corpus.py`, `src/build.py`, `src/validate.py`, `src/render/issues_config.py`, and the six Tier-1 discovery scripts to read `../ride/issues/issue{NN}/{slug}/{slug}-tei.xml` directly while keeping local draft review bundles and fallback `issues/{N}/metadata.yaml` working. Removed the copied `issues/*/reviews/*-tei.xml` files, removed `src/render/pdf.py`, `tests/test_render_pdf.py`, the `weasyprint` dependency (`pyproject.toml`, `uv.lock`), the GTK apt step, and the ineffective `timeout: 1800000` line in `.github/workflows/build.yml`. Review pages, factsheets, and MARCXML `856 $u` now link directly to the raw TEI XML and PDF files in `i-d-e/ride`. Verified against a temporary patched copy of `i-d-e/ride` `master` (`f6e3d4e`, 119 reviews including Issue 23 `heldenplatz` + 3 local drafts): all 119 PDFs and TEIs link directly to `i-d-e/ride`, and `site/` without figures shrinks to 46.7 MB (~500 MB with figures, down from ~846 MB).
**Entscheidungen:** Kept this refactor on branch `issue-7-ride-data-source` rather than `main` because `i-d-e/ride` `master` currently contains four hard build blockers that would break the live Pages deploy: malformed XML in `issue20/schopenhauer/schopenhauer-tei.xml` (line 16) and `issue21/editorial/editorial-tei.xml` (lines 27 and 38), plus `xml:id`/DOI mismatches in `issue21/everynamecounts` (`ride.1.1` vs `10.18716/ride.a.21.1`) and `issue22/gaskell` (`ride.22.1` vs `10.18716/ride.a.22.4`). Kept `issues/{N}/metadata.yaml` as fallback until `i-d-e/ride` carries per-issue `metadata.yaml` files.
**Offen:** Reply to Issue #7 with the concrete upstream fixes needed in `i-d-e/ride` (plus missing `picture-8.png` in `issue23/heldenplatz` and `ride.6.9`, and the stray `.docx` in `issue15/transkribus/pictures/`), confirm the figure-hosting split and wordcloud/`metadata.yaml` placement, update `config/legacy-findings.json` once `i-d-e/ride` parses cleanly, then merge to `main`. Issue #8 (XSLT) stays separate for later.
**Nächster Einstieg:** Once `i-d-e/ride` fixes the four TEI files, re-run `pytest`, `scripts/check_legacy.py` (refreshing baseline paths to `issues/issue{NN}/...`), and merge `issue-7-ride-data-source` into `main`.

## 2026-11-10 — Close the content, OAI and query-address gaps the parity check left

**Ziel:** Take over the six published contributions missing from the corpus, serve OAI-PMH as the live endpoint does, and answer `/?s=` and `/?p=`.
**Erledigt:** The five issue editorials and the OpenRefine review are in the corpus, copied unchanged from the issue folders of `i-d-e/ride`; the issue 21 editorial comes from its last well-formed revision ([[parity#Contributions taken over from i-d-e/ride (2026-11-10)]]). Editorials render with "By", without factsheet and outside the reviewer list. The OAI snapshot now holds all three live formats in the live identifier form, a routes table, a Static Repository file and the request router `docs/oai-router/` with tests ([[oai-pmh-statisch#Implementation of the snapshot and the router (2026-11-10)]]). The home page answers `/?s=` through the search and `/?p=` through the recorded post map. Against local builds the full check moved from 111 to 117 joined contributions, from 31 to 24 unanswered sitemap URLs, from one to three OAI formats, and now matches the field contract for 111, 108 and 108 of 116 live records per format; 268 of 291 recorded shortlinks resolve. The Pages deployment of 5dc0436 timed out while syncing files; the deploy step now waits thirty minutes.
**Entscheidungen:** Editorials are recognised by the numbering `ride.{N}.0` instead of a new page type. Lists carry no `resumptionToken`, because they are complete. The router stays copy-ready in the repository, since running it needs a host outside GitHub Pages.
**Offen:** Router deployment and the proxy in front of the domain (issue #6). The upstream issue 21 editorial is not well-formed. The live endpoint mislabels ride.21.1 as ride.1.1. Browser behaviour of the home-page scripts was checked by tests only, not in a browser.
**Nächster Einstieg:** After the push and a successful deploy, run `uv run python scripts/parity.py --full` against the deployed site.

## 2026-11-10 — Measure parity with the live site and close what it found

**Ziel:** Inventory what ride.i-d-e.de offers readers and machines, build a repeatable parity check against it and implement the technically clear gaps.
**Erledigt:** `scripts/parity.py` with a cached, one-request-per-second fetcher compares both sites by DOI, per review and per URL, and runs contract tests for OAI-PMH, feeds, sitemap and the eXist listings ([[parity]]). Its first full run against the deployed build 8125ba6 joined 111 of 117 live review pages and measured, among others, equal paragraph sets in 103 of 111 reviews, equal paragraph text in 63, and no static answer for 107 of 295 live sitemap URLs and all 357 live tag URLs. It exposed three parser defects: bodies opening with an epigraph or paragraph dropped every following `<div>`, leaving commedia, whistler, bdmp, wba and ps nearly empty; whitespace at the edges of `<emph>`, `<hi>` and `<ref>` was lost and fused words; paragraphs made only of a list or code figure lost their `#pN` anchor. All three are fixed with real-corpus tests. Review redirects now come from the live sitemap (`config/legacy-urls.json`, recorded by the check), the TEI address of record and the file stem, and WordPress tag archives redirect to the static tag pages. Against a local build with these changes the same run measures 109 equal paragraph sets, 83 equal paragraph texts, 31 unanswered sitemap URLs and 0 unanswered tag URLs.
**Entscheidungen:** DOI is the join key, because external services resolve it and both sites print it. Text equality compares word sequences after Unicode and case folding, so typography does not count and a lost space does. The legacy URL table is committed evidence, because the live site will not stay available. Unconsolidated WordPress tags redirect to the tag overview instead of a 404.
**Offen:** The remaining differences are classified in [[parity]] and the editorial questions in [[workflow#Offene Redaktionsentscheidungen]] (items 7–10). The OpenRefine review (ride.19.3) and five issue editorials are published live and present in `i-d-e/ride`, but not in this corpus. PDFs were not built locally; the deployed PDFs were checked for reachability only. The DOI landing URLs were not checked at DataCite.
**Nächster Einstieg:** After the push, rerun `uv run python scripts/parity.py --full` against the deployed site and compare with the local measurement above.

## 2026-11-10 — Repair the failed deployment check at the image resolver

**Ziel:** Find the cause of the failed run for 36058ae and repair it at the root without weakening the legacy check.
**Erledigt:** The run log names three unresolved figures (ride.9.5 picture-1/-2, ride.16.2 picture-6). The TEI cites `.png`, the picture checkout stores `.PNG`. Windows resolved them case-insensitively, so the local verification of 2026-10-17 passed while the Linux runner failed. The resolver now matches the directory listing, exact name first, an unambiguous case-only match second. A real-corpus regression fails against the previous resolver on Windows and passes now. Full suite, Ruff and the Pagefind bootstrap test pass. A build against an export of the CI picture revision 6e592d0 copies every figure and `scripts/check_legacy.py` passes. Compared with the deployed e9820fc, the delivery adds the figure files of eight historical reviews, which the deployed pages still hotlink from the old WordPress host.
**Entscheidungen:** Correct the resolver rather than the TEI or the sibling repository, because both are outside this repository's write scope and the TEI keeps its published wording. The legacy check and its baseline stay unchanged.
**Offen:** PDFs and the ODD/RNG synchronization step were not run locally (no GTK, no Java); the hosted run after the push is the remaining check. Directory-name case still relies on the filesystem; CI reports no such case.
**Nächster Einstieg:** After the push by the coordination, confirm the run passes and the public build-info names the new commit.

## 2026-11-10 — Record the pushed maintenance and the failed deployment

**Ziel:** Bring the publication state of the maintenance of 2026-10-17 up to date without rewriting the dated entries below.
**Erledigt:** Checked git and the public preview. b009379 and 4ece614 reached origin/main with the merge 36058ae, pushed on 2026-10-31. The entries of 2026-10-17 that call the maintenance local and unpublished describe the state before that push.
**Entscheidungen:** Keep the entries of 2026-10-17 unchanged as provenance.
**Offen:** The build run for 36058ae on 2026-10-31 failed at the step "Check legacy diagnostics and resolved images", so the deploy job was skipped. On 2026-11-10 the preview at i-d-e.github.io/ride-static still served the build of e9820fc from 2026-10-23 (footer `data-commit`), which does not contain the maintenance commits. The cause is unexamined, because the run log needs an authenticated GitHub account.
**Nächster Einstieg:** Unchanged, wait for a new explicit assignment.

## 2026-10-17 — Correct the remaining extension documentation

**Ziel:** Close the confirmed YAML-only documentation contradiction within the bounded coordination assignment.
**Erledigt:** Checked the renderer, dispatcher macros and mapping tests. Corrected CONTRIBUTING, the Element-Mapping glossary and the matching stakeholder paragraph in architecture, plus the directly related module descriptions. Presentation changes now consistently name the template/CSS implementation and the tested YAML reference. The earlier technical-maintenance closure had missed these current statements and was too broad.
**Entscheidungen:** Preserve runtime code, templates, YAML data and the research corpus. Keep the dated maintenance entry below as provenance, qualified by this correction. ACTIVE-WORK and Erledigt-Log remain with coordination for this round.
**Offen:** The maintenance remains local and unpublished. Earlier native-PDF, repository-formatting and editorial/institutional boundaries are unchanged. This documentation correction supplies no new claim of full product acceptance.
**Nächster Einstieg:** Wait for a new explicit assignment. No automatic backlog continuation.

## 2026-10-17 — Close independent maintenance and wait for editorial input

**Ziel:** Recheck the actual open findings, close independently actionable technical work and leave a maintained waiting state.
**Erledigt:** Corrected historical picture-directory aliases and extensionless Anemoskala references without changing TEI. Preserved the missing original larepubblica figure with its origin and checksum. A full validated build against fresh picture revision 6e592d06972ae30bf8b4e5af064f15a8409123bc resolves every review image. Existing ODD context and identifier-type rules now execute through ISO Schematron. The diagnostic baseline and CI comparison detect additional inherited warnings and unresolved pictures. Build reports record actual build time and external-picture provenance. Corrected rendering instructions, stale pilot findings and the unsupported OAI-retirement premise. Closed issue #4 after live checks of its implemented pages and XML outputs; #6 already carries its unresolved OAI dependency.
**Entscheidungen:** Keep the existing script-pipeline regime, dependencies and research corpus. Execute the bounded existing Schematron profile rather than imposing the conflicting author-email assertion. The warning baseline records observations and grants no editorial acceptance. Leave the older local picture checkout untouched; verification used an isolated fresh checkout. This maintenance is committed locally; the previous public preview remains the deployed release.
**Offen:** Editorial acceptance, confidential preview and release ownership, institutional DataCite/DOAJ/OAI handover and the remaining ODD assertions need their documented decisions. The complete locked Python suite passed with only the native-PDF tests skipped for unavailable Windows system libraries. Ruff and formatting of all changed Python files pass; the existing whole-repository formatting differences remain outside this repair. No fresh hosted CI or PDF visual acceptance was performed for this maintenance.
**Nächster Einstieg:** Wait for an explicit follow-up, such as publishing this maintenance or implementing confirmed editorial requirements. No monitoring or automatic wake-up.

## 2026-10-17 — Deploy the verified preview and check it live

**Ziel:** Publish the reviewed repair on the operator's explicit instruction and verify search, internal links and sitemap on the public preview.
**Erledigt:** Published the existing repair commits unchanged and deployed the preview through [the successful Actions run](https://github.com/i-d-e/ride-static/actions/runs/39053301994). Hosted schema, lint, Python, search-bootstrap, PDF, index and deployment steps passed. Public build-info identifies the repair revision. Live browser checks found the German review from the English homepage and the English review from the German page, opened both targets and followed the corrected Editorial link. The HTTP audit confirmed complete sitemap addresses, editorial coverage, working selected destinations and the common published-review search index.
**Entscheidungen:** Normal Git HTTPS was unreachable. The authenticated GitHub Git-data API transferred the same trees and commits with hash equality checks before a non-force fast-forward. The existing public example scope and canonical-site notice stay intact.
**Offen:** Existing legacy schema and image findings and historical tagged-PDF fallbacks remain. Protected editorial access, human release roles and institutional metadata handover retain their separate scope. The current preview publication required no further authorization after the direct instruction.
**Nächster Einstieg:** Use the live preview for the next expressly commissioned editorial or independent content review.

## 2026-10-17 — Repair search and deployment URLs

**Ziel:** Implement the bounded search, internal-link and sitemap repairs authorized after the process review.
**Erledigt:** Reproduced the defects before correction. Shared render-time URL resolution now covers all homepage widgets and TEI/Markdown editorials. Sitemap discovery shares editorial precedence with rendering and requires absolute deployment URLs. The Pagefind adapter loads its actual generated UI, with a pinned CLI version, readable results and a working no-JavaScript browsing fallback. Real browser searches and output checks exercise both deployment forms. A single language-neutral Pagefind index satisfies the existing all-review search requirement without rewriting content languages. The reverse-language browser check exposed why merging independently stemmed language indexes was insufficient. The final narrow browser case also exposed an overflowing long result excerpt, corrected at the flex item and rechecked.
**Entscheidungen:** Retain the existing static architecture and prepared-TEI entrance. Use the current GitHub Pages preview origin through the existing base-URL option. Protected preview, editorial release roles, institutional metadata policy and deployment remain outside this local repair.
**Offen:** Native PDF tests remain skipped for unavailable system libraries. A fresh remote fetch failed on connectivity, and no hosted CI or deployment was run. Human acceptance and institutional workflow decisions remain open.
**Nächster Einstieg:** Review the local repair through a real title search and the corrected editorial link before any separately authorized deployment.

## 2026-10-17 — Review the publication process and public preview

**Ziel:** Assess the existing publication system and editorial process as a decision basis, without implementing further product changes.
**Erledigt:** Recorded the source-bound analysis in [the dated process review](../snapshots/process-review-report-2026-10-17.md). Fresh tests and validated production and preview builds passed within the stated runtime limits. Public browser checks reproduced broken search and a deployment-prefix link failure. The report separates these defects from missing confidential preview, human release responsibility and external metadata handover.
**Entscheidungen:** Preserve the static architecture and the completed build-filter correction. Propose bounded functional repairs and an editorial operating agreement. Keep legacy OAI continuity evidence-dependent because later public corrections qualify the older retirement recommendation.
**Offen:** Operator acceptance and authorization of recommendations, protected hosting and release roles, actual DataCite/DOAJ/OAI procedures. Native PDF generation and the complete locked CI environment were not rerun locally.
**Nächster Einstieg:** Take the operator's selected decision object from the report and define its concrete acceptance case before implementation.

## 2026-10-17 — Include editorial TEI pages in build triggers

**Ziel:** Make changes to the regular editorial TEI sources under `pages/` trigger the existing build workflow.
**Erledigt:** Added the missing source-directory filter. Regression tests reproduce the omission before the fix and cover every actual editorial page plus documentation-only exclusions afterward. Existing page schema, parser and rendering checks, Ruff and the offline manifest/lock check pass. The trigger contract is documented in [[pipeline#Re-deployment flow]].
**Entscheidungen:** Retain the single workflow and its existing publication boundaries. The test checks the current positive literal and directory filters, without introducing a general GitHub pattern engine or changing dependencies.
**Offen:** Tests used the existing host Python packages rather than a newly synchronized locked environment. Hosted trigger execution, native PDF generation and deployment were not exercised. Existing formatting debt remains outside this bounded change.
**Nächster Einstieg:** Independently review the local workflow and regression-test diff before any separately authorized push or deployment.

## 2026-08-23 — Öffentliche Pages-Vorschau der drei Self-Audits freigegeben

**Ziel:** Die drei fachlich gekennzeichneten Self-Audits als direkt erreichbare RIDE-Workflowbeispiele auf GitHub Pages bereitstellen.
**Erledigt:** Der Pages-Build rendert die drei freigegebenen Drafts mit Review, Factsheet, TEI und PDF. CI und Deployment liefen erfolgreich; alle zwölf Artefakt-URLs sowie der Draft-Index antworten öffentlich. Die visuelle Browserprüfung bestätigte Layout, Artefaktnavigation und Draft-Kennzeichnung. Der dabei sichtbare falsche Hinweis auf ausschließlich lokale Nutzung wurde im aktuellen Stand korrigiert. `noindex` und die Trennung von Issue-Listen, Suche, Feeds, Sitemap, OAI-PMH, Korpusdaten und Redirects bleiben erhalten. README, Pipeline, Workflow und URL-Vertrag beschreiben die öffentliche Beispielvorschau sowie die tatsächliche statische OAI-Ausgabe.
**Entscheidungen:** Die drei Self-Audits dürfen öffentlich als Workflowbeispiele erscheinen. Vertrauliche künftige Reviews bleiben im privaten Redaktionskontext und benötigen weiterhin einen geschützten Vorschaukanal. Wenn WeasyPrint 69 bei historischen Tabellen ausschließlich an PDF-Struktur-Tags scheitert, erzeugt der Build die vollständige PDF ohne Tags und meldet den Fallback; andere PDF-Fehler bleiben blockierend.
**Offen:** Die tatsächliche externe Nutzung des bisherigen OAI-Endpunkts bleibt ungeklärt. Für vertrauliche Reviews fehlen weiterhin ein geschützter Hosting-Kanal und eine festgelegte Freigabeverantwortung.
**Nächster Einstieg:** Den geschützten Vorschaukanal für vertrauliche Reviews anhand der in [[pipeline#4. Pre-Publication Preview (Staging)]] festgehaltenen Grenzen konkretisieren.

## 2026-08-23 — Vollständigen Draft-Prüfpfad überarbeitet und verifiziert

**Ziel:** Die drei Self-Audits als nachvollziehbaren redaktionellen Übungsfall vom Review-Bundle bis zu Reviewseite, Factsheet, TEI und PDF ausarbeiten und den Ablauf im Repository dokumentieren.

**Erledigt:** Reviewseite und Factsheet besitzen nun eine gemeinsame Artefaktnavigation. Das Factsheet ordnet Metadaten, Beteiligte und Fragebogenantworten als prüfbare Gruppen; unbeantwortete Fragen werden ausdrücklich ausgewiesen. Der PDF-Drucksatz wurde für Titel, Abstract, Text, Abbildungen, Referenzen und Seitenfuß überarbeitet und für die drei Drafts visuell geprüft. Die README führt den vollständigen lokalen Übungsablauf und den Vergleich mit einem veröffentlichten Review auf. Der portable CI-Draft-Build einschließlich eigenem Pagefind-Index, die DOI-Korrektur für `crowdsourcingwien` und die harte Prüfung doppelter DOI-Ausgabepfade sind umgesetzt. Die vollständige Suite besteht mit 732 Tests.

**Entscheidungen:** Review, Factsheet, TEI und PDF bilden in jeder Draft-Ansicht eine zusammengehörige Artefaktgruppe. Factsheets bleiben eigenständige HTML-Ansichten; die verlinkte TEI ist die vollständige Quelldatei und die PDF die vollständige Leseausgabe. Doppelte DOI werden als Build-Fehler behandelt, weil beide Reviews denselben Ausgabepfad beanspruchen würden.

**Offen:** Die fachliche Nutzerabnahme sowie Commit und Push stehen aus. Der vollständige historische Korpus baut, meldet aber weiterhin fehlende Bilddateien bei einzelnen Legacy-Reviews; die drei neuen Bundles sind davon nicht betroffen. Ein zugriffsgeschützter, dauerhafter Vorschaukanal ist weiterhin nicht eingerichtet.

**Nächster Einstieg:** Die drei Drafts über `/drafts/` fachlich abnehmen und erst danach die freigegebenen Änderungen committen oder veröffentlichen.

## 2026-08-22 — Drei Self-Audits und gemeinsamer Frontend-Workflow verifiziert

**Ziel:** teiCrafter, SZD-HTR und ZBZ-OCR-TEI als vollständige Draft-Reviews optimieren und denselben Bundle-, Build-, Factsheet- und PDF-Pfad prüfen.

**Erledigt:** Drei englische Self-Audits mit vollständigem Werkzeugfragebogen, eigener SVG-Abbildung, Wortwolke und PDF erstellt. Draft-ID-Vertrag, `figDesc`-Zugänglichkeit, dynamische Draft-Tests und mobile Umbrüche für Hashes und URLs ergänzt. Der Abschlussbericht in [[teicrafter-pilot]] dokumentiert Workflow, Befunde und Lösungswege. Der Build validierte 114 Dateien ohne Fehler; drei Drafts und drei PDFs wurden erzeugt. 727 Tests bestanden, zwei wurden übersprungen.

**Entscheidungen:** Self-Audits bleiben als nicht unabhängige Drafts gekennzeichnet und weisen agentische KI-Unterstützung sowie menschliche Verantwortung aus. Neue Draft-IDs folgen `draft.{lowercase-slug}`; inhaltlich relevante Grafiken führen einen kurzen `<figDesc>`.

**Offen:** Geschütztes Staging, ausführbare Schematron-Prüfung, Legacy-Bilder und -Schemahinweise, der historische DOI-Konflikt sowie die Fragebogen-zu-TEI-Strecke bleiben ungelöst. Die Review-Texte und ein möglicher Issue-Kommentar wurden noch nicht veröffentlicht.

**Nächster Einstieg:** Die drei lokalen Reviewseiten redaktionell lesen und danach über Commit, Push und den vorbereiteten Kommentar zu Issue #2 entscheiden.

## 2026-08-22 — Milestone 1: Review-Bundle bis PDF und CI verifiziert

**Ziel:** Den einfachen Ordner-zu-Build-Workflow technisch schließen und am teiCrafter-Pilot über Produktions-, Draft- und PDF-Pfad prüfen.

**Erledigt:** ODD und Relax NG reproduzierbar konsolidiert, lokale Schemaquelle im Build korrigiert, neue Bundles strikt validiert und Bundle-Assets als harte Fehler behandelt. Build-Fehler liefern einen nicht erfolgreichen Exit nach dem Diagnosebericht. Der gesperrte uv-Stack, Ruff, CI-Schema-Gate, getrenntes Draft-Artefakt und Draft-PDF-Pfad sind eingerichtet. Der vollständige Pilot-PDF wurde gerendert und visuell geprüft; dabei gefundene Asset- und Print-CSS-Fehler sind behoben.

**Entscheidungen:** `schema/ride.odd` ist die bearbeitbare Quelle, `schema/ride.rng` deterministisches Generat. Der historische Flat-File-Korpus behält Warnungen für bestehende Drift und fehlende externe Bilder; neue Bundles folgen dem aktuellen Vertrag strikt. Die CI publiziert ausschließlich freigegebene Reviews und hält Draft-Vorschauen in einem separaten Artefakt.

**Offen:** Ein zugriffsgeschützter Vorschaukanal für externe Beteiligte, die Freischaltungszuständigkeit, die Legacy-Bildmigration und die vorgelagerten LimeSurvey-Schritte bleiben außerhalb des geschlossenen technischen Bundle-Pfads.

**Nächster Einstieg:** Den fachlichen Self-Audit und die daraus abgeleiteten teiCrafter-Verbesserungen priorisieren; anschließend den Pilot-Bundle als Review-Arbeitsstand committen und den CI-Artefaktlauf im Remote-Repository prüfen.

## 2026-08-22 — Review-Bundle und lokaler Draft-Workflow umgesetzt

**Ziel:** Den teiCrafter-Pilot als vollständiges Review-Bundle ablegen und den Ablauf vom Ordner bis zur lokalen Vorschau automatisieren.

**Erledigt:** Bundle-Erkennung, lokale Bildauflösung, automatische Wortwolke und Draft-Status im TEI-Domänenmodell implementiert. Der normale Build schließt Drafts aus allen Publikationsausgaben aus; `--include-drafts` erzeugt Reviewseite und Factsheet mit Kennzeichnung. Der teiCrafter-Pilot liegt nun als `review.xml` mit `pictures/` vor. Die vollständige Suite bestand mit 704 Tests und 2 umgebungsbedingten Überspringungen.

**Entscheidungen:** `revisionDesc/@status` ist die einzige Workflowquelle für `draft` und `published`. Neue Bundles führen ihre Bilder im Review-Ordner und erzeugen ihre Wortwolke im Site-Output. Das Flat-File-Format, externe Legacy-Bilder und committierte Legacy-Wortwolken bleiben kompatibel.

**Offen:** Ein geschützter gemeinsamer Staging-Dienst, der lokale Windows-PDF-Stack, der Relax-NG-Korpusdrift und die mögliche Migration der Legacy-Bilder bleiben ungelöst. Ein Draft in einem öffentlichen Git-Repository ist über die Quelldatei zugänglich.

**Nächster Einstieg:** Die lokale teiCrafter-Draft-Vorschau fachlich prüfen und anschließend die Commit-Grenze für Pilot, Workflow-Code und Dokumentation festlegen.

## 2026-08-22 — teiCrafter-Self-Audit durch den vollständigen Review-Workflow geführt

**Ziel:** Einen englischen teiCrafter-Pilot nach den RIDE-Werkzeugkriterien anlegen und Review-TEI, Fragebogen, Abbildung, Wortwolke, Build und lokale Vorschau gemeinsam prüfen.

**Erledigt:** Self-Audit mit vollständiger Werkzeugtaxonomie, rechtefreier Workflowgrafik und reproduzierbarer Wortwolke ergänzt. HTML-Build mit Reviewseite und Faktenblatt verifiziert; vollständige Testsuite 698 bestanden, 2 übersprungen. Wachstumsfeindliche Korpuszählung in `test_validate.py` sowie falsche Wortwolken- und PDF-Vorschauangaben in der README korrigiert. Der kompakte Befund und die aktuelle Anleitung stehen in [[teicrafter-pilot]].

**Entscheidungen:** Der Pilot liegt im rollenden Werkzeug-Issue 19 und bleibt durch Titel, Kommentare, Platzhalter-ID und Platzhalter-DOI eindeutig als nicht publizierbarer Self-Audit markiert. Geschützte Hersch-Daten werden nicht übernommen; die Abbildung dokumentiert stattdessen den verifizierten Systemweg.

**Offen:** Ein Review verteilt sich weiterhin auf TEI, externes Bilder-Repository und Wortwolke. Draft-Vorschau ohne DOI, automatische Wortwolke, lokaler PDF-Stack, Staging/Freischaltung und die Aufgabe des getrennten Bilder-Repositories bleiben offen; sie sind in [[teicrafter-pilot#Offene Punkte]] abgegrenzt.

**Nächster Einstieg:** Die redaktionelle Entscheidung zu einem gebündelten Review-Ordner und einem expliziten Draft-Status herbeiführen; anschließend den gewählten Bundle- und Vorschaupfad implementieren.

## 2026-07-17 — Drei Operator-Entscheide umgesetzt (Editorial-Boundary, Data-Views, OAI)

**Ziel:** Die drei entschiedenen Punkte aus dem Operator-Entscheid vom 17.07. umsetzen, Editorial-Boundary bereinigen, die questionnaires-View generator-nativ bauen, OAI stilllegen mit Snapshot-Export.

**Erledigt:** Editorial-Boundary nach Option 3 der Entscheidungsvorlage bereinigt. Die zwoelf inerten `content/*.md`-Fallbacks an TEI-gedeckten Slugs geloescht, die zwei Twins auf ihre TEI-Quelle konsolidiert, indem `pages/submission-guidelines.xml` nach `pages/reviewers/submitting-a-review.xml` und `pages/suggested-projects-for-review.xml` nach `pages/reviewers/projects-for-review.xml` verschoben wurden, damit die TEI-Seite an der `/reviewers/…/`-URL rendert, die Navigation und interne Links ohnehin nutzen. Die zwei Markdown-Twins geloescht, `<idno>` und interne `<ref>` der verschobenen Seiten auf die neuen URLs gezogen, Redirect-Stubs von den alten Flat-Slugs (`submission-guidelines`, `suggested-projects-for-review`) auf die neuen URLs ergaenzt, sodass keine bestehende URL bricht. Die questionnaires-View generator-nativ gebaut (`src/render/questionnaires.py`), eine HTML-Tabelle pro Criteria-Set mit einer Zeile pro Frage und korpusweiter Yes-Rate, orientiert an der Charts-View aber eine Ebene feiner, per `<!-- ride:questionnaires -->`-Marker in `content/data-questionnaires.md` substituiert wie der Charts-Block. Tests nach dem Muster der Charts-Tests ergaenzt (`tests/test_render_questionnaires.py`). OAI nach Option 1 des Machbarkeitsdokuments entschieden und in [[oai-pmh-statisch]] als Entscheid-Vermerk festgehalten; der Snapshot-Export existierte bereits (`write_oai_pmh` schreibt den vollstaendigen Dublin-Core-Recordsatz unter `/oai/`) und ist die archivierbare Form des Entscheids.

**Entscheidungen:**
- Editorial-Boundary Option 3 statt Option 1, weil die Prosa bereits in TEI vorliegt und Option 3 die stille Doppelpflege ohne Aenderung des Editiermodells entfernt; der Twin-Move haelt die TEI-Single-Source-Disziplin und erhaelt zugleich die Live-URL.
- Data-Views Option 2 (generator-native Markdown, keine Profil-Erweiterung), weil die generierte View ohnehin ein Build-Artefakt ausserhalb von TEI bleibt und ein TEI-Rahmen nur Uniformitaet gegen eine Profil-Erweiterung ohne Faehigkeitsgewinn kaufen wuerde.
- OAI Option 1 (Endpoint stilllegen, statischen Snapshot als dokumentierten Export behalten) wurde als redaktionelle Entscheidung festgehalten. Ob externe Harvester den früheren Live-Endpoint verwendet haben, wurde in dieser Session nicht verifiziert.

**Offen:** Die Aussenschritte zu OAI bleiben beim Operator, der Issue-Kommentar, die tatsaechliche Abschaltung des alten eXist-Endpoints unter `ride.i-d-e.de/apis/oai`, und der DOAJ-Weg (Dashboard-Upload vs. API-Push). Die uebrigen Redaktionsentscheidungen in [[workflow]] (Staging, DOI im Build, Freischaltungs-Mechanik, Bilder-Repo) unveraendert offen.

**Nächster Einstieg:** P2 Antwort-Matrix-Heatmap, oder die offenen Workflow-Redaktionsentscheidungen einarbeiten, sobald die Operator-Antworten vorliegen.

## 2026-07-14 — Drei offene Issues gesichtet, Page-Profil-Gate vervollstaendigt

**Ziel:** Die drei offenen GitHub-Issues (#2 Publikationsworkflow, #3 TEIisierung der WP-Seiten, #4 dynamisch generierte Seiten) abarbeiten, umsetzen was ohne Redaktionsentscheidung geht, den Rest als Frage zurueckgeben.

**Erledigt:** Issue-Texte ueber die oeffentliche GitHub-API geholt (gh nicht authentifiziert, `issues/` ist der Korpus, nicht die GitHub-Issues). Deckungsabgleich der drei Issues gegen den Ist-Stand: #3 ist bis auf `about`/`data/charts`/`data/questionnaires` als TEI umgesetzt (alle 16 WP-Editorialseiten der Liste haben `pages/**/*.xml`), #4 hat fuer alle zehn dynamischen Seiten einen statischen Ersatz ausser dem OAI-Endpoint, #2 ist in [[workflow]] dokumentiert und empfaengerseitig verdrahtet. Eine echte, nicht entscheidungsgebundene Luecke geschlossen: `tests/test_pages_schema.py` validierte per `glob("*.xml")` nur die acht Top-Level-Seiten, die acht verschachtelten (`about/`, `reviewers/`) blieben ungeprueft, obwohl `discover_pages()` sie per `rglob` rendert. Auf `rglob` umgestellt, Parametrize-IDs auf den POSIX-Relativpfad gezogen (Eindeutigkeit), alle 16 Seiten validieren gegen `ride-pages.rng`.

**Entscheidungen:** Keine der drei Issues eigenmaechtig weiter umgesetzt: der substanzielle Rest (Staging, DOI-im-Build, DOAJ-Weg, OAI-Stilllegung, Freischaltungs-Mechanik, Bilder-Repo) ist redaktionsentscheidungsgebunden und in [[workflow#Offene Redaktionsentscheidungen]] bereits festgehalten. `about` bleibt vorerst Markdown, weil die Build-Doku es bewusst als generator-native fuehrt und eine TEIisierung eine Design-/Redaktionsfrage ist, kein mechanischer Rueckstand.

**Offen:** Die sechs Redaktionsentscheidungen in [[workflow]] unveraendert offen. Ob `about` (echte Editorial-Prosa, noch Markdown) und die Data-View-Platzhalter `data/questionnaires`/`data/charts` im Sinne von #3 TEI werden sollen, ist als Operator-Frage offen.

**Nächster Einstieg:** Redaktionsantworten zu den Workflow-Fragen einarbeiten; danach P2 Antwort-Matrix-Heatmap.

**Ziel:** Die Workflow-Skizze der Projektpartnerin verifizieren, den Alt-Stack-Abloeseplan festhalten und alle Paritaetsluecken der statischen Site schliessen.

**Erledigt:** Drei Recherchen (ride-tech, ride-scripts, eXist-Live-Inventar) plus adversariale Web-Verifikation; Befunde und Abloesetabelle in [[workflow]]. Sechs Arbeitspakete umgesetzt: Amendments-Apparat (strukturierter Inline-Typ statt Passthrough, viertes Apparate-Panel), Identifier-Autoritaeten (ORCID/VIAF/GND, Normalisierung, JSON-LD), PDF-Fusszeilen (`@page`-Margin-Boxes), Korpus-Bibliographie-Export (`/data/ride-corpus.bib` + `.csl.json` als Zotero-Kanal), Wordcloud-Skript (deterministisch, Seed fixiert), Factsheet-Komplett (Hilfetexte als editierbares Markdown unter `content/factsheet-help/`, Select-Glosses, Compound-Review-Beschriftung). Issue-Comment-Text zum Workflow erstellt und nach Verifikation korrigiert.

**Entscheidungen:**
- DOAJ hat keinen OAI-Ingest (verifiziert); `oai_doajxml` ist ein Convenience-Export. Die DataCite-Registrierung laeuft ueber den Client der USB Koeln.
- Hilfetexte leben als GitHub-editierbares Markdown mit `## {Kriterium-ID}`-Abschnitten, nicht als zweite XML-Quelle; natives `<details>` ohne JS.
- Compound-Factsheets bleiben sequenzielle, pro Ressource beschriftete Bloecke statt Mehrspalten-Tabellen (Upgrade-Pfad kommentiert).
- Wordclouds sind ein Maintenance-Skript mit committetem Ergebnis, kein Build-Schritt.

**Offen:** Sechs Redaktionsentscheidungen in [[workflow]] (Staging, DOI im Build, DOAJ-Weg, OAI-Stilllegung, Freischaltungs-Mechanik, Bilder-Repo). Comment wird vom Operator gepostet.

**Nachtrag (gleiche Session):** `site.strings` ist verdrahtet, alle Label-Schluessel liegen kommentiert mit ihren Defaults in `content/strings.yaml` (Tippfehler-Schutz im Build, Vertragstest gegen die Templates); die Wissensdokumente sind auf den Feature-Stand nachgezogen (architecture, interface, pipeline, INDEX-Glossar mit Amendment, specification R19 Legacy-Paritaet).

**Nächster Einstieg:** Redaktionsantworten zu den sechs Fragen einarbeiten; danach P2 Antwort-Matrix-Heatmap.

---

## 2026-07-10 — Aufraeum-Arbeitsgang: Doku-Abgleich, Refactorings, Test-Konsolidierung

**Ziel:** Die Funde eines Drei-Lanes-Audits (Doku-Konsistenz, Code-Redundanz, Frontend/Tests) umsetzen, soweit sie eindeutig sind.

**Erledigt:** Doku auf den gebauten Stand gehoben (architecture/pipeline nennen jetzt alle drei Feeds, Explore-Outputs und die Stubs an den echten Legacy-Pfaden; interface.md traegt die Frontend-Entscheidungen vom Vortag als Vertrag; exploration.md auf Status partial; [[redirects-feeds]] in INDEX und CLAUDE.md verankert). Code-Refactorings: gemeinsamer Block-Walker `src/model/walk.py` ersetzt drei Kopien, OAI-Datestamps laufen ueber `feed._date_parts`, ein Issue-Sortier-Helper fuer navigation und aggregations, No-op `_figures_in_inlines` und `_common_ctx` geloescht, Explore-Beschreibung dynamisch statt hartkodierter Zahlen. CSS-Token-Bug behoben (undefinierte `--ride-border`/`--ride-bg-soft`/`--ride-space-5`, Chart-Rahmen und Gridlines rendern jetzt; Vertragstest test_css_tokens.py). Artikel-Footer als gemeinsames Macro. Test-Bootstrap in `tests/_shared.py` konsolidiert (ein Skip-Marker, Iteration via `iter_tei_files`, Modul-Level-`find_tei` skipt statt Collection-Error).

**Entscheidungen:**
- Die Reviewer-Byline bleibt in review.html und factsheet.html bewusst dupliziert; ein Macro braeuchte Reihenfolge- und place_name-Parameter und wuerde komplexer als die Duplikation.
- Explorer-Content-Metriken zaehlen jetzt auch Citation-`bibl`-Inlines mit (Nebenwirkung des gemeinsamen Walkers, inhaltlich korrekter).
- Nicht umgesetzt, weil entscheidungsbeduerftig: `SiteConfig.strings` (verdrahten oder entfernen), fehlendes Factsheet-Seiten-CSS (bewusst oder Luecke), Umzug von datasets.py aus parser/.

**Offen:** Die drei entscheidungsbeduerftigen Punkte aus dem Audit. WCAG-Vollaudit (N5), DOAJ-Frage bei der Redaktion.

**Nächster Einstieg:** Antwort der Redaktion zur DOAJ-Frage einarbeiten; danach P2 Antwort-Matrix-Heatmap.

---

## 2026-07-10 — Frontend-Haertung: Nav-Dropdowns, Resources-Tabelle, W3C-Validitaet

**Ziel:** Die beim Screenshot-Abgleich mit WordPress gefundenen Frontend-Maengel beheben und die HTML-Validitaet der Live-Seiten systematisch pruefen.

**Erledigt:** nav.js als Progressive Enhancement ueber den `<details>`-Dropdowns (exklusives Oeffnen, Outside-Click, Escape; ohne JS bleibt das native Verhalten). Resources-Tabelle auf kanonischen Titel als Link plus gedaempfte Credits-Zeile umgebaut; Korpus-Platzhalter "too many" (escher) gefiltert, Zugriffsdatum bleibt dem Factsheet vorbehalten. W3C-Nu-Validierung von sechs Live-Seitentypen; vier Fundklassen behoben: verschachtelte Anker in den References (bib_entry wrappt nur noch linkfreie Eintraege), mailto aus verschleierten Adressen (jetzt Text-Span), doppeltes main-Landmark plus leere thead-Zeile auf der Explore-Seite, Abstract-Heading h3→h2 (Outline-Sprung). Redundante banner/contentinfo-Rollen entfernt. Issue-Kommentar zu den Listing-Seiten (Punkte 1–6) nach drei Verifikationslaeufen finalisiert; OAI-Harvester-Recherche: kein Harvester nachweisbar, Verteilkanal ist DataCite, Befunde in [[redirects-feeds]].

**Entscheidungen:**
- Die interface.md-§12-Festlegung "Dropdown ohne eigenes JS" wurde revidiert: native `<details>` kennen einander nicht, exklusives Oeffnen braucht die kleine additive Schicht.
- E-Mail-Adressen erscheinen nur noch als verschleierter Text; ein mailto aus der verschleierten Form war ungueltige URL und toter Link zugleich.
- bib_entry wrappt Eintraege mit eigenem Inline-Link nicht mehr (Korpus-Bibls wiederholen ihr Target als Inline-Ref).

**Offen:** WCAG-Vollaudit (N5) als eigener Arbeitsgang. DOAJ-Ingestion-Frage (Pull vs. Upload) liegt bei der Redaktion.

**Nächster Einstieg:** Antwort der Redaktion zur DOAJ-Frage einarbeiten; danach P2 Antwort-Matrix-Heatmap.

---

## 2026-07-10 — WordPress-Paritaet: Legacy-Redirects und RSS-2.0-Feed

**Ziel:** Die dynamisch generierten WordPress-Seiten gegen die Static-Site abgleichen und die Quick Wins schliessen (Redirects der Listing-Seiten, RSS-Feed).

**Erledigt:** Fünf Redirects für die alten WP-Listing-Pfade (Charts zweimal mit Chart-Anker, by-tag, reviewed-resources, list-of-reviewers) in `EDITORIAL_REDIRECTS`; Redirect-Stubs tragen jetzt zusätzlich `location.replace()`. RSS-2.0-Renderer als Geschwister von feed.py (gleiche Einträge, gleiche `tag:`-Identifier), Autodiscovery für beide Feeds in base.html, E2E-Pfade gepinnt. Live-Probe der laufenden WP-Site (Apache/Debian, `/feed/` als kanonische Abo-URL, OAI-Endpoint antwortet real); daraufhin Feed-XML-Kopien an den alten Pfaden `/feed/`, `/feed/rss/`, `/feed/atom/` (`LEGACY_FEED_ALIASES`). Recherche-Evidenz und Begründungen als Vault-Doc [[redirects-feeds]]; URL-Vertrag ergänzt.

**Entscheidungen:**
- Meta-Refresh mit Delay 0 bleibt der tragende Redirect-Mechanismus (Google wertet ihn als permanent, WCAG-2.2.1-konform); JS-replace nur additiv.
- RSS-guid ist der Atom-`tag:`-Identifier mit `isPermaLink="false"`, damit Reader beide Feeds deduplizieren; Entity-Escaping statt CDATA; kein `ttl`.
- Alte Feed-URLs bekommen keine HTML-Stubs (Reader parsen kein Meta-Refresh), sondern Kopien der Feed-XML; bewusster Kompromiss mit Content-Type-Decke (`text/html`), Upgrade-Pfad sind echte 301 auf Server-Ebene beim Domain-Umzug.

**Offen:** OAI-Frage wer den live antwortenden Endpoint harvestet (Snapshot vs. dünner Proxy). Nachtrag am selben Tag: Apache wird abgeschaltet (Redaktionsentscheidung), RDF-Feed auf Wunsch doch gebaut (rdf.py, volle WP-Parität), drei adversariale Verifikationsläufe haben die Content-Sniffing-Aussage geschärft (Miniflux/FreshRSS gaten auf Content-Type, nur .xml-URLs bewerben), Details in [[redirects-feeds]]. Zweiter Nachtrag: Issue-Kommentar zu den Listing-Seiten (Punkte 1–6) verifiziert (Live-Check aller Ziele und Stubs bestanden; Redirect-SEO-Aussagen abgeschwächt, Signaltransfer schwächer als 301 und nur für Google belegt) und Harvester-Recherche gelaufen — kein OAI-Harvester nachweisbar, Metadaten fliessen über DataCite (ZB MED) nach OpenAIRE, offen nur der DOAJ-Mechanismus (Pull vs. Upload), Befunde in [[redirects-feeds]].

**Nächster Einstieg:** DOAJ-Ingestion-Frage bei der Redaktion einholen; danach weiter mit P2 Antwort-Matrix-Heatmap.

---

## 2026-07-10 — Refactoring in zwei Wellen: Contracts, Frontend-Angleichung, Realkorpus-Tests, READMEs

**Ziel:** Repo-weiter Refactoring-Durchgang ohne Verhaltensänderung; drei Audits (Pipeline, Frontend, Doku), Umsetzung in zwei parallelen Agent-Wellen.

**Erledigt:** Contracts zentralisiert (`review_url`, `base_ctx` in render/html.py), toter Code entfernt (corpus-stats.json, og-Slot, tooltip.js-Stub), Explore-Frontend angeglichen (Styles in ride.css auf Tokens, explore.js als ES-Modul, geteiltes clipboard.js). Doku auf Code-Wahrheit gebracht (staging.md-Leichen, element-mapping als spec-only, `/data/explore/` im URL-Vertrag, CONTRIBUTING auf TEI-Default). Tests auf gemeinsame Realkorpus-Fixtures in conftest.py umgestellt, AP7-Explorer-Tests, explorer.json-Contract, Build-E2E-Smoke; READMEs für scripts/, src/, config/, static/, tests/.

**Entscheidungen:**
- Wordcloud-PNGs gelten als vendored Source-Assets (kein Generator im Repo, dokumentiert in architecture.md).
- Synthetische Test-Builder nur noch als dokumentierte Pure-Function-Ausnahmen; Randfälle per `dataclasses.replace()` auf echten geparsten Reviews.
- explorer.py und factsheet.py behalten eigene URL-Konstruktion (abweichende Contracts); D3 bleibt Vollbundle bis realer Performance-Druck.

**Offen:** Explore-Ausbau (P2, P4–P7, Story-View AP6; E1–E4, E6, E7, E9). Staging-Entscheidung, CI-Doc-Drift-Politik, fünf menülose TEI-Seiten, submission-guidelines-Doppelung.

**Nächster Einstieg:** P2 Antwort-Matrix-Heatmap je Kriterien-Set; die AP7-Testbasis dafür liegt.

---

## 2026-06-25 — Explorations-Seite: Plan plus erster interaktiver Explore-View

**Ziel:** Klären, was der Korpus an explorierbarem Potenzial hergibt, und einen ersten interaktiven View bauen.

**Erledigt:** Konzept als Vault-Doc [[exploration]] (sieben tragende Vis P1–P7, Forschungsfragen-Katalog, Narrativ-Konzept, Plan AP1–AP7), destilliert aus zwei adversarischen Durchläufen gegen den echten Korpus. View 1 live: `/data/explore/` mit Facetten-Browser (P1, Beeswarm plus Crossfilter) und Issue-Timeline (P3); Datenbasis src/render/explorer.py, D3 v7 vendored.

**Entscheidungen:**
- E0: D3 v7 vendored (kein CDN, kein npm), Scrollytelling später über scrollama; der Ästhetik-Anspruch verlangt eine etablierte Engine.
- E8: Kern zuerst (P1–P3 plus Narrativ-Etappen 1–4), Rest additiv.
- set_slug als Pflicht im Dump, keine globale Ja-Quote; die Set-Leitplanke lebt in der Vis statt als Erklärtext.

**Offen:** P2, P4–P7, Ressourcen-Inventar und der Story-View ungebaut; AP7-Tests fehlen; E1–E7, E9 offen. Volltext-Forschungsfragen brauchen erst Textanalyse.

**Nächster Einstieg:** AP7-Tests für explorer.py, dann P2 Heatmap je Set.

---

## 2026-06-24 — Editorial-URLs hierarchisch (URL-Schema v2)

**Ziel:** Editorial-Seiten spiegeln ihren Navigationsbereich in der URL (`/about/editorial/`), wie vom IDE-Gegencheck angeregt.

**Erledigt:** `discover_pages` rekursiv, der Slug ist der Pfad unter pages/; navigation.yaml, Footer, Redirects und url-scheme.md (v2) nachgezogen, live auf GitHub Pages verifiziert. Nav-Guard-Test prüft jede navigation.yaml-URL gegen die real gebauten Slugs.

**Entscheidungen:**
- Bereichszuordnung aus navigation.yaml, Slug-Quelle ist der Dateipfad; ein Ableiten zur Render-Zeit hätte eine Render-Kopplung erzeugt.
- Aggregationsseiten bleiben flach (eigener Renderpfad); keine Flach-zu-Hierarchie-Redirects, die flachen Slugs liefen nie unter ride.i-d-e.de.

**Offen:** Fünf menülose TEI-Seiten liegen flach, Bereichszuordnung redaktionell offen; echte Doppelung submission-guidelines und suggested-projects-for-review gegen ihre Markdown-Pendants; `content/*.md` mit TEI-Entsprechung ist nach dem Cutover toter Fallback mit Slug-Doppelpflege.

**Nächster Einstieg:** Bereichszuordnung und Doppelung nach dem Gegencheck der Kolleginnen klären.

---

## 2026-06-24 — knowledge-Vault-Refactor: Auflösung, Code-Audit, Quantitäten-Politik

**Ziel:** Den knowledge-Vault aufräumen, Drift gegen den echten Code korrigieren, leise veraltende Mess-Quantitäten entfernen.

**Erledigt:** AGENTS.md-Duplikat und KI-Bild gelöscht (Mermaid-Diagramm stattdessen); staging.md nach pipeline.md und dynamic-features.md nach architecture.md aufgelöst, keine toten Wikilinks. Code-verifizierter Audit korrigierte drei systematische Drifts (TEI-Cutover, Atom-Feed, Factsheet/R18) über alle Hand-Docs.

**Entscheidungen:**
- Quantitäten-Politik in CLAUDE.md verankert: Hand-Docs hartcodieren keine gemessenen Mengen, nur bewusste Zahlen; gemessene Werte veralten leise.
- staging.md als Entscheidungsvorlage überführt statt gelöscht, die Redaktionsentscheidung ist offen.
- Audit-Befunde vor Übernahme gegen das Korpus verifizieren; ein Falschbefund wurde so verworfen.

**Offen:** Docstring in src/parser/questionnaire.py widerspricht der Korpus-Zählung. WOFF2-Fonts: offen, ob bewusst verworfen oder Lücke.

**Nächster Einstieg:** Den questionnaire.py-Docstring korrigieren.

---

## 2026-06-22 — Doppelte Review-IDs aus DOI korrigiert, Build-Guard, Atom-Feed verifiziert

**Ziel:** Den Atom-Feed verlässlich testbar machen; den daraus aufgedeckten ID-Befund fixen.

**Erledigt:** RFC-4287-Konformitätstest plus W3C-Validierung (valid). Drei doppelte Review-`xml:id` aufgedeckt, zwei Fixes über die DOI-Lokalform, Build-Guard in `_check_corpus_consistency` plus Tests.

**Entscheidungen:**
- Der DOI ist die kanonische Quelle der Review-ID (`ride.{issue}.{n}`), die `xml:id` dessen Ableitung; der DOI ist editoriell vergeben und global eindeutig, die `xml:id` war es nachweislich nicht.
- ID-Validierung bricht den Build hart, DOI-Dubletten warnen weich (redaktioneller Hinweis).

**Offen:** —

**Nächster Einstieg:** Operator-gated Restposten (URL-Scheme, value=1-Zählung, Staging).

---

## 2026-06-22 — TEI-Editorials live geschaltet (Default-Flip), Redirect-Self-Loop behoben

**Ziel:** Die TEI-Begleittexte live bringen, damit die Kolleginnen gegen die alte WP-Fassung prüfen können; eine Endlosschleife klären.

**Erledigt:** Default-Flip auf TEI-Editorials (`content/*.md` nur Fallback, CLI-Notausgang `--no-tei-editorials`). Drei Self-Loop-Redirects entfernt plus Guard. README auf den TEI-Pfad umgeschrieben.

**Entscheidungen:**
- Live-Gang als Code-Default statt CI-Flag, damit lokaler Build und Deploy deckungsgleich bleiben.
- `contact` bewusst als dünner TEI-Body live, damit der Gegencheck die Inhaltslücke sieht; das Füllen ist redaktionell.

**Offen:** contact-Body füllen (redaktionell); URL-Scheme nicht nachgezogen; TEI-Header bewusst minimal.

**Nächster Einstieg:** Gemeldete Korrekturen je Seite einarbeiten, parallel die URL-Scheme-Entscheidung klären.

---

## 2026-06-21 — M3 Build-Cutover als Default-aus-Schalter, Reconciliation-Spur, URL-Scheme zurückgemeldet

**Ziel:** M3 Build-Cutover als lokale, nicht-gepushte Render-Spur bauen; M4 scopen.

**Erledigt:** TEI-Editorialvorrang hinter Schalter (Default aus), Markdown-Fallback für ungedeckte Slugs. Per-Seite-Reconciliation-Diff TEI gegen Markdown als Operator-Spur.

**Entscheidungen:**
- Cutover als Default-aus-Schalter; Live-Gang ist ein späterer operator-gated Default-Flip. Nur so vereinbaren sich „verdrahten", „nicht deployen" und „alles in main".
- Diff als Reconciliation geführt, die Äquivalenzannahme war bereits widerlegt.
- URL-Scheme nicht eigenmächtig umgebaut; die Anweisung hätte R17 gebrochen und nach außen gewirkt, zurück an den Operator.

**Offen:** URL-Scheme blockiert Redirects und Cutover. M4 value=1 operator-gated: Charts und Sidebar zählen `value="1"` flach als Ja, korrekt wäre die echte Ja-Rate über `Questionnaire.questions`.

**Nächster Einstieg:** Auf die URL-Scheme-Entscheidung warten, dann Redirects finalisieren.

---

## 2026-06-21 — TEI-Konsumtions-Audit, Element-Coverage-Lock eingezogen

**Ziel:** Systematisch beantworten, ob alles aus dem TEI im Frontend ankommt.

**Erledigt:** Volle Element- und Attribut-Inventur beider Korpora gegen die Parser gestellt; kein still verschluckter Inhaltsträger. Daueranlage: `tests/test_tei_coverage.py` macht jedes neue, nie klassifizierte Element rot.

**Entscheidungen:**
- Coverage-Lock statt Befund-Doku; die belastbare Antwort auf „wird alles getestet" ist, es testbar zu machen.
- Lock auf Element-Granularität begrenzt; Attributwert-Diskriminierung bleibt Sache der feldweisen Tests.

**Offen:** Kein analoger Lock auf Attributwert-Ebene; ob er lohnt, ist offen.

**Nächster Einstieg:** M3-Reconciliation je divergierender Editorialseite oder auf Operator-Entscheidungen warten.

---

## 2026-06-21 — Factsheet-Parität verifiziert, reviewed-resource Publikationsdatum ergänzt

**Ziel:** Das Factsheet (R18) Feld für Feld gegen die Live-Seite stellen.

**Erledigt:** Vollabgleich; die alte Lückenliste war veraltet, die genannten Lücken längst implementiert. Eine reale Restlücke geschlossen: `RelatedItem.publication_date` aus `<date type="publication">`.

**Entscheidungen:**
- Die Live-Differenz beim „Last Updated" nicht nachgebaut; der Live-Wert stammt aus WordPress-Metadaten außerhalb der Quelle, wir geben die TEI treu wieder.

**Offen:** Personnel-Zählung und Questionnaire-Sektionsüberschriften brauchen das rohe Live-HTML.

**Nächster Einstieg:** M3-Reconciliation ausarbeiten oder auf Operator-Entscheidungen warten.

---

## 2026-06-21 — Editorial-Paritätsaudit: M3 ist Reconciliation, nicht Quelltausch

**Ziel:** Das editoriale TEI-HTML gegen die Markdown-Ausgabe diffen, bevor freigegeben wird.

**Erledigt:** Paritätsaudit über alle Editorialseiten. Renderer als treu belegt (eine Seite über beide Pfade byteidentisch); die Divergenzen liegen in den Quellbeständen, nicht im Rendering.

**Entscheidungen:**
- M3 neu gefasst als Editorial-Reconciliation statt mechanischem Cutover; die frühere Äquivalenz-Annahme war falsch.
- Generator-native Seiten (data, charts, questionnaires, about) bleiben auf der Generatorseite.

**Offen:** Redaktionelle Einzelentscheidung je divergierender Seite (contact, imprint, data-Endpunkte).

**Nächster Einstieg:** Factsheet-Paritätsanalyse gegen questionnaire.py.

---

## 2026-06-21 — Editorialseiten komplett (16/16): TEI-Migration plus verbatim Code

**Ziel:** Die Editorial-Migration abschließen; das Seitenprofil nur so weit erweitern, wie der reale Inhalt es erzwingt.

**Erledigt:** Alle Editorialseiten als TEI. Profil minimal um `<eg>` und `<code>` erweitert (writing-guidelines braucht verbatim Code). Neuer Test validiert jede `pages/*.xml` gegen ride-pages.rng. Journal per `git mv` nach knowledge/ umgezogen.

**Entscheidungen:**
- Seal-Badge als Chrome verworfen, nicht modelliert; bei Bedarf über Template/CSS reintegrierbar.
- Code als `<eg>` plus inline `<code>`, TEI-idiomatisch und schema-minimal.

**Offen:** Build-Cutover operator-gated; writing-guidelines-Verbatim redaktionell zu sichten.

**Nächster Einstieg:** Build-Cutover scopen und als Spur vorbereiten.

---

## 2026-06-21 — Factsheet-Parität: R18-Kontrakt plus Factsheet-Vollseite

**Ziel:** Die Volldarstellung des Fragebogens unter `/issues/{N}/{id}/factsheet/` bauen.

**Erledigt:** Drei Modell-Lücken additiv geschlossen (`QuestionnaireQuestion`, `RelatedItem.personnel`); Selektions-Semantik am Korpus verifiziert (value=1 markiert die gewählte Antwort, value=3 Anomalie). R18 als Kontrakt in specification.md; Render-Modul, Template, Sidebar-Link, Legacy-Redirect.

**Entscheidungen:**
- Volle Unterseite in einem Zug (Operator-Entscheidung); Implementierung delegiert und gegen Git, Tests und gerenderten Inhalt abgenommen.
- Sidebar-Aggregation nicht angefasst; deren value=1-Zählung ist ein latenter R1/R9-Fehler und eine eigene Entscheidung.

**Offen:** Sidebar-yes_count-Semantik (mit den Charts gemeinsam zu entscheiden). Text-Collections-Sektionslabels erscheinen als xml:ids.

**Nächster Einstieg:** Operator-Sichtung der Factsheet-Seite, dann Zähl-Entscheidung.

---

## 2026-06-12 — Redaktioneller Zielworkflow: Abgleich, Staging-Dokument, Trigger-Verkabelung

**Ziel:** Den Zielworkflow der Redaktion (ride-editors → Testumgebung → Freischaltung) gegen die Pipeline abgleichen, entscheidungsrobuste Teile sofort bauen.

**Erledigt:** staging.md als Entscheidungsvorlage (fünf Optionen, Bestandsaufnahme). `repository_dispatch`-Verkabelung in build.yml plus Sender-Vorlagen unter docs/upstream-workflows/. Lane-Drift zum Monorepo-Stand gemerged.

**Entscheidungen:**
- Wordclouds bleiben manuell geliefert; programmatische Generierung zerstörte den gestalteten Charakter.
- Draft-Mechanik zurückgestellt bis zur Redaktionsentscheidung; ride-editors ist privat, eine öffentliche Vorschau machte Inhalt erstmals zugänglich.
- Status lebt im Journal und README, nicht in Plan-Dokumenten; Glossar nur im INDEX.

**Offen:** Factsheet-Parität, Staging-Entscheidung mit der Redaktion, Sender-Installation (Repo-Admin), Phase-15-Restposten.

**Nächster Einstieg:** Factsheet-Parität gegen questionnaire.py.

---

## 2026-05-12 — Doku-Refactor: README schlanker, Status-Single-Source, build() zerlegt

**Ziel:** README straffen, das Duplikat prozess-und-stand.md auflösen, Status-Marker aus den Plan-Dokumenten ziehen, build() zerlegen.

**Erledigt:** README deutlich gekürzt (Duplikate zu CLAUDE.md/CONTRIBUTING ausgelagert), prozess-und-stand.md gelöscht, alle Status-Marker aus den Plan-Docs entfernt, `build()` in fünf benannte Helper als lesbare Sequenz zerlegt.

**Entscheidungen:**
- Plan-Dokumente bleiben status- und zeitstempelfrei; mehrere Status-Quellen garantieren Drift.
- build() als innere Faktorierung in einer Datei; ein Paket addierte Indirection ohne Gegenwert.

**Offen:** Phase-15-Restposten (WCAG, Matomo-Secrets, Knowledge-Doc-CI, Custom-Domain).

**Nächster Einstieg:** Matomo-URL als CI-Secret.

---

## 2026-05-12 — Monorepo-Schnitt: TEI-Korpus + Schema in ride-static eingezogen

**Ziel:** Den TEI-Korpus ins eigene Repo holen, damit ride-static nicht von einem zweiten Checkout abhängt.

**Erledigt:** Reviews nach `issues/{N}/reviews/`, Schema nach `schema/`, Issue-Configs nach `issues/{N}/metadata.yaml`. Neues `src/_corpus.py` ersetzt das verteilte Sibling-Pfad-Pattern repo-weit; CI klont `i-d-e/ride` nur noch für Bilder.

**Entscheidungen:**
- Per-Issue-Layout statt flachem Korpusordner; alles zu einem Issue an einem Ort, `biblScope @n` bleibt kanonisch.
- Schema im Root, es ist Validierungs-Vertrag, kein Korpus-Inhalt.
- Bilder bleiben vorerst im Sibling (Repo-Größe, LFS-Quota); die Pipeline degradiert sauber ohne ihn.

**Offen:** Bilder-Migration (vermutlich Git-LFS, eigene Session). Knowledge-Doc-CI-Drift. Phase 15.B.

**Nächster Einstieg:** Build ohne `../ride/` laufen lassen und die saubere Degradation verifizieren.

---

## 2026-05-09 — Knowledge-Vault auf Promptotyping-Konvention gehoben

**Ziel:** knowledge/ als sauberen Promptotyping-Vault refactoren; parallel das Paper im Obsidian-Vault nachziehen.

**Erledigt:** Frontmatter-Pflichtkern auf alle Dateien; `requirements.md` → `specification.md` (git mv, Links nachgezogen); INDEX.md als Navigationsknoten; prozess-und-stand.md aufgelöst, drei Inhalte an Zielstellen gerettet; Paper gepatcht.

**Entscheidungen:**
- Function before filename als drei strukturelle Commitments, keine Funktions-Liste mit Zähler.
- Eine Funktion pro Stelle; Hybrid-Dokumente werden aufgelöst statt reduziert.

**Offen:** interface.md-Spaltung in design.md/ui.md (eigene Session). README veraltet. site/-Eincheck-Frage.

**Nächster Einstieg:** interface-Spaltung oder Phase-15-Restposten.

---

## 2026-04-29 — Phase 10-Rest: Data-Charts (R9) live

**Ziel:** Aggregierte Bar-Charts auf `/data/charts/` aus dem realen Korpus statt Placeholder.

**Erledigt:** `src/render/charts.py`: kanonische Slug-Map über die Kriterien-URLs, Aggregation nach Top-Level-Section, Inline-SVG-Charts, separate value=3-Anomalie-Note; Marker-Substitution im Editorial-Renderer.

**Entscheidungen:**
- Slug-Map hartkodiert, die URLs sind ein geschlossenes Set; der `(other)`-Bucket dient als Drift-Sensor mit Pin-Test.
- Aggregation auf Top-Level-Sections; hunderte Leaves wären unlesbar.
- Marker-Pattern statt Sonder-Template, Editorinnen sehen die Position ohne Build.

**Offen:** Phase-15-Restposten; fehlende Wordclouds älterer Issues (kosmetisch).

**Nächster Einstieg:** WCAG-Vollaudit oder Matomo-Secrets.

---

## 2026-04-29 — Phase 14 + 15.A: PDF live, Compliance-Block geschlossen

**Ziel:** Compliance- und UX-Items (R14, R16, N5, N6) abräumen und Phase 14 (PDF) implementieren.

**Erledigt:** Contact-Seite, cookieless Matomo (deploy-konfigurierbar), Lizenzfelder in allen JSON/XML-Artefakten, focus-visible und Target-Size-Polish. `src/render/pdf.py` mit WeasyPrint, print-only DOI-Zeile, Print-Stylesheet; CI installiert GTK.

**Entscheidungen:**
- PDF nutzt das fertige HTML mit `@media print`, kein zweiter Template-Baum, eine Drift-Quelle weniger.
- Matomo gated auf beide Felder; ein halbkonfigurierter Deploy sendete sonst still.
- WeasyPrint-Import in `try/except (ImportError, OSError)`; Windows ohne GTK wirft OSError aus ctypes.

**Offen:** CI-Verifikation des ersten PDF-Runs; Data-Charts als letzter inhaltlicher Brocken.

**Nächster Einstieg:** CI prüfen, dann Data-Charts.

---

## 2026-04-28 — Backend Session-Ende: Test-Refactor-Welle 2 angestoßen, Übergabe

**Ziel:** Den Phase-7-Test-Audit gegen die neue Real-Corpus-Hard-Rule auf den Rest der Suite anwenden.

**Erledigt:** `test_parser_review.py` auf Realkorpus umgestellt; Fixture-Kandidaten für die nächste Welle dokumentiert, damit die nächste Session direkt schreiben kann.

**Entscheidungen:**
- Welle 2 in vier einzeln prüfbare Schritte gesplittet.
- Die Field-Echo-Tests in test_model.py bleiben; sie sind der Vertragstest für frozen/tuple, die Audit-Bewertung „Tautologie" war zu hart.
- `#abb`/`#img` ist ein Korpus-Bug, kein Resolver-Alias; ein Alias hebelte „anomalies are explicit" aus, Phase 13 meldet.

**Offen:** Restliche Parser-Tests auf Realkorpus. Hygiene-Incident: ein Commit zog Fremd-Pfade mit; Regel seitdem: vor jedem Commit `git diff --cached --stat`.

**Nächster Einstieg:** test_parser_metadata.py umstellen.

---

## 2026-04-28 — Frontend: Phase-7-Integration abgeschlossen (Buckets + Asset-Pipeline)

**Ziel:** Reference-Buckets und Asset-Pipeline ans Rendering anschließen.

**Erledigt:** Bucket-Klassen am `reference()`-Macro, Orphans als nicht-klickbarer span, Asset-Pipeline mit AssetReport im Build, `media_path_factory` für base_url-Prefixing; Smoke-Build verifiziert.

**Entscheidungen:**
- media_path als per-render Closure statt env-globalem Jinja-Filter, der base_url nicht pro Build aufnehmen kann.
- Orphans nicht-klickbar mit data-target zur Diagnose; Lesefluss und A11y leiden nicht unter broken links.
- Fehlende Bild-Extensions sind Korpus-Issue, das Frontend verlinkt, was im TEI steht.

**Offen:** Cross-Contamination-Incident (künftig gezieltes `git add <pfad>`); `#abb`-Frage ans Backend.

**Nächster Einstieg:** Live-Deploy verifizieren, dann Phase 11 oder 12.

---

## 2026-04-29 — Phase 7 abgeschlossen, Reference-Resolver + Asset-Pipeline live

**Ziel:** Vier-Bucket-Resolver, Asset-Pipeline, Test-Refactor auf Real-Corpus-Drive.

**Erledigt:** `Reference.bucket` plus refs_resolver.py (Post-Pass in parse_review), assets.py mit `rewrite_figure_assets`/AssetReport. Test-Daten-Philosophie als Hard Rule in CLAUDE.md verankert, Phase-7-Tests entsprechend refaktoriert.

**Entscheidungen:**
- bucket als Inline-Feld statt paralleler Map, keine zwei Strukturen zu synchronisieren.
- criteria-Bucket bleibt trotz null Body-Vorkommen im Vertrag; alle K-Refs leben im Header.
- Wayback-Hint nach Phase 13 verschoben, HTTP-Probes gehören in den Validierungs-Schritt.

**Offen:** Frontend-Integration der Buckets; Phasen 12 und 13.

**Nächster Einstieg:** Frontend abwarten, ggf. Phase 11 vorziehen.

---

## 2026-04-29 — Phase 6 abgeschlossen, Stage 2.C steht

**Ziel:** Bibliography- und Questionnaire-Modell plus Cross-Korpus-Aggregate in einem Schub.

**Erledigt:** `BibEntry`/`parse_bibliography`, `Questionnaire` mit Leaf-only-Walker, `datasets.py` mit drei deduplizierten, sortierten Aggregaten (Tags, Reviewer, Resources).

**Entscheidungen:**
- `<listBibl>` als Review-Feld, nicht Block-Kind; die Bibliographie ist strukturell separat.
- BibEntry ohne Sub-Felder, das Korpus nutzt `<bibl>` als Freitext-Zitat.
- Nur Leaf-Categories sammeln (sonst erben Sections die Antworten); value=3 als String erhalten, der Renderer entscheidet.

**Offen:** Phase 7 (Resolver, Assets).

**Nächster Einstieg:** Vier-Bucket-Resolver plus Asset-Pipeline, früh liefern, das Frontend wartet.

---

## 2026-04-29 — Phase 10 + Citation: Site hat ihre Außenhaut

**Ziel:** Citation-Daten für die Copy-Buttons embedden, die Aggregations- und Übersichtsseiten bauen.

**Erledigt:** BibTeX/CSL-Filter plus Embed-Blöcke in review.html; `aggregations.py` mit acht Entry-Points und Templates, review_card-Partial; Platzhalter-Index ersetzt.

**Entscheidungen:**
- Aggregationsseiten einspaltig ohne Apparate (interface §4).
- BibTeX-Brace-Escape per Sentinel-Pass, eine naive Replace-Kette produziert kaputte Sequenzen.
- Reviewer-Slug surname-forename; Tag-Liste statt Word-Cloud (barrierefrei, scannbar).

**Offen:** Buckets und Bilder warten auf Phase 7; tooltip.js und pagefind.js sind Stubs; Issue-YAML noch nicht eingehängt.

**Nächster Einstieg:** Live-Deploy testen, auf Phase 7 warten.

---

## 2026-04-29 — Phase 8 First Light, Frontend rendert den Korpus End-to-End

**Ziel:** Erster lauffähiger Frontend-Strang: Render-Macros, Review-Template, Build-CLI, CI.

**Erledigt:** Rekursive Block-/Inline-Dispatcher mit BEM aus element-mapping.yaml, Review-Template mit Apparaten und Sidebar, Build-CLI mit Per-Datei-Fehlerfang, voller Korpus-Build ohne Fehler, CI-Workflow für GH-Pages.

**Entscheidungen:**
- ChainableUndefined statt StrictUndefined; UI-Strings sind optional-verschachtelt, Domain-Tippfehler fängt der Test-Layer.
- Block-Dispatch über Klassennamen, Macros zentral in einer Datei (rekursive Dispatcher müssen sich sehen).
- Apparate kollabieren komplett, wenn leer; Per-Datei-Fehlerfang, damit ein anomaler Review den Lauf nicht blockiert.

**Offen:** Phasen 6/7 als Voraussetzung für Factsheet, Bibliographie, Bilder; CSS-Komponenten und JS-Module ausstehend.

**Nächster Einstieg:** Editorial-Stubs plus editorial.html, dann die JS-Module.

---

## 2026-04-29 — Phase 5 abgeschlossen, Stage 2.B steht; Rollen-Split etabliert

**Ziel:** Inlines integrieren, Block-in-Paragraph-Anomalie auflösen, parse_review komplettieren, Aggregate materialisieren.

**Erledigt:** `parse_inlines` in allen Per-Kind-Parsern; `parse_paragraph_or_split` zerlegt `<p>` mit Block-Kindern; `parse_review` über front/body/back; `aggregate.py` als Dokumentordnungs-Walker; Korpus-Smoke grün.

**Entscheidungen:**
- `<listBibl>` skip-and-defer statt Placeholder (Phase 6 ersetzt den Branch ohnehin).
- Nested Blocks als `blocks`-Feld; Aggregate am Parse-Zeitpunkt materialisiert, Templates bekommen pure Domänenobjekte (N1).
- Rollen-Split Backend/Frontend etabliert; der Datenvertrag sind die Domänenobjekte.

**Offen:** Phasen 6 und 7.

**Nächster Einstieg:** Bibliography-Modell und -Parser.

---

## 2026-04-29 — Phase 4 abgeschlossen, Inline-Parser steht

**Ziel:** Mixed-Content-Walker für die sechs verifizierten Inline-Kinds.

**Erledigt:** `inlines.py` mit Whitespace-Strategie, Nesting, Unknown-Raise; `crosssref`-Typo normalisiert; `Note.xml_id` als Footnote-Anker ergänzt; Real-Korpus-Smokes.

**Entscheidungen:**
- `<lb/>` als Soft-Skip statt eigener Klasse, wenige Vorkommen.
- Typo-Fix als Daten-Map, nicht Code-Branch; neue Typen passieren unverändert.
- Block-Elemente in `<p>` raisen sauber; Phase 5 löst die Pre-Extraction als Integrations-Concern.

**Offen:** Phase 5 muss die Block-in-Paragraph-Anomalie vor dem Walker abfangen, sonst raised der Korpus.

**Nächster Einstieg:** `_split_paragraph`, dann parse_review komplettieren.

---

## 2026-04-29 — Phase 3 abgeschlossen, Block-Parser steht

**Ziel:** Block-Parser für die fünf verifizierten Block-Kinds mit klarem Fehlerverhalten.

**Erledigt:** `blocks.py` mit Per-Kind-Funktionen, `parse_block`-Dispatcher und `UnknownTeiElement` (Localname plus Div-Hint); Real-Korpus-Smoke.

**Entscheidungen:**
- UnknownTeiElement als eigene Exception, damit Berichte den Anomalie-Typ präzise erkennen.
- Tabellen-Header über `@role="label"`, die einzige verlässliche Korpus-Markierung.
- Inlines bleiben in Phase 3 leer; das Contract ist die korrekte Block-Struktur, nicht der Inhalt.

**Offen:** Phase 4 (Inline-Walker).

**Nächster Einstieg:** `inlines.py` anlegen.

---

## 2026-04-29 — Phase 2 abgeschlossen, Section-Parser steht

**Ziel:** Rekursiver Section-Parser inklusive Body-Wrap-Anomalie für die anomalen Reviews.

**Erledigt:** `sections.py` mit benannten Anomalie-Branches (ID-Fallback, fehlendes head, Tiefen-Limit, No-Back); Wrap-Branch gegen die betroffenen Reviews verifiziert plus Real-Korpus-Smokes.

**Entscheidungen:**
- Wrap-Detection element-basiert mit Kommentar-Skip, verhindert False Negatives.
- Synthese-ID-Präfix `sec-` kollisionsfrei, im Korpus nirgends vergeben.

**Offen:** Phase 3 (Block-Parser mit List-Rend-Normalisierung).

**Nächster Einstieg:** `blocks.py` anlegen, erste Funktion `_parse_p`.

---

## 2026-04-29 — Phase 1 abgeschlossen, Stage 2.B Modell steht

**Ziel:** Datenmodell für Section, Block und Inline als frozen dataclasses, ohne Parser-Logik.

**Erledigt:** `model/{section,block,inline}.py` plus Tests; Review additiv um front/body/back erweitert; Architecture-Doc auf den verifizierten Stand.

**Entscheidungen:**
- `Figure.kind` als Feld statt zweier Klassen, einfacher zu rendern als Polymorphie.
- `Paragraph.n` für die Citation-Anker-Nummern (interface §11).

**Offen:** Phase 2 (Section-Parser mit Body-Wrap-Anomalie).

**Nächster Einstieg:** `sections.py` anlegen.

---

## 2026-04-29 — Konsolidierung K1-K4 vor Phase 1

**Ziel:** Vor den Implementierungsphasen den Vault vereinheitlichen, das Repo selbsterklärend machen, die Journal-Konvention etablieren.

**Erledigt:** Vault-Naming lowercase mit Wikilinks; YAML-Mapping als Architekturentscheidung verankert; README, CONTRIBUTING, docs/extending.md, docs/url-scheme.md neu; Journal-Konvention etabliert.

**Entscheidungen:**
- lowercase-Naming wegen Case-Sensitivity-Konflikten zwischen Windows und Linux-CI.
- Journal getrennt von Memory; Memory hält dauerhafte Fakten, das Journal den Sessionverlauf.

**Offen:** —

**Nächster Einstieg:** Phase 1, Datenmodell als frozen dataclasses.
