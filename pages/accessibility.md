---
title: Barrierefreiheitserklärung
layout: page
permalink: /barrierefreiheitserklaerung.html
credits: true
---

# Barrierefreiheitserklärung

## Einleitung

Stadt.Geschichte.Basel hat sich während des Projekts um ein barrierefreies Webangebot bemüht. Alle Inhalte und Dienstleistungen sollten möglichst einfach und uneingeschränkt für Besucher\*innen mit unterschiedlichen Fähigkeiten oder Einschränkungen zugänglich sein. Diese Erklärung gilt für die Forschungsdatenplattform von Stadt.Geschichte.Basel und dokumentiert die umgesetzten Massnahmen.

Das Projekt endet am 31. Dezember 2026. Diese Erklärung beschreibt den Abschlussstand vom 16. Dezember 2026. Danach wird die Website nicht mehr gewartet oder weiterentwickelt. Es gibt keine Zusage zu Schulungen, regelmässigen Prüfungen oder Verbesserungen. Die Website liegt danach als Archiv vor (Quellcode und Website-Archiv auf GitHub und Zenodo). Die Erklärung sichert keine Konformität zu.

## Geltungsbereich

Diese Erklärung gilt für die Forschungsdatenplattform forschung.stadtgeschichtebasel.ch (Sammlung mit den Ansichten Objekte, Zeitachse, Epochen und Tabelle, Objektseiten mit ihren Dialogen, Suche, Datenseite mit den Exporten sowie die Informationsseiten). Ausgenommen sind die Angebote von DaSCH, darunter die Originaldateien, die Ihr Browser direkt von DaSCH lädt, sowie externe IIIF-Viewer und verlinkte Websites. Die beiden anderen Websites haben eigene Erklärungen: [Portal](https://stadtgeschichtebasel.ch/barrierefreiheitserklaerung) und [Dokumentationsplattform](https://dokumentation.stadtgeschichtebasel.ch/products/interna/barrierefreiheit/).

## Standards und Richtlinien

Stadt.Geschichte.Basel hat sich bei der Entwicklung an den [Web Content Accessibility Guidelines (WCAG) 2.1](https://www.w3.org/WAI/standards-guidelines/wcag/glance/) orientiert. Als Zielvorgabe für den Abschlussstand gilt WCAG 2.2, Stufe AA. Diese Erklärung sichert keine Konformität zu. Die von der Web Accessibility Initiative des World Wide Web Consortiums (W3C) erarbeiteten WCAG-Richtlinien umfassen als Grundlagen für uneingeschränkten Zugang und Nutzung einer Website die vier Grundprinzipien Wahrnehmbar, Bedienbar, Verständlich und Robust.

### Wahrnehmbar (perceivable)

Dieses Grundprinzip garantiert den Umstand, dass Informationen und Komponenten der Benutzeroberfläche so dargestellt werden, dass sie wahrnehmbar sind. Beispielsweise reichen Bildbeschreibungen eines Bildes nicht aus, um vollständig sichtbar für alle Nutzer\*innen zu sein. Es ist daher zentral, jeweils neben den Bildunterschriften auch passende Alternativtexte zu schreiben, um für den Screenreader erkennbar zu sein.

### Bedienbar (operable)

Die Komponenten der Benutzeroberfläche und die Navigation müssen bedienbar sein. Das bedeutet konkret, dass die gesamte Funktionalität des Inhalts über eine Tastatur bedienbar ist. Bestenfalls wird ausserdem darauf geachtet, dass die Verwendung anderer Hilfsmittel möglich ist. Ausserdem soll die Website so konzipiert sein, dass die Navigation und das Auffinden von Inhalten möglichst einfach für alle Nutzer\*innen ist.

### Verständlich (understandable)

Informationen und die Bedienung der Benutzeroberfläche müssen verständlich sein. So müssen einerseits die Textinhalte lesbar und verständlich sein. Andererseits muss die Navigation innerhalb der Website nachvollziehbar für alle sein. Zuletzt sollen Eingabehilfen den Nutzer\*innen dabei helfen, unter anderem mit Identifikationsmechanismen Fehler zu vermeiden und zu korrigieren.

### Robust

Der Inhalt muss so robust sein, dass er von einer Vielzahl von user agents, einschliesslich assistierender Technologien, zuverlässig interpretiert werden kann. Dies bedeutet, dass Benutzer\*innen in der Lage sein müssen, auf den Inhalt zuzugreifen, auch wenn sich die Technologien weiterentwickeln.

## Aktueller Status

### Schulung der Mitarbeitenden

Die Mitarbeiter\*innen von Stadt.Geschichte.Basel haben sich während des Projekts im Bereich Barrierefreiheit weitergebildet. So wurde beispielsweise ein Kurs von der ETH Zürich besucht, welcher den Umgang mit Alternativtexten vermittelte. Die Frage «Wie schreibt man gute Alternativtexte?» stand dabei im Zentrum. Anhand von Beispielen unterschiedlicher Bildtypen wurden die Unterschiede zwischen den Alternativtexten analysiert und besprochen. Die Erkenntnisse der Schulung flossen aktiv in die Bildbearbeitungen der Website hinein.

### Verwendete Technologien

Die Forschungsdatenplattform ist eine statische Website. Sie basiert auf [CollectionBuilder](https://collectionbuilder.github.io/cb-docs/docs/accessibility/) und Jekyll und verwendet semantisches HTML. Für einzelne Funktionen nutzt sie Komponenten von Drittanbietern: [Bootstrap](https://getbootstrap.com/docs/5.3/getting-started/accessibility/) und [Bootstrap Icons](https://icons.getbootstrap.com/#accessibility) für die Oberfläche, [Leaflet](https://leafletjs.com/examples/accessibility/) für Karten, [DataTables](https://datatables.net/forums/discussion/comment/239997/#Comment_239997) für Tabellen und Spotlight für die Vollbildansicht von Bildern.

### Prüfung vom 16. Dezember 2026

- **Grundlage:** lokaler Produktions-Build des Repositorys (Branch `work/final-archive-prep`, Pull Request #299, Arbeitsstand vom 16. Dezember 2026) mit dem vollständigen Datenexport. Zum Vergleich wurde die veröffentlichte Website am selben Tag mit denselben Werkzeugen geprüft.
- **Werkzeuge:** axe-core 4.14.1 mit den Regeln für WCAG 2.0, 2.1 und 2.2 (Stufen A und AA), Chrome 156.0.8078.4 über Playwright 1.64.1, Generator Jekyll 4.4.1.
- **Geprüfte Seiten:** `/`, `/browse.html`, `/timeline.html`, `/eras.html`, `/table.html`, `/search/`, `/data.html`, `/literature.html`, `/about.html` und diese Seite. Dazu Objektseiten mit Bild (`/items/abb10039.html`), Bildserie (`/items/ds-kirche-18.html`), PDF (`/items/abb11135.html`), CSV (`/items/abb77089.html`, `/items/abb11589.html`), GeoJSON-Karte (`/items/abb10603.html`) und ohne Bild (`/items/abb11366.html`).
- **Geprüfte Zustände:** Inhaltshinweis beim ersten Besuch, geöffnetes Navigationsmenü, Umschalter der Ansichten, Objektdialoge mit Bild, PDF, CSV-Tabelle und Karte, Kopierschaltflächen und die Vollbildansicht von Bildern.
- **Breiten:** 1280 px und 320 CSS-Pixel. Einzelne Seiten zusätzlich mit 640 px, das entspricht einer Vergrösserung auf 200 %.
- **Manuelle Prüfungen (per Skript):** Bedienung per Tastatur mit sichtbarem Fokus, Fokus beim Öffnen und Schliessen von Dialogen, Sprunglink, Landmarks, Überschriftenstruktur, Reflow ohne horizontales Scrollen und Namen von Bedienelementen.
- **Nicht geprüft:** Screenreader (zum Beispiel VoiceOver oder NVDA), Bedienung per Touch, andere Browser als Chrome, die Barrierefreiheit der PDF-Dateien sowie Angebote von DaSCH und anderen Drittanbietern.

Ergebnis: axe-core meldet auf allen geprüften Seiten und in allen Zuständen keine Verstösse, ausser in der Vollbildansicht von Bildern (siehe unten). Vor der Prüfung wurden folgende Mängel behoben: der Zustand der Ansichtsumschalter (`aria-current` statt `aria-pressed`), abweichende sichtbare und zugängliche Namen, Fokusrückgabe in Dialogen, Rückmeldung der Kopierschaltflächen, zu kleine Kopierschaltflächen, Fokus nach dem Inhaltshinweis, Kennzeichnung der aktuellen Seite in der Hauptnavigation, einheitliche Bezeichnung der Sammlung, deutsche Beschriftung der Sortierschaltflächen in Tabellen, unsichtbare doppelte Sortierschaltflächen und Scrollen der CSV-Tabellen per Tastatur.

Automatische Werkzeuge finden nur einen Teil der Probleme. Diese Prüfung ist kein Nachweis der Konformität.

## Nicht barrierefreie Funktionen

### Bekannte Barrieren und Alternativen

- **Vollbildansicht von Bildern (Spotlight, Drittanbieter).** Barriere: Das Bild in der Vollbildansicht hat keinen Alternativtext (axe-core: `image-alt`). Die Schaltflächen für Zoom, Download und Blättern sind nicht fokussierbar und haben keinen Namen. Die Tab-Taste verlässt die Ansicht. Auswirkung: Mit Tastatur oder Screenreader sind Zoom und Blättern in der Vollbildansicht nicht nutzbar. Alternative: Die Eingabetaste öffnet die Ansicht. Die Esc-Taste schliesst die Ansicht und den Objektdialog. Der Fokus kehrt dann zur Schaltfläche des Objekts zurück. Bild, Alternativtext, Metadaten und der Download der Originaldatei stehen im Objektdialog bereit.
- **Bildbeschreibungen.** Barriere: Für die meisten Bilder liegt in den Metadaten kein eigener Alternativtext vor. Die Plattform verwendet ersatzweise die Beschreibung oder den Titel des Objekts. Auswirkung: Die Beschreibung kann vom Bildinhalt abweichen oder lang sein. Alternative: Titel, Beschreibung und weitere Metadaten stehen auf jeder Objektseite als Text.
- **Objekte ohne frei nutzbares Bild.** Barriere: Diese Objekte zeigen ein Platzhalterbild. Auswirkung: Der Platzhalter ersetzt keine Bildbeschreibung. Alternative: Die Metadaten bleiben als Text zugänglich.
- **Karten bei GeoJSON-Dateien (Leaflet, Drittanbieter).** Barriere: Die Karte und ihre Schaltflächen sind per Tastatur erreichbar, aber teilweise englisch beschriftet («Zoom in», «Layers»). Die Inhalte der Karte sind nur visuell erfassbar. Auswirkung: Ohne Sicht sind die Geodaten in der Karte nicht nutzbar. Alternative: Die GeoJSON-Datei steht im Objektdialog zum Download bereit. Die Beschreibung des Objekts erklärt den Inhalt der Karte.
- **Tabellen (DataTables, Drittanbieter).** Barriere: Die Tabellenansicht und die CSV-Tabellen in Objektdialogen sind nicht vollständig barrierefrei. Die CSV-Tabellen haben keine eigene Beschriftung. Screenreader lesen die Spaltenüberschriften von scrollenden CSV-Tabellen möglicherweise unvollständig vor. Mit Screenreadern wurden die Tabellen nicht geprüft. Auswirkung: Die Bedienung per Screenreader kann umständlich sein. Alternative: Die CSV-Datei steht im Objektdialog zum Download bereit. Alle Metadaten stehen auf der Seite [«Daten»](/data.html) als CSV- und JSON-Export bereit.

### Einschränkungen externer Dienste und Komponenten Dritter

- **Originaldateien von DaSCH.** Die Forschungsdatenplattform liest ihre Daten seit Dezember 2026 aus der Plattform DaSCH. Bilder, PDF-Dateien, CSV-Dateien und GeoJSON-Dateien lädt Ihr Browser direkt von DaSCH. PDF-Dateien sind nicht zwingend barrierefrei aufbereitet. Für die Angebote von DaSCH gilt diese Erklärung nicht. Alternative: Die Metadaten stehen auf jeder Objektseite als Text und auf der Seite «Daten» als Export.
- **IIIF-Manifeste.** Ein IIIF-Manifest ist eine maschinenlesbare Datei. Wie barrierefrei ein IIIF-Viewer ist, in dem Sie ein Manifest öffnen, bestimmt der jeweilige Viewer. Alternative: Bilder und Metadaten stehen auf der Objektseite bereit.
- **Kartenkacheln.** Die Kartenkacheln stammen von Esri und swisstopo. Ihre Darstellung bestimmen diese Anbieter.
- **Komponenten von Drittanbietern.** Spotlight, Leaflet und DataTables werden nach Projektende nicht mehr angepasst. Ihre Einschränkungen bleiben bestehen.

## Erstellung der Erklärung zur Barrierefreiheit

Die Erklärung wurde am 5. März 2024 auf Grundlage der Barrierefreiheitserklärungen der [Stiftung «Zugang für Alle»](https://access-for-all.ch/barrierefreiheitserklaerung/) und der [ETH Zürich](https://ethz.ch/de/footer/barrierefreiheitserkl%C3%A4rung.html) verfasst und am 16. Dezember 2026 aktualisiert.

## Feedback und Kontaktinformationen

Für Feedback und Mängel in Bezug auf die Anforderungen an die Barrierefreiheit können Sie sich per E-Mail an uns wenden: [info@stadtgeschichtebasel.ch](mailto:info@stadtgeschichtebasel.ch). Die Adresse bleibt voraussichtlich bis Ende 2031 erreichbar. Eine Antwort oder eine Behebung von Mängeln nach Projektende ist nicht zugesichert.
