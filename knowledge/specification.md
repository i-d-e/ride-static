---
title: Specification
project:
  name: ride-static
  repository: https://github.com/i-d-e/ride-static
method:
  name: Promptotyping
  url: https://dhcraft.org/excellence/blog/Promptotyping
status: active
created: 2026-04-28
updated: 2026-12-25
version: 0.2
topics:
  - "[[Requirements Engineering]]"
  - "[[User Stories]]"
  - "[[Decision Records]]"
aliases:
  - requirements
related:
  - "[[architecture]]"
  - "[[interface]]"
  - "[[pipeline]]"
  - "[[data]]"
---

# Specification — RIDE Static Site

> Produktdefinition. Anker für [[architecture]] (Datenflüsse, Domänenmodell), [[interface]] (Visuelles und interaktives Design) und [[pipeline#Phasenplan]] (Bauabfolge). Korpusbezogene Aussagen verweisen auf [[data]] und [[schema]].

## 1. Zweck und Scope

Dieses Dokument beschreibt die Anforderungen an die statische Neufassung der RIDE-Website. Bisheriger Stand ist die eXist-basierte Lösung mit dynamischer Generierung der meisten Seiten und eingebettetem WordPress-Anteil für statische Inhalte. Zielzustand ist eine vollständig statisch gebaute Site, die aus dem TEI-XML-Rezensionskorpus, den redaktionellen TEI-Seiten unter `pages/` und einer pro Issue gepflegten Konfiguration erzeugt wird.

Das Projekt *ride-static* mit seinen acht Pipeline-Phasen deckt den Inhaltsbereich ab. Dieses Requirements-Dokument erweitert den Scope auf die vollständige Site und benennt vier weitere Funktionsbereiche, die als eigene Bauabschnitte nach Abschluss von Phase 8 anschließen.

Nicht im Scope sind Migration der Redaktionsprozesse, Schulung der Editor-Innen, Hosting-Entscheidungen jenseits GitHub Pages oder ein vollständiges Designsystem.

## 2. Plattform und Architekturgrundsätze

Die Site läuft auf GitHub Pages und wird über einen einzigen GitHub-Actions-Workflow gebaut. Daraus folgen drei Plattformgrenzen, die jede weitere Festlegung passieren muss.

Output ist rein statisch. Alles, was zur Auslieferungszeit ausgeführt werden soll, läuft client-seitig. Kein Backend, kein Daemon, keine Datenbank in Produktion.

Build läuft in einem Linux-Runner mit Python und Node-Toolchain. Externe Bibliotheken sind erlaubt, sofern sie als Build-Time-Dependency arbeiten und ein statisches Artefakt erzeugen.

URL-Struktur folgt der Verzeichnisstruktur des Deploy-Branches. Headers, Redirects und 404-Handling sind nur in dem Maß möglich, das GitHub Pages bietet.

Drei übergreifende Architekturgrundsätze gelten in allen Bereichen. Die Pipeline ist read-only gegenüber TEI und schreibt niemals zurück. TEI ist die einzige Quelle der Wahrheit für strukturierte Inhalte, auch für die redaktionellen Editorialseiten, die als TEI unter `pages/` gepflegt werden (A3, R10). Der Build rendert `pages/` per Default; unter `content/` bleiben nur generatornahe Datenansichten (`data/charts`, `data/questionnaires`) als Markdown-Fallback sowie Home-Widgets und Factsheet-Hilfetexte. Die Home-Widgets und das Issue-YAML bleiben programmierkenntnisfrei änderbar.

## 3. Rollen

Die **Leserin** ist Wissenschaftlerin oder Studierende; sie liest, zitiert, durchsucht. Sie ist die zahlenmäßig dominante Nutzerin und prägt die meisten Anforderungen des Inhalts- und Funktionsbereichs. Wer unter den Leserinnen mit welcher Frage kommt, beschreiben die [[#Epics und User Stories]].

Die **Editorin** pflegt redaktionelle Texte (About, Impressum, Review Criteria, Reviewer-Profile). Sie ist nicht zwingend Programmiererin und braucht niedrigschwellige Bearbeitungswege, idealerweise über die GitHub-Web-UI.

Die **Herausgeberin** verantwortet ein Issue, vergibt DOI, bestimmt Reihenfolge der Beiträge und Status eines Rolling Issue.

Der **Aggregator** ist ein automatisiertes externes System (Bibliothekskatalog, Repository-Crawler, Zotero-Connector). Er verlangt strukturierte Metadaten in standardkonformer Form.

Die **Betreiberin** verantwortet Build, Hosting und Erhebung von Nutzungszahlen.

Inhaltlich und konzeptionell beteiligt am Projekt sind Martina Scholger, Georg Vogeler und Stephan Dumont. Pflege und Weiterarbeit nach Abschluss übernehmen Ulrike Henny und Martina Scholger. Beide arbeiten direkt im GitHub-Repository, redaktionelle Texte werden über die GitHub-Web-UI gepflegt, Templating und Pipeline lassen sich lokal mit Python anpassen, ohne weitere Toolchain.

## 4. Festgelegte Designentscheidungen

Die folgenden sieben Entscheidungen (`A1`–`A7`) liegen allen Anforderungen zugrunde und sind in einer dedizierten Architekturklausur sowie in der Umsetzung fixiert worden. Sie sind hier zusammengefasst, weil viele Akzeptanzkriterien direkt von ihnen abhängen.

**A1 Rolling Issue.** Jeder Build ist kanonisch zum Zeitpunkt seiner Erzeugung. Das Zitat enthält bei Rolling Issues ein Abrufdatum. Das URL-Schema reserviert ein optionales Versionssegment, sodass eine spätere Snapshot-Strategie ohne URL-Bruch nachgezogen werden kann.

**A2 Datenquellen.** TEI ist alleinige Quelle für Tags, Reviewer-Liste, reviewed resources und alle aus Rezensionen ableitbaren Aggregate. Vor dem ersten Produktiv-Build läuft eine einmalige redaktionelle Konsolidierung der WordPress-Tags in TEI; danach wird WordPress als Tag-Quelle abgeschaltet.

**A3 Redaktionelle Texte.** About, Impressum, Review Criteria und die übrigen Editorialseiten werden als TEI unter `pages/` gepflegt, eine TEI-Datei je Seite, validiert gegen `schema/ride-pages.rng`; TEI ist damit die alleinige Quelle auch dieser Seiten und löst die bisherige Markdown-Pflege ab. Reviewer-Profile sind optional; existiert keine eigene Editorialseite, wird die Reviewer-Detailseite rein aus TEI-Aggregation erzeugt.

**A4 Volltextsuche.** Pagefind erzeugt zur Build-Zeit einen Suchindex; Suche läuft client-seitig im Browser, mit Kontextausschnitten und Highlighting.

**A5 Maschinenschnittstellen.** Ein statischer OAI-PMH-Snapshot wird zusammen mit einem moderneren Pfad bereitgestellt — JSON-LD pro Seite, vollständiger Korpus-Dump als JSON, Sitemap mit `schema.org/ScholarlyArticle`-Markup.

**A6 PDF-Pfad.** Veröffentlichte Rezensionen verlinken direkt auf die Master-TEI-XML- und PDF-Dateien in `i-d-e/ride` (`../ride/issues/issue{NN}/{slug}/`). Die frühere WeasyPrint-PDF-Erzeugung ist entfallen. Für den Browserdruck der HTML-Ansicht stellt `static/css/ride.css` ein eigenes `@media print`-Stylesheet bereit ([[interface#12.5 Print-Stylesheet]]).

**A7 Review-Bundle und Draft-Status.** Neue Reviews können als Ordner mit `review.xml` und `pictures/` eingehen. `revisionDesc/@status` führt den Workflowzustand. Drafts dürfen ohne DOI lokal gerendert werden und bleiben aus allen öffentlichen Seiten, Aggregationen und Maschinenschnittstellen ausgeschlossen. Veröffentlichte Reviews benötigen einen registrierten DOI und eine dazu passende `xml:id`. Das Legacy-Layout bleibt lesbar.

## Epics und User Stories

Die Stories hat ein Agent am 2026-12-25 aus den redaktionellen Seiten unter `pages/`, dem Fragenkatalog in [[exploration#3. Forschungsfragen]] und dem [[workflow|Publikationsworkflow]] abgeleitet. Keine Leserin, Rezensentin oder Herausgeberin hat einen Wortlaut bestätigt, und das Repository dokumentiert keine Erhebung mit Forschenden. Auch ein Anlass für eine solche Bestätigung ist nicht dokumentiert. Die Anforderungen R1 bis R19 in Abschnitt 5 bleiben davon unberührt.

„Heute“ gibt den Stand von Code, Templates und Seiten am 2026-12-25 wieder. Dafür wurden Dateien gelesen und weder ein Test noch ein Build ausgeführt.

Methodenforscherin. Sie untersucht, wie digitale Editionen und verwandte Ressourcen gemacht sind und wie sich die Praxis des Edierens entwickelt. Das Editorial nennt Forschende zur Methodik des digitalen Edierens als Adressatinnen der formalen Daten, die Datenseite nennt Studierende und Forschende der Digital Humanities. Beleg: `pages/about/editorial.xml`, `pages/data.xml`.

Editorin in der Planung. Sie bereitet eine eigene digitale Edition vor oder überarbeitet eine bestehende und will aus der Kritik an anderen Projekten lernen. Mit der redaktionellen Rolle der Editorin in Abschnitt 3 ist sie nicht identisch. Beleg: `pages/about/editorial.xml`.

Rezensentin. Sie kommt aus einem geisteswissenschaftlichen Fach, hat digitale Expertise und ist am besprochenen Projekt nicht beteiligt. Sie schreibt eine Kritik und füllt den Fragebogen aus. Beleg: `pages/reviewers/submitting-a-review.xml`, `pages/writing-guidelines.xml`.

### Worin sich Editionen gleichen und unterscheiden

Der Fragebogen stellt an jede besprochene Ressource einer Art dieselben Fragen. Vergleichbar sind die Antworten nur innerhalb eines Kriterienkatalogs ([[exploration#2. Was die Daten hergeben]]).

#### US-01 Editionen mit derselben Antwort

*Als Methodenforscherin will ich zu einer Frage des Kriterienkatalogs sehen, welche Editionen sie mit Ja und welche mit Nein beantwortet bekamen, damit ich Beispiele für eine Praxis auswählen und miteinander untersuchen kann.*

Akzeptanzkriterium: Zu einer selbst gewählten Frage nennt die Forscherin die Editionen je Antwort und erreicht von jeder die Rezension.

Status: Vorschlag (Agent), 2026-12-25, Anlass offen.

Heute: teilweise. `/data/questionnaires/` zeigt je Frage die Zahl der Antworten, nennt aber die Rezensionen dahinter nicht (`src/render/questionnaires.py`). Die einzelne Antwort steht im Factsheet der jeweiligen Rezension.

Ableitung:
- R9, R18
- Leitfrage 2 in [[exploration#3. Forschungsfragen]]

#### US-02 Zwei Editionen im Vergleich

*Als Methodenforscherin will ich die Antworten zu zwei Editionen Frage für Frage nebeneinander lesen, damit ich erkenne, in welchen methodischen Entscheidungen sie sich unterscheiden.*

Akzeptanzkriterium: Für zwei Editionen desselben Kriterienkatalogs benennt die Forscherin die Fragen mit abweichender Antwort. Für Ressourcen aus verschiedenen Katalogen wird kein gemeinsamer Wert angeboten.

Status: Vorschlag (Agent), 2026-12-25, Anlass offen.

Heute: nicht erfüllt. Jedes Factsheet steht auf einer eigenen Seite (`templates/html/factsheet.html`). Die Explorationsseite vergleicht Umfang, Apparat und den Anteil der Ja-Antworten, einzelne Fragen enthält sie nicht (`static/js/explore.js`, `src/render/explorer.py`).

Ableitung:
- R18
- Ansicht P2 in [[exploration#4. Die zwei Views]], noch nicht gebaut

#### US-03 Verbreitete und umstrittene Praxis

*Als Methodenforscherin will ich erkennen, welche Kriterien fast alle besprochenen Editionen erfüllen und bei welchen die Antworten auseinandergehen, damit ich beschreiben kann, was in den besprochenen Projekten als üblich gilt.*

Akzeptanzkriterium: Die Forscherin nennt innerhalb eines Kriterienkatalogs je ein weithin erfülltes und ein geteilt beantwortetes Kriterium und gibt an, auf wie vielen beantworteten Fragebögen die Aussage beruht.

Status: Vorschlag (Agent), 2026-12-25, Anlass offen.

Heute: teilweise. Für Ja-Nein-Fragen stehen Zahl und Anteil je Frage in `/data/questionnaires/`. Bei Mehrfachauswahl zählt jede gewählte Option als Ja, sodass der Anteil dort nichts über die Verbreitung einer Option sagt (`src/render/questionnaires.py`). Den Fragebögen zu Text Collections fehlen in den TEI-Dateien überwiegend die lesbaren Bezeichnungen ([[workflow#Offene Redaktionsentscheidungen]], Punkt 9).

Ableitung:
- R9
- Leitfrage 2 in [[exploration#3. Forschungsfragen]]

### Aus der Kritik für die eigene Edition lernen

Das Editorial begründet die Zeitschrift auch damit, dass künftige Editorinnen aus den Problemen früherer Projekte lernen.

#### US-04 Kritik an demselben Problem

*Als Editorin in der Planung will ich lesen, was mehrere Rezensionen zu demselben Problem sagen, etwa zur Zitierbarkeit oder zur langfristigen Sicherung, damit ich es in meinem Projekt früh berücksichtige.*

Akzeptanzkriterium: Zu einem selbst gewählten Problem findet die Editorin Passagen aus mehreren Rezensionen, auch aus solchen in anderer Sprache, und liest jede im Zusammenhang.

Status: Vorschlag (Agent), 2026-12-25, Anlass offen.

Heute: teilweise. Die Volltextsuche liefert Ausschnitte mit Einstieg in die Rezension, und Tags bündeln Rezensionen (`static/js/pagefind.js`, `templates/html/tag.html`). Eine Verbindung zwischen deutschen und englischen Begriffen gibt es nicht, sodass beide getrennt gesucht werden müssen.

Ableitung:
- R6, R12, A4

#### US-05 Begründung einer Antwort

*Als Editorin in der Planung will ich von einer Antwort im Factsheet zu der Stelle der Rezension kommen, die sie begründet, damit ich das Urteil verstehe und auf mein Projekt übertragen kann.*

Akzeptanzkriterium: Bei einer Nein-Antwort öffnet die Editorin die zugehörige Passage oder erfährt, dass die Rezension die Frage im Text nicht behandelt.

Status: Vorschlag (Agent), 2026-12-25, Anlass offen.

Heute: nicht erfüllt. Das Factsheet verlinkt je Frage das Kriterium im Katalog und insgesamt die Rezension (`templates/html/factsheet.html`). Fragebogen und Text entstehen getrennt, und die Richtlinien verlangen nicht, dass der Text jede Frage behandelt (`pages/reviewers/submitting-a-review.xml`).

Ableitung:
- R1, R18

### Worauf sich ein Urteil bezieht

Editionen verändern sich, die Rezension bleibt. Das Editorial versteht Rezension und Factsheet als Momentaufnahme, mit der spätere Entwicklungen verglichen werden können.

#### US-06 Zustand der Edition zur Zeit der Rezension

*Als Methodenforscherin will ich den Zustand sehen, den die Rezensentin vor sich hatte, damit ich ihr Urteil von späteren Änderungen der Edition unterscheiden kann.*

Akzeptanzkriterium: Zu einem besprochenen Merkmal nennt die Forscherin das Datum des Zugriffs und öffnet eine archivierte Seite oder eine Abbildung aus dieser Zeit. Fehlt beides, ist das erkennbar.

Status: Vorschlag (Agent), 2026-12-25, Anlass offen.

Heute: teilweise. Das Zugriffsdatum erscheint in Rezension und Factsheet, sofern das TEI es enthält, und Abbildungen stehen im Text (`templates/html/review.html`, `templates/html/factsheet.html`). Archivierte Links hängen davon ab, ob die Rezensentin sie gesetzt hat, und auf fehlende Belege weist die Seite nicht hin.

Ableitung:
- R1, R18
- Archivierung besprochener Seiten in `pages/writing-guidelines.xml`

#### US-07 Zitierbare Stelle

*Als Methodenforscherin will ich einen einzelnen Absatz einer Rezension zitieren, damit andere mein Argument an genau dieser Stelle prüfen können.*

Akzeptanzkriterium: Eine zweite Person öffnet mit Zitat und Adresse denselben Absatz.

Status: Vorschlag (Agent), 2026-12-25, Anlass offen.

Heute: erfüllt. Jeder nummerierte Absatz hat einen Anker, und der Zitiervorschlag mit DOI verweist auf die Absatznummern (`templates/html/partials/render.html`, `templates/html/review.html`).

Ableitung:
- R2, R17

#### US-08 Korrektur nach der Veröffentlichung

*Als Methodenforscherin will ich sehen, ob und wie eine Rezension nach ihrem Erscheinen geändert wurde, damit ich keine überholte Aussage weitergebe.*

Akzeptanzkriterium: An einer korrigierten Stelle liest die Forscherin den ursprünglichen Wortlaut, die Erläuterung und das Datum, soweit sie verzeichnet sind.

Status: Vorschlag (Agent), 2026-12-25, Anlass offen.

Heute: erfüllt für Korrekturen, die im TEI als solche ausgezeichnet sind (`templates/html/partials/apparate.html`, `templates/html/partials/render.html`). Eine nicht ausgezeichnete Änderung ist auf der Seite nicht erkennbar.

Ableitung:
- R19
- [[INDEX#Amendment]]

### Eine Ressource rezensieren

Die Rezensentin wählt eine Ressource, prüft sie anhand des Katalogs und verantwortet Text und Fragebogen gemeinsam.

#### US-09 Eine Ressource zum Rezensieren wählen

*Als Rezensentin will ich wissen, ob eine Ressource schon besprochen oder vergeben ist und ob die Redaktion sich eine Rezension wünscht, damit ich keine Arbeit doppelt beginne.*

Akzeptanzkriterium: Für eine Ressource ihrer Wahl beantwortet die Rezensentin alle drei Fragen, und die Angaben widersprechen sich nicht.

Status: Vorschlag (Agent), 2026-12-25, Anlass offen.

Heute: teilweise. Die Angaben verteilen sich auf `/resources/`, `pages/reviewers/projects-for-review.xml` und `pages/projects-currently-under-review.xml`. Die dritte Seite fehlt in der Navigation (`config/navigation.yaml`). Einzelne Ressourcen stehen zugleich als gewünscht und als vergeben in den Listen, etwa die Sämtlichen Schriften Alexander von Humboldts.

Ableitung:
- R7, R10

#### US-10 Die eigene Rezension vor dem Erscheinen prüfen

*Als Rezensentin will ich meinen Text mit Abbildungen, Anmerkungen und Factsheet in der künftigen Form lesen, bevor er erscheint, damit ich Fehler der Umsetzung melden kann, solange sie sich noch beheben lassen.*

Akzeptanzkriterium: Die Rezensentin öffnet den Entwurf ohne eigene Installation, vergleicht ihn mit ihrem Manuskript, und Dritte haben keinen Zugang.

Status: Vorschlag (Agent), 2026-12-25, Anlass offen. Die gemeinsame Vorschau für Redaktion und Autorinnen ist als Ziel in `docs/redaktionsleitfaden.md` festgehalten, eine Äußerung von Rezensentinnen dazu nicht.

Heute: teilweise. Der Build erzeugt Entwürfe mit Artikelansicht und Factsheet (`src/build.py`, Option `--include-drafts`). Der geschützte Ort, an dem Außenstehende sie lesen könnten, ist nicht entschieden ([[workflow#Offene Redaktionsentscheidungen]], Punkt 1).

Ableitung:
- A7
- [[workflow#Schritt 1 — Testumgebung (Begutachtung vor Freischaltung)]]

### Mit den Daten der Rezensionen weiterforschen

Die Datenseite bietet empirische Daten über Rezensionen und besprochene Ressourcen für eigene Untersuchungen an.

#### US-11 Fragebogendaten in der eigenen Auswertung

*Als Methodenforscherin will ich die Antworten aller Fragebögen mit Frage, Ressource und Rezension übernehmen, damit ich nach eigener Definition auszählen und jede Zahl auf die Rezension zurückführen kann.*

Akzeptanzkriterium: Die Forscherin zählt für eine Frage die Antworten selbst aus, kommt auf die in `/data/questionnaires/` gezeigte Zahl und nennt Stand und DOI der verwendeten Rezensionen.

Status: Vorschlag (Agent), 2026-12-25, Anlass offen.

Heute: teilweise. `/api/corpus.json` enthält Fragen, gewählte Antworten, DOI und Erzeugungsdatum und ist von den Seiten zu Charts und Fragebögen verlinkt (`src/render/corpus_dump.py`, `content/data-questionnaires.md`). Eine Tabelle wird nicht angeboten, und die Seite `pages/data.xml` nennt den Abzug nicht.

Ableitung:
- R9, R15, A5

### Was die Epics auslassen

Die redaktionelle Pflege, die Herausgabe eines Issues, die Schnittstellen für Aggregatoren und die Nutzungsmessung stehen als R10, R11, R11.5, R15 und R16 in Abschnitt 5. Sie betreffen den Betrieb der Zeitschrift. Fragen, die eine Erschließung des Volltexts voraussetzen, führt [[exploration#3. Forschungsfragen]] als Teil B, ohne dass Forschende sie erhoben hätten.

## 5. Funktionale Anforderungen

R1 bis R19 sind Anforderungen an die Site. Ihre Leitsätze haben die Form einer Story, weil das Dokument sie zunächst so gefasst hat, darunter R15 mit einem automatisierten System als Rolle. Wortlaut und Kennungen bleiben, weil Tests, Code und [[parity]] auf sie verweisen.

### 5.1 Inhaltsbereich

**R1 Rezension lesen.** Als Leserin will ich eine Rezension vollständig im Browser lesen, sodass ich keine Funktion gegenüber der heutigen eXist-Version vermisse.

Akzeptanzkriterien
- Inhaltsverzeichnis mit funktionierenden Sprungankern auf alle Sections (Layout siehe [[interface#5 Rezensionsansicht im Detail]])
- Fußnoten als Tooltip oder als Sprung mit Rücksprung (Mikrointeraktionen: [[interface#11 Mikrointeraktionen]])
- Querverweise innerhalb der Rezension funktionieren als In-Page-Links
- Querverweise mit `K`-Präfix verlinken auf das externe Kriteriendokument an `taxonomy/@xml:base` (siehe [[data#Reference resolution]] für die empirische Grundlage)
- Mehrsprachige Inhalte erhalten das korrekte `lang`-Attribut bis auf Inline-Ebene (siehe [[interface#8 Mehrsprachigkeit]])
- Bibliographie wird am Ende der Rezension gerendert, mit stabilen Ankern pro Eintrag (paralleles Apparate-Layout: [[interface#6 Apparate als parallele Blöcke]])
- Factsheet wird angezeigt und erklärt die Bewertung knapp
- Tags der Rezension werden angezeigt und verlinken auf die Tag-Übersicht

**R2 Rezension zitieren.** Als zitierende Leserin will ich pro Rezension einen sichtbaren Zitiervorschlag, BibTeX und CSL-JSON zum Kopieren.

Akzeptanzkriterien
- Zitiervorschlag im festgelegten Format `Surname, Forename (Year). "Title." RIDE {Issue}, ed. by {Editors}. DOI: {DOI}. Accessed: {Date}.` — Autoren mit Surname-First, Issue-Nummer, vollständige Editor-Liste, DOI, Erscheinungs- bzw. Abrufdatum
- DOI ist Pflichtfeld; ohne DOI bricht der Build mit klarer Fehlermeldung, weil ohne DOI keine zitierfähige Rezension auslieferbar ist
- Kopier-Button für BibTeX
- Kopier-Button für CSL-JSON
- Bei Rolling Issue zeigt der Zitiervorschlag zusätzlich „Accessed: {Build-Datum}", gemäß A1
- Unter dem Zitiervorschlag erscheint die erklärende Mikrokopie „You can use the running numbers on the left side to refer to a specific paragraph." als Hinweis auf die Zitierbarkeit auf Absatzebene

**R3 Rezension herunterladen.** Als Leserin mit Datenpräferenz will ich pro Rezension TEI-XML und PDF herunterladen.

Akzeptanzkriterien
- TEI-XML-Download verlinkt direkt auf die unveränderte Master-Datei in `i-d-e/ride`
- PDF-Download verlinkt direkt auf die in `i-d-e/ride` abgelegte Master-PDF-Datei, gemäß A6
- Beide Downloads sind über die Artefaktnavigation in der Rezensions- und Factsheet-Ansicht erreichbar

**R4 Issue-Ansicht.** Als Leserin will ich pro Issue eine Übersichtsseite mit Issue-Metadaten und Beitragsliste.

Akzeptanzkriterien
- Issue-Titel, Herausgeber, DOI, Erscheinungsdatum sichtbar
- Beitragsliste mit Autoren, Titel, kurzem Abstract
- Reihenfolge der Beiträge ist über die Issue-Konfiguration einstellbar (siehe R11)
- Bei Rolling Issue ist Status sichtbar markiert, gemäß A1

**R18 Factsheet als eigene Seite.** Als Leserin will ich pro Rezension ein vollständiges Factsheet als eigene Unterseite unter `/issues/{N}/{id}/factsheet/`, das die bibliografischen Eckdaten, die Rezensentin, das besprochene Projekt mitsamt seinen Beteiligten und die vollständige, frageweise Fragebogenauswertung zeigt.

ride-static rendert beides: die knappe Aggregat-Box in der Sidebar (Anzahl der „1"-Antworten gegen die Gesamtzahl, R1, [[interface#5 Rezensionsansicht im Detail]]) und — über `src/render/factsheet.py` plus `templates/html/factsheet.html` — die Factsheet-Vollseite mit dem frageweisen Fragebogen. Die Vollseite ergänzt die Sidebar-Fassung, ohne sie zu ersetzen.

Akzeptanzkriterien
- Eigene Seite unter `/issues/{N}/{id}/factsheet/`, aus der Rezension verlinkt; die Sidebar-Box „Factsheet" verweist auf die Vollseite
- Kopf: Titel, Rezensentin mit ORCID, Affiliation, Ort und, sofern im TEI vorhanden, E-Mail, dazu Erscheinungsdatum, DOI, Lizenz
- Block „Reviewed resource": Titel, URI und Abrufdatum (`<date type="accessed">`) des besprochenen Projekts
- Block „People": die Beteiligten des besprochenen Projekts, gruppiert nach Rolle (Editor, Programmer, Advisor, Contributor), aus `relatedItem[reviewed_resource]/bibl/respStmt` (`resp` plus `persName`)
- Block „Questionnaire": die Fragebogenauswertung frageweise, gruppiert nach Sektion (etwa „Documentation"), je Frage Kurz-Label, Frage-Volltext, K-Ref-Kriterienlink und die gewählte Antwort (Yes/No/Not applicable); Anomalie `value=3` wird als nicht-bewertet ausgewiesen, konsistent mit R9
- Footer wie auf allen Seiten (Lizenz, Marke, ISSN, Build-Datum)
- Die Seite ist render-identisch zur Produktion (gleicher Parser, gleiche Templates) und wird ohne Laufzeit-Backend gebaut

Datenmodell (umgesetzt): `Questionnaire` enthält neben den Antworten die Frage-Ebene als `QuestionnaireQuestion` (Kurz-Label, Frage-Volltext, K-Ref-Target, gewählte Antwort, Sektionszuordnung); die TEI-Taxonomie liefert sie pro Frage-Kategorie über zwei `<catDesc>` plus die Antwort-Leafs „Yes"/„No"/„Not applicable" mit `<num>`. `RelatedItem` führt `personnel` als rollengruppierte `(resp, persName)`-Liste aus `bibl/respStmt`. Reviewer-Details, Titel, Erscheinungsdatum, DOI, Lizenz, Issue-Editoren, Reviewed-Resource-Felder und Keywords lagen bereits im Modell vor, sodass die Seite vollständig aus dem Domänenmodell gerendert wird.

Nicht im TEI vorhanden, daher nicht Teil der Seite: „Last updated" (kein `<revisionDesc>` im Korpus; offene Frage in §8, Zeile „Beitrag"). ISSN ist Footer-Konstante (R10), kein Rezensionsfeld.

**R19 Legacy-Parität der Leseansichten.** Als Leserin will ich, dass die statischen Ansichten für Artikel und Factsheet alle leserseitig sichtbaren Funktionen der abgelösten WordPress-Transformationen abdecken, sodass die Umstellung keine gewohnte Funktion verliert. Die PDF-Fassung bleibt unverändert als direkter Link auf das Master-PDF in `i-d-e/ride` (A6).

Akzeptanzkriterien
- Jede in den abgelösten WordPress-Transformationen leserseitig sichtbare Funktion der Artikel- und Factsheet-Ansicht ist in der statischen Fassung abgedeckt, Bestandsaufnahme und geschlossene Paritätslücken führt [[workflow]]
- Eine Funktion ohne Entsprechung wird in [[workflow]] als bewusste Auslassung mit Begründung geführt, stillschweigendes Fallenlassen ist ausgeschlossen

### 5.2 Aggregationsbereich

**R5 Issue-Übersicht.** Als Leserin will ich eine Übersicht aller Issues, sortiert nach Erscheinungsdatum.

Akzeptanzkriterien
- Liste mit Issue-Titel, Erscheinungsdatum, Herausgebern, Anzahl Beiträge
- Verweis auf jeweilige Issue-Ansicht
- Rolling Issues sind als solche markiert

**R6 Tag-Aggregation.** Als Leserin will ich pro Tag eine Übersicht aller Rezensionen mit diesem Tag.

Akzeptanzkriterien
- Globale Tag-Übersicht aus der Navigation erreichbar
- Pro Tag eine Detailseite mit allen zugehörigen Rezensionen
- Tags entstammen vollständig den TEI-Quellen, gemäß A2

**R7 Reviewed Resources.** Als Leserin will ich eine vollständige Liste der besprochenen Editionen mit Verweis auf die Rezension.

Akzeptanzkriterien
- Tabellarische Darstellung mit Titel der Edition, Verantwortlichen, Verweis auf die Rezension
- Generierung vollständig aus TEI, ohne manuelle Pflege

**R8 Reviewer-Liste.** Als Leserin will ich eine Liste aller Rezensentinnen mit Anzahl und Verweis auf ihre Beiträge.

Akzeptanzkriterien
- Alphabetisch sortiert, mit Anzahl Beiträge pro Person
- Detailseite pro Person, mit Beitragsliste aus TEI-Aggregation
- Falls eine Markdown-Profil-Datei existiert, wird ihr Inhalt der Beitragsliste vorangestellt, gemäß A3

**R9 Data-Charts.** Als Leserin will ich aggregierte Auswertungen der Fragebogen-Antworten über das Korpus.

Akzeptanzkriterien
- Charts werden zur Build-Zeit aus den Questionnaire-Daten erzeugt, ohne Laufzeit-Backend
- Mindestens die Visualisierungen, die heute existieren, bleiben erhalten
- Anomalie `value=3` wird konsistent als nicht-bewertet behandelt und in Charts ausgewiesen (siehe [[data]] zur Korpus-Realität von `<num>`)

### 5.3 Editorialbereich

**R10 Statische Inhalte pflegen.** Als Editorin will ich die editorialen Seiten der Site niedrigschwellig pflegen, ohne Build-Tooling oder Programmierwissen.

Akzeptanzkriterien
- Pflegeformat ist TEI unter `pages/` als `pages/<slug>.xml`, eine TEI-Datei je Seite, gemäß A3; die bisherige Markdown-Pflege unter `content/` wird abgelöst
- Jede Seite validiert gegen `schema/ride-pages.rng`, ein minimales RELAX-NG-Profil mit reduziertem teiHeader (publisher, seriesStmt mit Journaltitel und Managing Editors, availability/licence, `idno type="URI"` als kanonische URL) und schmaler Body-Grammatik (div/head, p, list/item, table/row/cell; inline ref, persName, email, hi, lb)
- Bearbeitung über die GitHub-Web-UI ist möglich
- Push auf `main` triggert automatisch einen neuen Build und ein Deployment
- Die folgenden editorialen Seiten existieren als jeweils eigene TEI-Datei unter `pages/`:
  - **About-Untermenü:** Editorial, Publishing Policy, Ethical Code, Team, Peer Reviewers, Contact
  - **Reviewers-Untermenü:** Call for Reviews, Submitting a Review, Projects for Review, RIDE Award 2017–2020
  - **Footer-/Standalone:** Imprint, Reviewing Criteria
  - „List of Reviewers" wird **nicht** als Editorialseite geführt, sondern aus der TEI-Aggregation auf `/reviewers/` erzeugt (R8)
- Die Editorialseiten sind von der Live-RIDE-WordPress-Site wortgetreu nach TEI konvertiert und gegen `schema/ride-pages.rng` validiert. Das Seitenprofil umfasst zusätzlich verbatim Code (Block `<eg>`, inline `<code>`, erzwungen durch writing-guidelines); Bilder werden nicht modelliert, weil kein Seitenbestand ein Inhaltsbild führt (das dekorative Seal auf criteria entfällt als Chrome). Der Build rendert `pages/` per Default, während unter `content/` nur noch generatornahe Datenansichten (`data/charts`, `data/questionnaires`) als Markdown-Fallback verbleiben
- Im Footer jeder Seite stehen sichtbar: Lizenz-Kürzel, Markenname mit aktuellem Jahr, ISSN (`2363-4952`), Link auf Imprint and Privacy
- Im globalen Header steht die Site-Tagline „A Review Journal for Scholarly Digital Editions and Resources" als Untertitel zur Marke RIDE

**R11 Issue-Metadaten pflegen.** Als Herausgeberin will ich pro Issue Metadaten an einer einzigen Stelle pflegen.

Akzeptanzkriterien
- Eine Konfigurationsdatei pro Issue (YAML) hält DOI, Herausgeberangaben, Beitragsreihenfolge, Status (regulär oder rolling)
- Diese Datei ist die einzige Quelle für die Issue-Ansicht
- Inkonsistenzen zwischen Issue-Konfiguration und TEI-Header brechen den Build mit klarer Fehlermeldung

**R11.5 Globale Navigation pflegen.** Als Herausgeberin will ich die globale Navigation (Header-Dropdowns) konfigurieren können, ohne Templates anzufassen.

Akzeptanzkriterien
- Eine Konfigurationsdatei `config/navigation.yaml` führt die fünf Top-Level-Einträge (About / Issues / Data / Reviewers / Reviewing Criteria) und ihre Untermenüs als Liste mit Label und Ziel-URL
- Issues-Dropdown listet die letzten N Issues plus „All Issues" — N und Sortierreihenfolge sind konfigurierbar
- Templates lesen die Navigation aus dieser Datei; Hinzufügen einer neuen editorialen Seite ändert YAML, nicht Template
- Die Navigation wird mit nativen `<details>`-Elementen umgesetzt, kein JavaScript-Framework

### 5.4 Funktionsbereich

**R12 Volltextsuche.** Als Leserin will ich eine Volltextsuche über alle Rezensionen mit Treffern im Kontext.

Akzeptanzkriterien
- Suchindex wird über Pagefind zur Build-Zeit erzeugt, gemäß A4
- Treffer enthalten Rezensionstitel, Issue, kurze Kontextausschnitte
- Sprung in die Rezension landet an der Trefferstelle
- Suche funktioniert offline, sobald die Site einmal geladen wurde

**R13 Sharing.** Als Leserin will ich eine Rezension teilen, mindestens als kopierbarer Link mit Titel.

Akzeptanzkriterien
- URL ist stabil und enthält die `xml:id` der Rezension
- Open-Graph-Metadaten sind gesetzt, sodass Vorschauen in sozialen Netzen sinnvoll aussehen

**R14 Kontakt.** Als Leserin will ich Redaktion und Herausgebende erreichen.

Akzeptanzkriterien
- Sichtbare Mail-Adresse genügt, kein Formular
- Mail-Adresse ist obfuskiert, sodass triviales Scraping erschwert ist

### 5.5 Infrastrukturbereich

**R15 Maschinenschnittstellen.** Als Aggregator will ich Metadaten aller Rezensionen über standardkonforme Schnittstellen abrufen.

Akzeptanzkriterien, gemäß A5
- OAI-PMH-Snapshot wird zur Build-Zeit erzeugt und mit der Site ausgeliefert; Endpoint liefert mindestens Dublin Core
- Pro Rezensionsseite ist JSON-LD mit `schema.org/ScholarlyArticle`-Markup eingebettet
- Vollständiger Korpus-Dump als JSON ist über stabile URL erreichbar
- Sitemap nach Standard ist vorhanden

**R16 Tracking.** Als Betreiberin will ich Nutzungszahlen ohne personenbezogene Cookies erheben.

Akzeptanzkriterien
- Matomo oder gleichwertig im cookielosen Modus
- Tracking-Consent-Banner entfällt, wenn keine Cookies gesetzt werden
- Sichtbarer Hinweis im Impressum bleibt

**R17 Stabile URLs.** Als Leserin und Aggregator will ich, dass einmal vergebene URLs dauerhaft funktionieren.

Akzeptanzkriterien
- URL-Schema ist in `docs/url-scheme.md` dokumentiert und unter Versionierung
- Anker innerhalb einer Rezension verwenden die `xml:id` der TEI-Quelle (siehe [[data#ID format conformance]] zur Garantie der Eindeutigkeit pro Datei)
- URL-Schema reserviert ein optionales Versionssegment für spätere Snapshot-Strategie, gemäß A1
- Spätere Umbenennungen erzeugen Meta-Refresh-Redirects auf den neuen Pfad
- Legacy-Factsheet-URLs `/issues/issue-{N}/{slug}/factsheet/` erhalten einen Meta-Refresh-Redirect auf `/issues/{N}/{id}/factsheet/` (R18)

## 6. Nicht-funktionale Anforderungen

**N1 Read-only-Pipeline.** Die Pipeline schreibt niemals in TEI-Dateien zurück. Erweiterungen am TEI sind ausschließlich redaktionell, die Pipeline reagiert lesend und mit dokumentierten Erweiterungspunkten.

**N2 Erweiterbarkeit.** Neue TEI-Elemente, neue Attributwerte, geänderte Textknoten-Behandlung und nachgelagerte Build-Auswirkungen sind in `docs/extending.md` dokumentiert. Präsentationsänderungen erfolgen direkt in `templates/html/partials/render.html` und `static/css/ride.css`; strukturell neue Semantik erfordert zusätzlich Änderungen an Datenmodell und Parser.

**N3 Validierung als eigene Schicht.** Eine Pre-Build-Validierung gegen RelaxNG und Schematron erzeugt einen menschenlesbaren Bericht pro Datei. Sie ist unabhängig vom Build aufrufbar.

**N4 Reproduzierbarkeit.** Jeder Build erzeugt eine `build-info.json` mit Korpus-Version, Schema-Version, Kriterien-Version und Commit-Hash.

**N5 Barrierefreiheit.** Mindestziel WCAG 2.2 AA, mit Schwerpunkt auf Sprachpropagation, Tabellen-Header, Alt-Texten und Tastaturnavigation. Operative Ausführung in [[interface#9 Barrierefreiheit]].

**N6 Lizenzklarheit pro Artefakt.** Lizenz pro Rezension ist sichtbar gerendert. README dokumentiert getrennt die Lizenz für HTML-Output, kopierte Bilder und den Code der Pipeline.

**N7 Build-Bericht.** Nach jedem Build entsteht ein aggregierter Bericht aller Warnungen, gruppiert nach Rezension und Typ.

**N8 Übergabefähigkeit.** `CONTRIBUTING.md`, [[architecture]] (`knowledge/architecture.md`) mit Diagramm und ein Troubleshooting-Abschnitt sind Bestandteil des Repositorys, sodass Mitarbeit innerhalb eines halben Tages produktiv möglich ist.

**N9 Performance.** Build des vollen Korpus innerhalb von zwei Minuten auf einem aktuellen Notebook. Inkrementelles Build ist konzeptionell vorgesehen, aber nicht zwingend implementiert.

**N10 Single-Workflow-Build.** Der gesamte Build läuft in einer einzigen Workflow-Datei `.github/workflows/build.yml`. Trigger sind Pushes auf `main`, die TEI-Quellen, redaktionelle Dateien oder Pipeline-Code betreffen.

## 7. Out of Scope und zurückgestellt

Snapshot-Versionierung für Rolling Issues ist als spätere Erweiterung vorgesehen; das URL-Schema lässt sie zu, ohne sie zu erzwingen.

Designsystem jenseits eines minimalistischen CSS ist eigene Iteration.

Migration der WordPress-Tags ist eine einmalige redaktionelle Aufgabe vor dem ersten Produktiv-Build, nicht Teil der Pipeline.

Wordcloud-Slider auf der Startseite sind out, gemäß [[interface#3 Bewertung des heutigen UI]]. Die statischen Wordcloud-Thumbnails als Vorschau-Bilder pro Review-Eintrag auf der Issue-Seite sind Teil des Designs — andere Funktion (visueller Anker neben Citation und Abstract-Excerpt), nicht als alleiniger Einstieg.

Kontaktformular mit serverseitiger Verarbeitung ist nicht vorgesehen.

Inkrementelles Build mit Caching ist konzeptionell vorgesehen, wird aber erst implementiert, wenn die Build-Zeit das erforderlich macht.

## 8. Migrationsvertrag (heute → künftig)

Die folgende Tabelle bildet jede heutige Komponente der RIDE-Site auf den Zielzustand ab. Offene redaktionelle und betriebliche Entscheidungen sind kanonisch in [[workflow#Offene Redaktionsentscheidungen]] gebündelt.

| Komponente | Heute | Künftig | Phase |
|---|---|---|---|
| Startseite | Statische Texte plus Slider | Drei Inhaltsblöcke ohne Slider gemäß [[interface]] | 8, 10 |
| About | Statische Texte | TEI unter `pages/` (About-Untermenü), validiert gegen `schema/ride-pages.rng`, Pflege über GitHub-Web-UI | 9 |
| Issues | Issue-Titel, Hrsg., Beiträge mit Autor, DOI | Issue-YAML als alleinige Quelle, Konsistenzcheck gegen TEI-Header bricht den Build | 9 |
| Rolling Issue | implizit | Statusmarker in Issue-YAML, Zitiervorschlag mit Abrufdatum, optionales Versionssegment in URL reserviert | 8, 9 |
| Navigation | Manuell gepflegt | `config/navigation.yaml` als Single Source of Truth: fünf Top-Level-Dropdowns (About / Issues / Data / Reviewers / Reviewing Criteria) mit Untermenüs auf Editorial-TEI-Seiten unter `pages/` oder Aggregations-URLs; Issues-Dropdown listet die letzten N Issues plus „All Issues" | 9, 10 |
| Beitrag (Rezensionsansicht) | Bestehendes Layout | Jinja-HTML aus dem Domänenmodell, Apparate parallel, reduzierte Sidebar (TOC, Meta, Cite); TEI- und PDF-Links direkt auf `i-d-e/ride` (A6) | 8 |
| Tags | TEI plus WordPress, teils divergent | Aus TEI generiert; einmalige Konsolidierung der WordPress-Tags vor erstem Produktiv-Build, danach WordPress als Tag-Quelle abgeschaltet (A2) | Vor 6 (redaktionell), 10 |
| Factsheet | Bestehende Anordnung | Aus Questionnaire-Datenmodell gerendert, separate Meta-Box entfällt | 8 |
| Data | Intro plus iframe-Charts aus eXist via XQuery, Erfassung über LimeSurvey → HTML → TEI | Charts zur Build-Zeit aus Questionnaire-Daten ohne Laufzeit-Backend, `data/charts` und `data/questionnaires` mit Markdown-Fallback unter `content/`; Anomaliewert `value=3` als nicht-bewertet ausgewiesen | 10 |
| Reviewed Resources | Aus eXist generiert | Aus TEI generiert, ohne manuelle Pflege | 10 |
| Reviewers | Statisch plus „project under review" | Liste alphabetisch aus TEI; optionale Profilseite wird der Beitragsliste vorangestellt | 9, 10 |
| Review Criteria | Statisch | TEI unter `pages/criteria.xml`; `#K`-Refs aus Rezensionen werden gegen externe Kriteriendokument-URL aufgelöst | 7, 9 |
| Kontaktformular | Mailto plus Formular | Sichtbare obfuskierte Mail-Adresse, kein Formular | 9 |
| Volltextsuche | Eigene Implementierung | Pagefind, Index zur Build-Zeit, Suche client-seitig mit Kontextausschnitt | 11 |
| Impressum | Statisch | TEI unter `pages/imprint.xml` mit Hinweis auf cookieloses Tracking | 9 |
| Tracking | Matomo mit Cookie-Snippets | Matomo cookielos, ohne Consent-Banner | 15 |
| Social-Buttons | Vorhanden | Entfallen zugunsten von Open-Graph-Metadaten und Copy-Link | 8 |
| OAI-PMH | Dynamisch | Statischer Snapshot mit Query-String-Routing, Dublin-Core-Mindestmetadaten | 12 |
| Statische Texte (WordPress) | In WordPress gepflegt | Als TEI unter `pages/` überführt, validiert gegen `schema/ride-pages.rng` (A3, R10); unter `content/` bleiben nur generatornahe Datenansichten (`data/charts`, `data/questionnaires`) als Markdown-Fallback | Vor 9 (redaktionell) |

## 9. Offene Fragen

Die laufenden redaktionellen und betrieblichen Entscheidungen (Staging, DOI- und DOAJ-Übergabe, OAI-Betrieb, Freischaltungsmechanik, Ablagepfad von Wordclouds und `metadata.yaml` in `i-d-e/ride`, WordPress-Tag-Konsolidierung nach A2, Seiten außerhalb des Menüs, Fragebogen-Labels, Editorials und Transformationspipeline) liegen kanonisch in [[workflow#Offene Redaktionsentscheidungen]]. Die Optionen für die geschützte Begutachtungsumgebung stehen in [[pipeline#Staging — Begutachtungsumgebung (Entscheidung offen)]].

Darüber hinaus bleiben drei produktbezogene Detailfragen offen:

- **Rolling Issues und Startseite.** Welcher Statuswechsel im Issue-YAML schließt ein Rolling Issue ab, ob „first / last updated" neben dem Build-Datum sichtbar wird und ob ausgewählte Startseiten-Rezensionen manuell oder regelbasiert bestimmt werden.
- **Redaktionelle Vorstufe.** Ob künftig eine automatisierte Konversion eingehender Manuskriptformate nach TEI als optionale Vorstufe ergänzt wird.
- **Domain und Hosting-Pfad.** Die endgültige Festlegung zwischen eigener Domain (`ride.i-d-e.de`) und Projektpfad (`i-d-e.github.io/ride-static`) bindet das URL-Schema (R17) und die Auslieferung größerer statischer Artefakte.
