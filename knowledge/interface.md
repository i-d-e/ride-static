---
title: Interface
project:
  name: ride-static
  repository: https://github.com/i-d-e/ride-static
method:
  name: Promptotyping
  url: https://dhcraft.org/excellence/blog/Promptotyping
status: active
created: 2026-04-28
updated: 2026-12-11
version: 0.1
topics:
  - "[[Scholar-Centered Design]]"
  - "[[Web Accessibility]]"
related:
  - "[[specification]]"
  - "[[architecture]]"
  - "[[pipeline]]"
---

# Interface — RIDE Static Site

> Visuelles und interaktives Design. Geschwistermodul zu [[specification]] (was) und [[architecture]] (Datenflüsse, Domänenmodell).

## 1. Zweck

Dieses Dokument beschreibt das visuelle und interaktive Design der statischen RIDE-Site und begründet die Designentscheidungen. Es steht neben [[specification]] und [[architecture]] und legt fest, wie die Site gesehen und bedient wird. Ziel ist kein vollständiges Designsystem, sondern eine knappe, begründete Festlegung, aus der die Templates und das Stylesheet unmittelbar folgen.

## 2. Designhaltung

Vier Prinzipien bestimmen das Design.

**Strukturelle Strenge vor visueller Geste.** Die akademische Qualität der Rezensionen liegt in ihrer Apparatik, nicht in ihrer Optik. Das UI macht die Apparatik sichtbar und gibt ihr formales Gewicht, ohne ornamentale Mittel.

**Lesbarkeit als primäre Funktion.** Eine RIDE-Rezension wird gelesen, oft länger als 20 Minuten. Schriftwahl, Größe, Zeilenhöhe und Spaltenbreite werden auf Lesedauer ausgelegt, nicht auf Erstwirkung.

**Apparate visuell differenziert.** References, Figures, Notes und Meta sind verschiedene Funktionen und brauchen erkennbar verschiedene Formen.

**Designsparsamkeit, nicht Designarmut.** Wenig Farbe, wenig Variation, klare Hierarchien, aber gepflegt. Sparsamkeit ist eine Entscheidung, kein Ausweg.

## 3. Bewertung des heutigen UI

Die heutige Site funktioniert und bewahrt die akademische Strenge der Inhalte. Sie hat aber sechs konkrete Schwächen, die in der Neufassung adressiert werden.

**Apparate undifferenziert.** References, Figures und Notes erscheinen im gleichen kleinen grauen Listenstil. Der Lesefluss zwischen ihnen ist mühsam, die Funktion jeder Liste verschwimmt.

**Sidebar überladen.** Drei Boxen (Social, TOC, Meta) plus eine Citation-Suggestion konkurrieren um Aufmerksamkeit. Auf Issue- und Rezensionsseiten werden alle drei mitgeführt, obwohl nur eine sinnvoll ist.

**Wordcloud-Slider auf der Startseite.** Wordclouds zeigen Worthäufigkeit, nicht Bedeutung. Die symbolische Umrissform erschwert die Lesbarkeit zusätzlich. Eine echte Inhaltsvorschau ist informativer. Die Wordclouds kommen jedoch in einer **anderen Rolle** zurück, nämlich als **statische Vorschau-Thumbnails** pro Review-Eintrag auf der Issue-Seite. In dieser Rolle dienen sie nicht als alleiniger Einstieg (wie der Slider), sondern als visueller Anker neben Titel, Citation und Abstract-Excerpt, ohne den Slider-Mechanismus zu reproduzieren.

**Suche zu klein.** Das Suchfeld liegt rechts in der Navigationsleiste, ist aber visuell schwach. Bei einem Korpus, das primär durchsucht wird, braucht die Suche prominente Eingabe und sichtbaren Submit-Button; die Position rechts in der Navbar bleibt, die Größe wird ausgebaut.

**Bibliografie und Reviewer verschmolzen.** Im Kopf der Rezension stehen die bibliografische Angabe der besprochenen Edition und die Reviewer-Information in einem Fließsatz. Beide haben verschiedene semantische Funktionen und sollten visuell getrennt erscheinen.

**Numbered paragraphs unsichtbar als Zitieranker.** Die Absatznummern sind reine Sprunglinks. Dass jeder Absatz zitierfähig ist, erschließt sich Leser-Innen nicht.

## 4. Layout-Architektur

Das Grundraster hat eine maximale Breite von 1150 Pixeln, mit einer 720 Pixel breiten Inhaltsspalte und einer 280 Pixel breiten Sidebar, dazwischen 60 Pixel Lücke. Die Breite hält Zeilen unter etwa 80 Zeichen, was für eine Sans-Serif-Lesefläche (Abschnitt 7) ergonomisch ist; die Sidebar bekommt Platz für Citation Suggestion und Meta ohne Umbruch-Akrobatik.

Über dem Inhaltsraster steht ein zweiteiliger globaler Header. Die obere Zeile ist eine **Brand-Zeile** mit zwei festen Bestandteilen: links die Marke RIDE als Wortmarke (28 Pixel, Bold) plus die **Tagline** „A Review Journal for Scholarly Digital Editions and Resources" als zweite Zeile direkt darunter, rechts das **kombinierte IDE/RIDE-Logo** als Bildmarke (PNG unter `static/images/logo-ide.png`, Höhe maximal 60 Pixel) als Link auf [https://www.i-d-e.de](https://www.i-d-e.de). Das Logo hat den Alt-Text „IDE — Institute for Documentology and Scholarly Editing", weil es semantisch das herausgebende Institut markiert; die Wortmarke RIDE links bildet die Marke des Journals selbst ab. Die **Navigationsleiste** liegt unmittelbar darunter als eigenes dunkelgraues Band (`#333`, weiße Links, mockup-aligned) mit fünf Top-Level-Einträgen (siehe unten); ein dediziertes **Suchfeld** liegt rechts in derselben Zeile (Pagefind-UI).

Die globale Navigation hat fünf Top-Level-Einträge:

| Top-Level | Untermenüs |
|---|---|
| **About** | Editorial, Publishing Policy, Ethical Code, Team, Peer Reviewers, Contact |
| **Issues** | All Issues plus die letzten N Issues als Schnellzugriff (Reihenfolge in `config/navigation.yaml`) |
| **Data** | Overview, Download and API, Questionnaires, Charts, Tags, Reviewed Resources |
| **Reviewers** | Call for Reviews, Submitting a Review, Projects for Review, RIDE Award 2017–2020, List of Reviewers |
| **Reviewing Criteria** | Direkter Link, kein Dropdown |

Die Dropdowns werden mit nativen `<details>`-Elementen umgesetzt (kein JavaScript-Framework, keine Bootstrap-Komponente); CSS gibt ihnen die Anmutung einer klassischen Hover-/Click-Navigation. Die Liste der Untermenüs ist in `config/navigation.yaml` konfigurierbar, sodass redaktionelle Erweiterungen ohne Template-Änderung möglich sind.

Sieben Seitentypen folgen dem Inhaltsraster unter dem Header. Die **Startseite** ist als fünfteiliger Vertikal-Stack gesetzt:

1. **Lede-Sektion** — sr-only `<h1>` mit dem Site-Titel (für Screen-Reader und SEO), darunter eine Ein-Satz-Lede mit den Korpus-Kennzahlen (Reviews- und Issue-Anzahl), z. B. „A peer-reviewed journal of scholarly digital editions. {N} reviews across {M} issues.".
2. **Lede-Panel** — das erste Home-Widget (`01-welcome`) wird als breites, rahmenloses Einleitungs-Panel auf hellgrauem Hintergrund (`--ride-bg-muted`) mit etwas größerem Lesefließtext gesetzt. Es enthält die zentrale Mission-Beschreibung des Journals.
3. **Current issue** — Section-Heading „Current issue" mit Issue-Nummer plus Beitragskarten als auto-fill-Grid (Mindestbreite 360px, gleichmäßig auf der Page-Max-Breite verteilt).
4. **Action-Widgets** (News, Call for Reviews, Open Data, Follow us) als 2×2-Grid auf Desktop, gestapelt auf Mobile. Inhalt aus `content/home/02–05-*.md`.
5. **Browse** — eine ruhige Reihe Text-Links unter einer Hairline (All issues, Tags, Reviewers, Reviewed resources). Ersetzt die früheren Pillen, weil sie wie Filterelemente aussahen statt wie redaktionelle Navigation.

Alle Home-Widgets liegen als Markdown unter `content/home/<NN-slug>.md` und werden von `src.render.editorial.discover_home_widgets` geladen; Ordnung folgt dem numerischen Präfix. Redaktion ändert Inhalt ohne Template-Anfassen.

Die **Issue-Übersicht** ist eine reine Liste der Issues, sortiert nach Erscheinungsdatum, mit Rolling-Issue-Markern. Die **Issue-Ansicht** ist als redaktionelle Liste statt als Karten-Grid gesetzt. Im Header ein Lead-Satz im Stil der Live-Site („Edited by … . {Date}{ – present (rolling release)}. DOI: …."), mit Daten aus `issues/{N}/metadata.yaml` (per-Issue-Konfiguration mit Title, DOI, Editors, Datum, Status). Pro Review folgt ein **Rich-Entry-Block** mit fünf Bestandteilen: Wordcloud-Thumbnail (160×160 px, lazy-loaded, Quelle `static/images/wordclouds/{review_id}.{png|jpg}`, fehlende Thumbnails klappen die Bildspalte über `:has()`-Fallback weg), großer Titel-Link, Edition-Citation kursiv mit URL und Last-Accessed-Datum, Reviewer-Inline mit Affiliation, Abstract-Excerpt auf etwa 360 Zeichen am Wortende getrimmt mit Unicode-Ellipse. Unter 720 Pixel schrumpft das Thumbnail auf 96×96 und der Titel auf h3-Größe.

Die **Rezensionsansicht** ist die Hauptansicht (Abschnitt 5). Die **Factsheet-Vollseite** (R18) ist ein eigener Seitentyp unter `/issues/{N}/{id}/factsheet/`, der den vollständigen Fragebogen pro Frage rendert. Die Seite nutzt eine breitere Einspaltenansicht. Ihr Kopf gruppiert die Publikationsmetadaten, die rezensierte Ressource und die beteiligten Personen in klar abgegrenzten Bereichen. Jede Frage bildet einen eigenen Block mit Kriterienverweis, Fragetext und ausdrücklich bezeichnetem Antwortwert. Review und Factsheet nutzen dieselbe Artefaktnavigation mit Review, Factsheet, TEI XML und PDF. Der Hilfetext je Kriterium liegt als natives `<details>`-Toggle direkt an der Frage, Inhalt aus `content/factsheet-help/{se,tc,te}.md` (redigierbares Markdown, geladen über `src/render/factsheet.py`); im Print ist das Toggle ausgeblendet. Freitext-Auswahlantworten (das TEI-`<gloss>` ohne `@type`) erscheinen als „Other: …". Compound Reviews, die mehr als eine Ressource bewerten, erhalten pro Fragebogen-Block eine eigene Überschrift je rezensierter Ressource. **Aggregationsseiten** (Tags, Reviewer, Reviewed Resources, Data) bieten eine Sortier- und Filterleiste oben und eine Liste oder Tabelle als Inhalt. Die **Reviewed-Resources-Tabelle** setzt pro Zeile den kanonischen Werktitel als einzigen Link; die verantwortlichen Personen und das Erscheinungsjahr stehen darunter als gedämpfte Credits-Zeile, Rollenlabel und Zugriffsdatum bleiben dem Factsheet vorbehalten. Platzhalter-Namen (redaktionelle N.-N.-Marker) werden aus der Credits-Zeile gefiltert, sodass nur belegte Personen erscheinen. **Editorialseiten** (About, Imprint, Reviewing Criteria plus die weiteren editorialen Pages aus den About- und Reviewers-Untermenüs) werden aus TEI unter `pages/<slug>.xml` gespeist (validiert gegen `schema/ride-pages.rng`), über `editorial.html` gerendert und verwenden nur die Inhaltsspalte ohne Sidebar.

## 5. Rezensionsansicht im Detail

Der **Kopfbereich** umfasst drei Bestandteile in dieser Reihenfolge. Der **Titel** als prominentes Heading-Element. Direkt darunter die **bibliografische Angabe der besprochenen Edition** als eigener Absatz: Werktitel in Italic, Editorenliste mit `(ed.)`, Erscheinungsjahr, URL und Last-Accessed-Datum bei Online-Quellen. Im selben Absatz nahtlos angeschlossen die **Reviewer-Information** in der Form „Reviewed by ⟨Autoritäts-Badge⟩ Vorname Nachname (Affiliation), email@example.org." als Inline-Prosa statt strukturierter Liste, damit die bibliografische und die Reviewer-Information zusammen als ein zusammenhängender Eingangssatz lesbar sind. Das **Autoren-Identifier-Badge** zeigt das Label der erkannten Autorität (ORCID, GND oder VIAF) und verlinkt auf die normalisierte URI; ein nicht klassifizierbarer `@ref` (Junk) rendert Text ohne Link. Dieselbe Badge-Logik gilt in Factsheet- und Reviewer-Templates. Strukturelle Auszeichnung (BEM-Klassen, Identifier-Link) bleibt darunter erhalten. Die Reviewer-E-Mail wird als obfuskierter Text-Span ohne `mailto:` gerendert; ein aus der verschleierten Form gebauter `mailto:`-Link wäre eine ungültige URL, deshalb enthält der Span nur den maskierten Anzeigetext.

Das **Abstract** erscheint als leicht hinterlegter Block mit einem eigenen Heading „Abstract", das den Block sowohl visuell als auch semantisch (für Screenreader) öffnet. Das Heading ist ein `h2` (per Stylesheet auf h3-Größe gesetzt), sodass die Dokument-Gliederung vom Review-Titel-`h2` keine Ebene überspringt. Das Heading dient als deutlicher Funktions-Anker, sodass Leser:innen den Abstract sofort erkennen und Screenreader in Heading-Listen navigieren können.

Im **Hauptteil** verwenden Top-Level-Sektionen h3-Headings, Sub-Sektionen h4 (der Review-Titel ist h2, die globale Tagline-Zeile h1). Numbered paragraphs zeigen die Absatznummer dezent am linken Rand der Inhaltsspalte, außerhalb des Lesefließtexts. Hover über die Nummer aktiviert eine Copy-Link-Aktion. Eingebettete Bilder erscheinen mit Caption darunter, Caption-Text in kleinerer Schrift und gedämpfter Farbe. Inline-Verweise auf `Fig. N` zeigen beim Hover eine kleine Vorschau (Tooltip mit Thumbnail und Caption-Beginn).

Der **Apparate-Block** (References, Figures, Notes) wird als klar getrennte Sub-Blöcke unter einer gemeinsamen Trennlinie gesetzt, mit eigenem h3-Header pro Sub-Block (Abschnitt 6). Ein vierter Sub-Block „Amendments" tritt hinzu, sobald eine Rezension nachträgliche Korrekturen enthält.

**Lizenz und Provenance** stehen am Seitenende in einer dezenten Footer-Zeile innerhalb der Inhaltsspalte. Lizenz, Build-Datum, optional Commit-Hash. Begründung ist [[specification#N6 Lizenzklarheit pro Artefakt]]. Die DOI selbst lebt in der Sidebar (siehe nächster Absatz), nicht im Footer, weil sie Identifier und kein Provenance-Marker ist.

Die **Sidebar** enthält fünf Boxen in dieser Reihenfolge:

1. **Table of Contents** — immer, mit den Section-Headings als Sprung-Anker.
2. **Factsheet** — die Vollständigkeit des Fragebogens als beantwortete Fragen gegen vorhandene Fragen, ergänzt um den Link „Full factsheet" auf die Factsheet-Vollseite unter `/issues/{N}/{id}/factsheet/` (R18, §4). Ausgewählte Antwortwerte werden nicht als Qualitätswert interpretiert.
3. **Meta** — Published-Datum, DOI und als letzte Zeile das Lizenz-Kürzel (z.B. „CC BY 4.0", abgeleitet aus der Lizenz-URL). Die Dateizugänge stehen gesammelt in der Artefaktnavigation der Inhaltsspalte.
4. **Citation Suggestion** — der Zitiervorschlag im Format `Surname, Forename (Year). "Title." RIDE {Issue}, ed. by {Editors}. DOI: {DOI}. Accessed: {Date}.`, gefolgt von einer italic-Mikrokopie „You can use the running numbers on the left side to refer to a specific paragraph." Direkt darunter die Kopier-Buttons für BibTeX und CSL-JSON.
5. **Tags** — alphabetisch sortierte Liste der Keywords als Inline-Tag-Pillen, jeweils mit Link zur Tag-Detailseite.

Share-Buttons entfallen zugunsten von Open-Graph-Metadaten und der Copy-Link-Aktion auf Absatzebene. Begründung ist die geringe tatsächliche Nutzung von Share-Buttons in akademischen Kontexten.

## 6. Apparate als parallele Blöcke

Die heutige sequenzielle Anordnung (References, Figures, Notes als drei aufeinanderfolgende Listen in identischem Stil) wird ersetzt durch ein paralleles Layout. Die drei Apparate stehen unter einer gemeinsamen Trennlinie, jeder mit eigenem Sub-Header, in einem dreispaltigen Block auf Desktop und gestapelt auf Mobile.

Die Begründung ist funktional. References dienen dem Beleg, Figures dem visuellen Apparat, Notes dem Kommentar. Ihre parallele Setzung macht ihre parallele Funktion sichtbar und erlaubt Leser-Innen, gezielt auf den jeweiligen Apparat zuzugreifen, statt sich durch alle drei zu lesen.

Bidirektionale Verlinkung ist in allen Apparaten Pflicht. Jede Figure-Nummer in der Liste verlinkt zurück zur Bildposition im Text, jede Footnote zur Aufrufstelle, jede Reference auf die Inline-Erwähnung (sofern eindeutig). Das ist heute uneinheitlich und wird normalisiert.

Ein vierter Apparat-Sub-Block **Amendments** tritt zu References, Figures und Notes hinzu, aber nur wenn eine Rezension nachträgliche Korrekturen enthält (`<mod change="#revisionN">`); Rezensionen ohne Korrektur zeigen ihn nicht. Der Block listet je Korrektur die ursprüngliche Fassung unter „Original", die Ersetzung steht als Inline-Austausch bereits im Fließtext, dazu die Notiz der Rezensentin mit Datum. Die Verlinkung ist auch hier bidirektional: der Inline-Marker an der Korrekturstelle und der Apparat-Eintrag verweisen aufeinander. Modell und Parser-Branch in [[architecture#Domain model]].

References erscheinen in drei Varianten je nach Quellen-Status: direkter Link auf eine lebendige Quelle, DOI-Link sofern vorhanden, oder Webarchiv-Link mit sichtbarem Hinweis „via Wayback Machine, archiviert am …" bei toten Quellen. Letzteres wird im Datenmodell als formale Variante markiert; die Wayback-Erkennung liegt in der Build-Validierung.

Cross-References im Fließtext werden nach `Reference.bucket` ∈ `{local, criteria, external, orphan}` getypt. Der Dispatcher in `templates/html/partials/render.html` vergibt dafür vier CSS-Klassen (`ride-ref--local`, `ride-ref--criteria`, `ride-ref--external`, `ride-ref--orphan`). Local-Refs springen zum lokalen Anker, criteria-Refs öffnen das externe Kriteriendokument am Anker, external-Refs sind Out-Links, orphan-Refs werden als grauer Plain-Text mit `aria-disabled` gerendert.

## 7. Typografie und Lesbarkeit

Schriftwahl ist **eine** seriöse Sans-Serif für die gesamte Site (Body, UI, Headings). Source Sans 3 ist die primäre Wahl. Aktuell liefert die Site die Schrift nicht selbst aus: `--ride-font-sans` ist ein System-Font-Stack (Source Sans 3 → Source Sans Pro → System-UI), die Schrift greift also nur, wo sie lokal installiert ist. Lokale WOFF2-Auslieferung unter `static/fonts/` ist vorgesehen, aber noch nicht eingebunden (kein `@font-face`, Verzeichnis derzeit leer). Begründung der Single-Family-Entscheidung: einheitliche moderne Anmutung, keine sichtbare Font-Übergangs-Spannung zwischen UI und Lesetext, Reduktion der Familien-Anzahl auf eine Open-Source-Familie mit voller Glyph-Abdeckung für Deutsch, Englisch und romanische Inline-Zitate. Die frühere Doppelschrift-Spec (Serif für Body, Sans für UI) ist mit dem Mockup-Vorbild aufgegeben worden, weil eine gut gesetzte Sans bei 17–18 Pixel und 1.6 Zeilenhöhe auch bei längeren Lesedauern gut lesbar bleibt. Mono bleibt für Code (`<code>`, `<pre>`) als zweite Familie.

Größen sind 18 Pixel für Lesefließtext, 22 Pixel für h3 (Top-Level-Section), 28 Pixel für h2 (Rezensionstitel), 14 Pixel für Sidebar, Apparate und Footer, 12 Pixel als harte Untergrenze auch in Footnoten. Die globale Tagline-Zeile als h1 ist visuell klein gesetzt (etwa 16 Pixel, gedämpft), weil sie als Site-Brand fungiert und nicht mit dem Review-Titel konkurrieren soll. Zeilenhöhe 1.6 für Lesetext, 1.4 für UI.

Hierarchie entsteht primär durch Größe und Weight (Regular 400, Medium 500), nicht durch Farbe oder Hintergrund. Die Farbpalette ist verbindlich gesetzt und mockup-aligned:

| Token | Wert | Verwendung |
|---|---|---|
| `--ride-fg-primary` | `#212529` | Body-Text, Headings |
| `--ride-fg-secondary` | `#4b5560` | Sidebar-Labels, Tagline, Untertitel |
| `--ride-fg-tertiary` | `#5a6371` | Meta-Zeilen, Trennzeichen (WCAG AA 4.7:1) |
| `--ride-bg` | `#ffffff` | Hauptfläche |
| `--ride-bg-muted` | `#f4f6f8` | Abstract-Block, Code, Tag-Pillen |
| `--ride-rule` | `#d4d9df` | Haarlinien, Rule-Trenner |
| `--ride-accent` | `#0d6efd` | Links, Querverweise, Identifier-Badges (ORCID/GND/VIAF) |
| `--ride-accent-hover` | `#0a58ca` | Link-Hover-State |
| `--ride-navbar-bg` | `#333333` | Navigationsleisten-Band (mockup line 12) |
| `--ride-navbar-fg` | `#ffffff` | Nav-Links |

Branding-Refresh (Logo, eigene Farbidentität) bleibt als spätere Iteration zurückgestellt. Die Tokens leben in [`static/css/ride.css`](../static/css/ride.css) und sind die einzige Farbquelle; Komponenten referenzieren ausschließlich Variablen.

Neben den Farben definiert das Stylesheet ein **Spacing- und Form-System**. Die Spacing-Skala ist eine 4-Pixel-Reihe (`--ride-space-1` bis `--ride-space-20`), darüber liegen zwei Section-Rhythmus-Tokens: `--ride-stack-section` (64 Pixel, Abstand zwischen großen Inhaltsblöcken auf Aggregations- und Editorialseiten) und `--ride-stack-block` (32 Pixel, Abstand innerhalb einer Section zwischen einzelnen Blöcken). Form-Tokens fixieren Radius (`--ride-radius` = 4 px für Karten, `--ride-radius-pill` für Tag-Pillen), Schatten (`--ride-shadow-soft` für Ruhezustand, `--ride-shadow-hover` für Hover) und die Standard-Übergangszeit (`--ride-transition` = 160 ms ease-out). Schriftrendering ist auf `font-feature-settings: "kern" 1, "liga" 1, "calt" 1` plus `text-rendering: optimizeLegibility` und Anti-Aliasing-Hinting siteweit eingestellt.

Wiederverwendbare Komponenten-Primitive sind:

- **`.ride-panel`** — geteiltes Karten-Primitiv für Home-Widgets, Sidebar-Boxen (perspektivisch) und Review-Cards. Modifier `--lede` (rahmenlos, hellgrauer Hintergrund, größerer Lesefließtext für Einleitungs-Blöcke), `--action` (kleinere Padding, Hover-Schatten für sekundäre Action-Karten).
- **`.ride-prose`** — Editorial-Output bekommt einheitliche vertikale Rhythmik über `* + *`. Jedes Folgekind erbt automatisch konsistenten Top-Abstand vom Vorgänger.
- **`.ride-section__heading`** — Section-Heading-Pattern auf Aggregations- und Home-Seiten, mit optionalem `.ride-section__heading-meta`-Span für sekundäre Information rechts daneben (etwa die Issue-Nummer).

Diese drei Primitive ersetzen mehrere parallel gewachsene Karten-Patterns und sind die einzige Quelle für Padding, Border, Shadow.

## 8. Mehrsprachigkeit

Rezensionen sind auf Englisch oder Deutsch verfasst, mit häufigen Inline-Zitaten in weiteren Sprachen (Italienisch, Französisch, Spanisch). Das `lang`-Attribut wird auf jeder Ebene korrekt gesetzt, vom `html`-Element für die Seitensprache über die Section-Ebene bei mehrsprachigen Beiträgen bis zum Inline-Span für einzelne fremdsprachige Zitate. Begründung ist sowohl Barrierefreiheit (Screenreader sprechen das Zitat in der richtigen Sprache aus) als auch Suchmaschinen-Korrektheit.

Schriftwahl muss alle relevanten Glyphen sauber abdecken, einschließlich Diakritika und korrekter Anführungszeichen pro Sprache. Das schließt einige weitverbreitete Web-Defaults aus.

## 9. Barrierefreiheit

Mindestziel ist WCAG 2.2 AA gemäß [[specification#N5 Barrierefreiheit]]. Sechs Schwerpunkte sind operativ.

**Tastaturnavigation** reicht bis in jede Sidebar-Box und jeden Apparat-Sub-Block. Fokus-Indikatoren sind sichtbar mit ausreichendem Kontrast: eine generische `:focus-visible`-Regel überschreibt die UA-Defaults für alle interaktiven Element-Familien (`a`, `button`, `input`, `select`, `textarea`, `summary`, `[tabindex]`) und setzt einen 3-Pixel-Box-Shadow (`var(--ride-focus)`), weil die Browser-Defaults zwischen Chrome und Firefox bei dunklen Hintergründen schwach sind und nicht zuverlässig AA-Kontrast erreichen.

**Target Size (WCAG 2.5.8 AA, neu in 2.2).** Pointer-Targets sind mindestens 24×24 CSS-Pixel. Tag-Pillen haben `min-height: 24px` plus `display: inline-flex; align-items: center`, da die kleinere Tag-Schrift die Pille sonst unter die Schwelle schrumpft, ohne dass es im Layout auffällt.

**Alt-Texte** für alle Figures werden aus dem TEI-`figDesc`-Element bezogen. Fehlt `figDesc`, wird `Figure N` als Fallback gesetzt und eine Build-Warnung erzeugt, sodass redaktionelle Lücken sichtbar werden. Wordcloud-Thumbnails auf der Issue-Seite erhalten leeren Alt-Text plus `aria-hidden="true"` am Eltern-Link, weil der Titel-Link daneben die identische Funktion erfüllt und eine zweite ARIA-Stimme Screenreader doppeln würde.

**Tabellen-Header** verwenden `th`-Elemente mit `scope`-Attribut, nicht nur visuelle Auszeichnung.

**Keine redundanten Landmark-Rollen.** Der globale `<header>` und `<footer>` auf oberster Ebene erhalten keine explizite `role`, weil die HTML-Elemente die Banner- und Contentinfo-Landmark bereits liefern und ein zusätzliches `role`-Attribut sie doppeln würde. Ebenso werden **keine verschachtelten Anker** erzeugt: ein Bibliografie-Eintrag wird nur dann als Ganzes in einen Link gehüllt, wenn er selbst keinen `<a>` enthält, weil `<a>` in `<a>` ungültiges HTML ist und Browser den äußeren Anker zerlegen.

**Sprach-Annotation** wie in Abschnitt 8.

**Kein Inhalt** ist ausschließlich über Hover erreichbar. Hover zeigt zusätzliche Hilfen, nie kritische Information.

**Reduced Motion.** Ein Block am Ende des Stylesheets (`@media (prefers-reduced-motion: reduce)`) deaktiviert Animationen und Transitions blanket, sodass die User-Präferenz dem Designwunsch vorgeht.

## 10. Responsive

Drei Breakpoints. Unter 720 Pixel klappt die Sidebar unter den Inhalt und reduziert sich auf das Wesentliche (TOC als ausklappbares Element, Meta knapp, Cite ausklappbar). Zwischen 720 und 1080 Pixel zwei Spalten mit voller Sidebar. Über 1080 Pixel zentriertes Raster mit symmetrischem Außenraum.

Der Apparate-Block stapelt unter 720 Pixel auf eine Spalte, behält aber die visuelle Trennung der drei Sub-Blöcke. Eingebettete Bilder werden auf voller Inhaltsbreite gesetzt. Vorschau-Tooltips entfallen auf Touch-Geräten zugunsten direkter Sprünge zur Figures-Liste.

## 11. Mikrointeraktionen

Vier Interaktionen sind designentscheidend.

**Copy-Link auf Absätze.** Hover über die Absatznummer (oder Tap auf Mobile) zeigt eine Aktion zum Kopieren des Links. Der Link enthält die Rezensions-URL plus Anker auf die `xml:id` des Absatzes. Begründung ist, dass die Zitierfähigkeit auf Absatzebene heute zwar technisch existiert, aber für Leser-Innen nicht entdeckbar ist.

**Tooltip-Vorschau für Inline-Cross-References.** Hover über `Fig. N`, Footnote-Anker oder K-Verweise zeigt eine kleine Vorschau (Bild-Thumbnail, Footnote-Text, Kriteriumstitel). Das spart Sprünge im Text.

**Suche mit Kontextausschnitt.** Pagefind liefert Trefferliste mit Kontextzeile. Klick führt direkt zur Stelle in der Rezension.

**Cite-Aktion.** Kopier-Button für BibTeX und CSL-JSON, mit visuellem Feedback "kopiert" für 1.5 Sekunden.

Alle anderen Interaktionen sind Browser-Standard. Animationen jenseits dezenter Hover-Übergänge entfallen.

## 12. Technische Umsetzung

Die Jinja-Templates bilden je eine semantische Einheit und jeden Seitentyp aus Abschnitt 4 ab. Templates erhalten ausschließlich Domänenobjekte, kein XML, gemäß [[specification#N1 Read-only-Pipeline]] und der Entscheidung „Domain model first" in [[architecture#Renderers]].

Das CSS ist ein einzelnes Stylesheet (`static/css/ride.css`) ohne Build-Schritt und ohne Preprocessor, gemäß [[specification#N8 Übergabefähigkeit]], sodass Anpassungen ohne zusätzliche Toolchain möglich bleiben. Das Panel-Primitiv und die Spacing-Tokens halten die Komponentenregeln kompakt.

JavaScript bleibt auf kleine, unabhängige Vanilla-Module beschränkt (Copy-Link, Cite-Kopieraktion, Pagefind-Integration, Navigation, Explore-View), ohne Framework und ohne Bundling-Pipeline, passend zum Single-Workflow-Build aus [[specification#N10 Single-Workflow-Build]]. Die Dropdown-Navigation aus Abschnitt 4 arbeitet mit `<details>` plus CSS; `nav.js` ergänzt lediglich das exklusive Öffnen (ein geöffnetes Dropdown schließt die übrigen, Klick außerhalb und Escape schließen alle), sodass das native Verhalten ohne JavaScript vollständig bedienbar bleibt.

## 12.5 Print-Stylesheet

Veröffentlichte PDF-Ausgaben werden nicht mehr über WeasyPrint erzeugt, sondern direkt aus `i-d-e/ride` verlinkt ([[specification#A6 PDF-Pfad]]). Der `@media print`-Block in `static/css/ride.css` dient als reines Browser-Print-Stylesheet für den direkten Ausdruck der HTML-Ansichten; WeasyPrint-spezifische Regeln (`@bottom-left`, `@bottom-right`, `string-set`) sind entfernt.

Die Konfiguration:

- **`@page A4` mit 18 mm / 16 mm Außenrand.** Größere Margins sorgen bei textlastigen Rezensionen für einen ruhigen Satzspiegel im A4-Format.
- **Chrome aus.** WIP-Banner, Header, Navbar, Footer, Sidebar, Skip-Link, Cite-Buttons und Factsheet-Hilfe-Toggles sind im Druck über `display: none` ausgeblendet.
- **Identifier auf Seite 1.** Eine print-only `<p class="ride-review__doi-print">` direkt unter dem Review-Header zeigt im Druck die DOI veröffentlichter Reviews bzw. die vorläufige Review-ID bei Drafts; am Bildschirm bleibt sie ausgeblendet.
- **Page-break-Steuerung.** Headings vermeiden Seitenumbrüche direkt nach der Überschrift (`page-break-after: avoid`), Figures und Tabellen vermeiden Umbrüche innerhalb des Blocks (`page-break-inside: avoid`), sodass Captions und Tabellenzellen zusammenbleiben.
- **Links.** Ausgeschriebene URLs brechen sauber um; das Print-Stylesheet hängt keine zweite URL an Linktexte an.

## 13. Bewusst nicht behandelt

Ein vollständiges Designsystem mit Tokens, Themes und Komponenten-Bibliothek ist eigene Iteration. Branding-Refresh (Logo, Farbidentität) ebenfalls. Dark-Mode ist gewünscht, aber nicht für die erste Iteration. Komplexere Visualisierungen für die Data-Seite (interaktive Filter, kombinierte Charts) werden in einer eigenen Iteration auf Basis der dann vorliegenden Statisch-Charts beurteilt.
