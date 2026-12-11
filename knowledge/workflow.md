---
status: befund
updated: 2026-12-11
---

# Publikationsworkflow — Zielbild und Ablösung des Alt-Stacks

Abgleich der Workflow-Skizze der Projektpartnerin (GitHub-Issue, Schritte 0 bis 3) mit dem Stand von ride-static. Evidenzbasis sind drei Recherchen vom 2026-07-10: die Transformations- und Skript-Repos `i-d-e/ride-tech` und `i-d-e/ride-scripts` sowie ein Live-Inventar der eXist-Oberfläche von ride.i-d-e.de. Ergänzt [[redirects-feeds]] (Feeds, OAI-Harvester-Recherche) und [[pipeline]] (Build, Staging).

## Gesamtbefund zum Alt-Stack

Die Live-Site ist für alle menschenlesbaren Seiten WordPress. eXist bedient öffentlich den OAI-PMH-Endpoint `/apis/oai` (Formate `oai_dc`, `oai_marcxml`, `oai_doajxml`; Quelle ist die eXist-App `ride-oai` aus `ride-scripts/oai-api`) und, wie die Bestandsaufnahme vom 2026-11-10 an der laufenden Seite zeigt, über `<iframe>` auf exist.i-d-e.de auch die Ressourcen-Liste, die Reviewer-Liste und beide Chart-Seiten ([[parity#Function inventory of the live site]]). Die frühere Annahme, diese Listen seien offline erzeugt und eingebettet, ist damit korrigiert. Extern sind TEI/PDF-Downloads über GitHub, LimeSurvey, Zenodo und die Kriterienkataloge auf i-d-e.de. Der statische Build ersetzt die eXist-Listen und Charts bereits; „Weg von eXist" verlangt danach nur noch die Entscheidung über den OAI-Endpoint.

## Zielworkflow in der statischen Architektur

### Schritt 0 — Questionnaires aus LimeSurvey

Die Transformationen `limesurvey2tei-se`/`-te` in ride-tech erzeugen aus den LimeSurvey-Antworten je ein TEI-Gerüst mit der `<taxonomy>`/`<category>`/`<num @value>`-Struktur, die unser Parser vollständig liest. Redaktioneller Vorschritt, bleibt unverändert; ride-static hat hier keine Paritätspflicht über das korrekte Konsumieren hinaus.

### Schritt 1 — Testumgebung (Begutachtung vor Freischaltung)

Artikelansicht und Factsheet erzeugt der Build nativ aus TEI. Eine lokale PDF-Erzeugung über WeasyPrint entfällt, weil die fertigen PDFs weiterhin im Upstream-Workflow entstehen und direkt aus `i-d-e/ride` verlinkt werden (Issue #7). Ein Review-Entwurf als Bundle unter `issues/{N}/reviews/{slug}/` enthält `review.xml` und optional `pictures/`. `<revisionDesc status="draft">` kennzeichnet eine Arbeitsfassung, die ohne DOI mit `--include-drafts` gerendert wird. Nach ausdrücklicher Freigabe erscheinen die drei Self-Audit-Beispiele als gekennzeichnete `noindex`-Vorschauen auf GitHub Pages, während die CI denselben Stand zusätzlich als separates Workflow-Artefakt bereitstellt. Issue-Listen, Navigation, Suche, Feeds, Sitemap, OAI-PMH, Korpusdaten und Redirects verwenden weiterhin ausschließlich veröffentlichte Reviews. Vertrauliche Entwürfe vor der Freischaltung erfordern das private Repository `i-d-e/ride-editors` in Verbindung mit einem passwortgeschützten Vorschau-Host, etwa HTTP Basic Auth auf dem IDE-Server oder Cloudflare Access (Issue #5, [[pipeline#Staging — Begutachtungsumgebung (Entscheidung offen)]]).

### Schritt 2 — Freischaltung

Veröffentlichte TEI-Reviews, PDFs und die zugehörigen Abbildungen liegen direkt in `i-d-e/ride` unter `issues/issue{NN}/{slug}/` als Master-Quelle. Bei der Freischaltung wandert das vollständige Review-Bundle aus `i-d-e/ride-editors` dorthin. Die konkrete Freischaltungsmechanik bleibt offen, ein Pull Request ist der naheliegende Weg. Vor der Freigabe werden DOI und daraus abgeleitete `xml:id` eingetragen und der Draft-Status entfernt oder auf `published` gesetzt. Issue-Metadaten liegen in `issues/{N}/metadata.yaml`. Übersichtslisten, Charts, Feeds, Sitemap, Suchindex und Korpus-Dump erzeugt der Build automatisch aus `i-d-e/ride`.

- Wordcloud-Generierung: `scripts/wordclouds.py` arbeitet mit festem Seed sowie gebündelten Stopwörtern und einer Maske. Für Review-Bundles ruft der Build den Generator automatisch auf und schreibt das PNG in den Site-Output. Der Legacy-Bestand verwendet weiterhin committierte Dateien unter `static/images/wordclouds/`.
- DOI-Metadaten: `tei2doi` (ride-tech) erzeugt DataCite-Kernel-4-XML manuell pro Beitrag (Issue-DOI beim jeweils ersten Beitrag eines Issues). Das XML wird an die USB Köln übergeben, die den DOI über ihren DataCite-Client registriert (Client-Symbol `zbmed.unikoeln`, Provider University of Cologne, Präfix 10.18716; verifiziert gegen die DataCite-API). Es gibt keinen API-Aufruf aus dem RIDE-Workflow, und eXist ist nicht beteiligt. Bekannte Schwächen der Transformation, die eine Portierung beheben sollte, sind die naive Namens-Trennung am ersten Leerzeichen, das hartkodierte ROR-Schema für Affiliations und die manuell gesetzte Issue-Sprache.

### Schritt 3 — Postpublishing

- **eXist-Upload entfällt** im Zielbild ersatzlos; einzige Restfunktion ist der OAI-Endpoint (unten).
- **DOAJ.** `tei2doaj` (ride-scripts) erzeugt DOAJ-Artikel-XML über den ganzen Korpus (Feldmapping vollständig dokumentiert: Sprache, Publisher, eISSN, DOI, Autoren mit ORCID, Abstract, fullTextUrl, Keywords). Der Übermittlungsweg ist in keinem Repo dokumentiert; kein Uploader-Skript existiert. DOAJ nimmt Metadaten ausschließlich per XML-Upload im Publisher-Dashboard oder per REST-API an, ein Harvesting von Publisher-OAI-Endpoints gibt es nicht (verifiziert 2026-07-10 gegen doaj.org/docs); das `oai_doajxml`-Format des OAI-Endpoints ist demnach ein Convenience-Export zur Erzeugung der Upload-Datei. Die Frage Dashboard-Upload vs. API-Push liegt bei der Redaktion (siehe [[redirects-feeds]]).

## Ablösetabelle

| Legacy-Komponente | Ort | Statischer Ersatz | Status |
|---|---|---|---|
| tei2wp Artikel + Factsheet | ride-tech | Parser + Templates dieses Repos | ersetzt; die früheren Paritätslücken sind geschlossen (unten) |
| tei2pdf (vierstufige Kette) | ride-scripts | bleibt Upstream in `i-d-e/ride`; `ride-static` verlinkt die fertigen PDFs direkt (Issue #7) | entschieden und umgesetzt |
| Charts-, Reviewer-, Ressourcen-Abfragen | eXist-Mirrors in ride-tech | `/data/charts/`, `/reviewers/`, `/resources/` | ersetzt |
| OAI-PMH `/apis/oai` | eXist-App ride-oai | statischer OAI-Abzug in allen drei Formaten und der Identifier-Form des Endpoints, dazu der Request-Router `docs/oai-router/` ([[oai-pmh-statisch#Implementation of the snapshot and the router (2026-11-10)]]) | Dateien und Router umgesetzt; Betrieb oder Stilllegung erfordern die institutionelle Klärung in Issue #6 |
| wordclouds.py | ride-scripts | `scripts/wordclouds.py`, deterministisch; automatische Erzeugung für Bundles, Maintenance-CLI für Legacy-Reviews | ersetzt und in den Bundle-Build integriert |
| tei2doi (DataCite XML) | ride-tech | nicht portiert | Entscheidung offen: in den Build oder manuell bei USB Köln |
| tei2doaj (DOAJ XML) | ride-scripts | nicht portiert | Entscheidung offen: Dashboard-Upload oder API-Push |
| limesurvey2tei | ride-tech | bleibt als redaktioneller Vorschritt | kein Ersatz nötig |
| tei2zotero (Zotero-Export) | ride-tech helpers | `/data/ride-corpus.bib` + `/data/ride-corpus.csl.json` aus den Zitations-Formatierern | ersetzt (Zotero importiert beide Formate; JSON-LD je Seite zusätzlich) |

## Paritätslücken gegenüber den Alt-Transformationen — geschlossen am 2026-07-10

Korpus-verifiziert erhoben und noch am selben Tag umgesetzt:

1. **Amendments-Apparat** (war: `mod`/`del` als Text-Passthrough, melville konkatenierte gestrichenen und neuen Text, sandrarts Korrektur-Fußnote lag im Fließtext). Jetzt strukturierter `Amendment`-Inline-Typ, viertes Apparate-Panel mit bidirektionalen Links, Datum aus `revisionDesc` über `@change` gejoint; Amendment-Notizen bleiben aus dem Fußnoten-Apparat draußen.
2. **Identifier-Autoritäten** (war: alles als ORCID beschriftet). Jetzt `Person.identifier_url` + `identifier_authority` (orcid/gnd/viaf), nackte ORCID-IDs normalisiert zur kanonischen URL, Datenmüll degradiert zu keinem Link; JSON-LD emittiert VIAF/GND-URIs, die vorher verworfen wurden.
3. **Factsheet-Hilfetexte** (war: nur in den erweiterten Questionnaire-Dateien in ride-tech). Jetzt editierbares Markdown unter `content/factsheet-help/{se,tc,te}.md` (ein `## {Kriterium-ID}`-Abschnitt pro Definition), gerendert als natives `<details>` je Kriterium, im Druck ausgeblendet.
4. **Select-Antworten** (war: Freitext-`gloss` ging verloren). Jetzt speichert `QuestionnaireAnswer.gloss` den Freitext und die Antwort rendert als „Other: doc, rtf, epub"-Muster.
5. **Compound-Reviews** (war: ungeprüft). Jede Questionnaire-Block bekommt eine Überschrift mit dem Titel seiner Ressource (Zuordnung über die `revN-`-Präfixe der Kategorie-IDs); die mehrspaltige Tabelle der Alt-Ansicht ist bewusst durch sequenzielle, beschriftete Blöcke ersetzt (Upgrade-Pfad im Code kommentiert).

Bewusst nicht reproduziert: die generierten Überschriften-Anker `#hN` der Alt-Ansicht (unsere Anker kommen aus `@xml:id`; Absatz-Anker sind kompatibel, Seiten-Redirects existieren). Die Citation-Suggestion-Box stammte aus dem WordPress-Theme; unsere R2-Umsetzung ist davon unabhängig.

## Offene Redaktionsentscheidungen

1. Staging: Welcher passwortgeschützte Vorschau-Host soll vertrauliche Entwürfe aus `i-d-e/ride-editors` für externe Beteiligte bereitstellen, etwa HTTP Basic Auth auf dem IDE-Server oder Cloudflare Access (Issue #5)?
2. DOI: DataCite-XML künftig im Build erzeugen oder Übergabe an die USB Köln manuell belassen? Wer führt sie aus?
3. DOAJ: Dashboard-Upload des erzeugten XML oder API-Push aus der Pipeline (dann API-Key als Secret)?
4. OAI-Betrieb: Snapshot und Router entsprechen dem laufenden Endpunkt in Identifier-Form, Formaten und Datensätzen. Soll der Endpunkt stillgelegt oder über den Router unter `ride.i-d-e.de/apis/oai` weiterbetrieben werden, und wer betreut den Proxy vor der Domain (Issue #6)?
5. Freischaltungsmechanik: PR-basierter Wechsel von `i-d-e/ride-editors` nach `i-d-e/ride`, wer führt ihn aus?
6. Wordclouds und `metadata.yaml` in `i-d-e/ride`: Welchen Ablagepfad wählt die Redaktion (Issue #7)?
7. WordPress-Tags: Die Paritätsprüfung listet je Review die WordPress-Tags ohne Entsprechung in den TEI-Keywords. Sollen sie im Zuge der Konsolidierung nach A2 in die TEI übernommen werden, ganz oder ausgewählt?
8. Seiten außerhalb des Menüs: Einzelne Calls for Reviews, archivierte Editorials, FAIR-Kriterien, Landingpages einzelner Issues und `/copyright/` haben keine statische Entsprechung. Welche davon sollen als TEI-Seite übernommen werden, welche entfallen?
9. Antwortlabels der Fragebögen: Für Text Collections enthalten die TEI-Dateien überwiegend nur Kategorie-Identifier. Die vollständigen Labels und Hilfetexte liegen in `tei2wp/questionnaires/questionnaire-{se,tc,te}-extended.xml` im derzeit privaten Repository `i-d-e/ride-tech`. Können diese drei XML-Dateien für den öffentlichen Build zugänglich gemacht werden?
10. Editorials: Die fünf Issue-Editorials erscheinen wie Reviews mit „By“ statt „Reviewed by“ und ohne Factsheet ([[parity#Contributions taken over from i-d-e/ride (2026-11-10)]]). Soll es eine eigene Seitenart oder Kennzeichnung auf der Issue-Seite geben?
11. Transformationspipeline (Issue #8): Bei der gemeinsamen Python- und Jinja-Pipeline in `ride-static` bleiben oder einen bereinigten XSLT-Hybrid mit `tei2wp` aufbauen?
