# Redaktionsleitfaden für ride-static

Dieser Leitfaden erklärt den Arbeitsablauf hinter der neuen statischen RIDE-Website in Alltagssprache. Er richtet sich an die Redaktion und zeigt an einem konkreten Beispiel, was bei einer neuen Ausgabe, bei einzelnen Korrekturen und bei der Vorschau vor der Veröffentlichung geschieht.

## Drei Repositories mit klaren Rollen

Die neue Infrastruktur trennt Inhalte, Darstellung und unveröffentlichte Entwürfe bewusst auf drei Repositories auf, damit nichts doppelt gepflegt werden muss und fertige Daten immer genau einen Master-Ort haben.

In [i-d-e/ride](https://github.com/i-d-e/ride) liegen ausschließlich die veröffentlichten Publikationsdaten. Jede Ausgabe hat dort einen Ordner wie `issues/issue24/`, und jede Rezension darin ihren eigenen Unterordner mit der TEI-XML-Datei, dem fertigen PDF aus eurem PDF-Workflow und dem Unterordner `pictures/`. Alles, was in diesem Repository liegt, gilt als veröffentlicht und wird von der Website direkt ausgelesen.

In `i-d-e/ride-static` liegt die Website selbst. Dazu gehören der Python-Generator, die HTML-Templates, das Stylesheet, die redaktionellen Seiten wie About, Team oder Impressum unter `pages/`, das Schema und die automatisierten Tests. `ride-static` speichert keine Kopien der veröffentlichten Rezensionen und erzeugt auch keine eigenen PDFs. Die Download-Links für TEI XML und PDF zeigen direkt auf die Originaldateien in `i-d-e/ride`, und die Abbildungen werden beim Bauen der Seite automatisch mitgenommen, damit sie zuverlässig über die Journal-Domain laden.

In `i-d-e/ride-editors` (privat) bleiben unveröffentlichte Entwürfe so lange unter Verschluss, bis Redaktion und Autor:innen sie freigeben. Weil Dateien in einem öffentlichen GitHub-Repository für alle sichtbar sind, gehören unfertige Rezensionen erst dann nach `i-d-e/ride`, wenn sie wirklich erscheinen sollen.

## Eine neue Ausgabe mit fünf Rezensionen veröffentlichen

Angenommen, eine neue Ausgabe 24 mit fünf Rezensionen soll vorbereitet, intern geprüft und anschließend veröffentlicht werden.

### Vorbereitung der fünf Beiträge

Die fünf TEI-Dateien, die zugehörigen Abbildungen und die fünf PDFs entstehen wie bisher. In neuen TEI-Dateien können Abbildungen künftig einfach relativ als `pictures/picture-1.png` verlinkt werden (alte WordPress-Bildadressen werden für bestehende Ausgaben weiter unterstützt). Solange die Rezensionen noch in Prüfung sind, tragen sie im TEI-Header `<revisionDesc status="draft">`. Eine vorläufige `xml:id` wie `draft.mein-beitrag` genügt in dieser Phase, und eine DOI muss noch nicht eingetragen sein.

### Nicht-öffentliche Vorschau für Redaktion und Autor:innen

Die fünf Entwurfsordner landen zunächst im privaten Repository `i-d-e/ride-editors`. Von dort erzeugt `ride-static` mit dem Draft-Build eine Vorschau, in der Artikelansicht, Factsheet und Abbildungen bereits exakt so aussehen wie später auf der echten Website. Der Draft-Status sorgt dafür, dass diese Entwürfe nirgends in öffentlichen Übersichten, Feeds, Suchergebnissen oder der Sitemap auftauchen.

Damit Autor:innen und Redaktion diese Vorschau gemeinsam im Browser prüfen können, ohne dass die Öffentlichkeit mitliest, wird der Vorschau-Build auf einen passwortgeschützten Host gelegt (entweder ein geschützter Bereich auf dem IDE-Server oder eine eigene Preview-Subdomain; die Wahl des Hosts klären wir in Issue #5). Wer eine Vorschau lokal am eigenen Rechner öffnen möchte, findet den Ablauf in der [README.md](../README.md#check-a-review-privately-before-publication) und die lokalen Build-Befehle direkt darunter unter [Local setup and build](../README.md#local-setup-and-build).

### Freischaltung in `i-d-e/ride`

Sobald alle fünf Beiträge abgenommen sind, erhalten die TEI-Dateien ihre endgültige DOI, die dazu passende `xml:id` (also `ride.24.1` bis `ride.24.5`) sowie die Ausgabennummer `24`, und der Draft-Status wird entfernt oder auf `published` gesetzt. Anschließend legt die Redaktion im öffentlichen Repository `i-d-e/ride` den Ordner `issues/issue24/` mit den fünf Unterordnern (`<slug>-tei.xml`, `<slug>.pdf`, `pictures/`) an.

Dazu kommt eine kurze Datei `issues/issue24/metadata.yaml` mit den Angaben auf Ausgabenebene, die nicht in den einzelnen Rezensions-TEIs stehen (bei laufenden Ausgaben wie Ausgabe 19 kommt optional `status: rolling` hinzu, bei regulären Ausgaben entfällt das Feld):

```yaml
issue: '24'
title: 'Issue 24: Scholarly Editions'
doi: 10.18716/ride.a.24
publication_date: 2026-12
editors:
  - name: Ulrike Henny-Krahmer
  - name: Martina Scholger
```

Für Wordcloud-Vorschaubilder ist in Issue #7 noch abzustimmen, an welchem Pfad in `i-d-e/ride` sie künftig liegen sollen. Bis dahin bleiben bestehende Wordclouds unter `static/images/wordclouds/` in `ride-static` und lassen sich bei Bedarf lokal mit `scripts/wordclouds.py` erzeugen. Fehlt eine Wordcloud, zeigt die Ausgabenübersicht den Eintrag sauber ohne Vorschaubild.

### Automatischer Build und Nachlauf

Sobald der automatische Auslöser aus `i-d-e/ride` eingerichtet ist (bis dahin genügt ein Klick auf „Run workflow“ im Actions-Tab von `ride-static`), liest `ride-static` den neuen Stand von `i-d-e/ride` ein, prüft alle XML-Dateien gegen das Schema sowie auf konsistente DOIs und IDs und erzeugt die komplette Website neu. Startseite, Ausgabenübersicht, Seite für Ausgabe 24, alle fünf Rezensionen und Factsheets, Reviewer-Liste, Schlagwortseiten, Diagramme, Volltextsuche, RSS- und Atom-Feeds, Sitemap und OAI-PMH-Abzug aktualisieren sich dabei in einem einzigen Durchlauf.

Die anschließende Metadatenmeldung an DataCite (über die USB Köln) und an das DOAJ läuft zunächst wie bisher weiter. Ob und wie diese Schritte künftig ebenfalls aus der Pipeline unterstützt werden sollen, steht als offener Punkt in [knowledge/workflow.md](../knowledge/workflow.md) (Issue #6 betrifft den Weiterbetrieb oder die Stilllegung des OAI-PMH-Endpunkts).

## Laufende Änderungen an Seiten, Texten und Layout

Nicht jede Änderung betrifft eine Rezension. Für die üblichen redaktionellen Anpassungen an der Website selbst gibt es in `ride-static` feste, kleine Dateien, die sich direkt auf GitHub bearbeiten lassen.

- Redaktionelle Textseiten wie Editorial, Team, Impressum oder Richtlinien liegen als TEI-Dateien unter `pages/`. Der Dateipfad bestimmt direkt die spätere Webadresse, sodass aus `pages/about/team.xml` die Seite `/about/team/` wird.
- Das Hauptmenü der Website steht in `config/navigation.yaml`. Beschriftungen der Oberfläche, etwa für Knöpfe, Überschriften oder das Factsheet, lassen sich zentral in `content/strings.yaml` anpassen.
- Das HTML für Artikelansicht und Factsheet liegt in kompakten Jinja-Templates unter `templates/html/` (`review.html`, `factsheet.html` und `partials/render.html`), die Gestaltung in `static/css/ride.css`.

Bei jeder Änderung in `ride-static` läuft automatisch die gesamte Testsuite über alle veröffentlichten Ausgaben. Wenn eine Anpassung für eine neue Ausgabe versehentlich eine ältere Rezension beschädigt oder ein unbekanntes TEI-Element auftaucht, bricht der Build mit einer klaren Meldung ab, bevor etwas fehlerhaft online geht.

## Wo technische Details stehen

Die kompakte englische Übersicht mit allen lokalen Befehlen steht in der [README.md](../README.md). Wie man ein ganz neues TEI-Element in Parser und Darstellung aufnimmt, erklärt [docs/extending.md](extending.md). Alle Architekturentscheidungen und offenen Fragen der Redaktion sind in [knowledge/INDEX.md](../knowledge/INDEX.md) und [knowledge/workflow.md](../knowledge/workflow.md) gebündelt.
