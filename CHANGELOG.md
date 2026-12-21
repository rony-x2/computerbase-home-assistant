# Changelog

Alle nennenswerten Änderungen an diesem Projekt. Das Format folgt
[Keep a Changelog](https://keepachangelog.com/de/1.1.0/), die Versionen
[Semantic Versioning](https://semver.org/lang/de/).

## [1.2.0] – 2026-12-21

### Geändert
- Symbol: Die Integration zeigt jetzt das Favicon von ComputerBase, in Home Assistant (hell und dunkel) und im Kopf der Karte, dort passend zum aktiven Theme. ComputerBase hat die Verwendung für diese Integration erlaubt; die Erlaubnis ist widerruflich und gilt nicht für Forks oder andere Projekte.
- Hinweise in README, Einrichtungsdialog und Projektseite: inoffizielles Community-Projekt, nicht von ComputerBase und ohne Unterstützung durch ComputerBase; Fragen und Fehler bitte als Issue hier.

## [1.1.0] – 2026-12-14

### Hinzugefügt
- Karte: Die Schalter blenden jetzt Arten ein und aus – News, Tests, Berichte und (mit Downloads-Feed) Downloads –,
  unabhängig davon, aus welchem Feed ein Beitrag kommt. ComputerBase führt neue Tests auch im News-Feed; unter
  „News“ stehen damit nur Meldungen. Neue Option `schalter` (`art`, Standard, oder `feed` für die bisherigen
  Feed-Schalter), auch im Editor.

### Behoben
- Karte: Wer den Regler antippte, ohne den Wert zu ändern, sperrte das Neuzeichnen. Danach reagierten die
  Feed-Schalter nicht mehr und neue Beiträge erschienen erst nach dem Neuladen der Seite.

### Geändert
- Projektseite: Die Vorführung zeigt einen Abzug der aktuellen Feeds „News“, „Tests & Berichte“ und „Downloads“
  mit bis zu zehn Beiträgen je Art statt ausgedachter Beispiele; neu holen mit `werkzeuge/vorfuehrung_holen.py`.
- Beschreibung der Feeds richtiggestellt: Der News-Feed enthält alle Meldungen und zusätzlich neue Tests und
  Berichte (bisher hieß es „mit Notizen und Kommentaren“).

## [1.0.0] – 2026-12-14

Aus dem YAML-Paket wird eine eigene Integration, installierbar über den Marketplace.

### Geändert
- **Das YAML-Paket entfällt.** feedparser-Sensoren, `packages/computerbase.yaml` und die Markdown-Karte sind
  ersetzt durch `custom_components/computerbase`.
- `input_number.computerbase_count` heißt jetzt `number.computerbase_count` und gehört zur Integration.
- Die Schalter `input_boolean.computerbase_show_news` und `input_boolean.computerbase_show_artikel` entfallen;
  die Karte blendet Feeds selbst ein und aus.
- Die Template-Sensoren für den neuesten Beitrag heißen jetzt `sensor.computerbase_news_neuester_beitrag` und
  `sensor.computerbase_artikel_neuester_beitrag`.

### Hinzugefügt
- Einrichtung über die Oberfläche mit 29 Feeds: News, Tests & Berichte, Downloads und 26 Themen.
  `sensor.computerbase_news` und `sensor.computerbase_artikel` behalten ID und Attribut `entries` mit denselben
  Schlüsseln, dazu Art, Thema, Autor und Bild.
- Je Feed ein Sensor „Neuester Beitrag“ und eine Event-Entität „Neuer Beitrag“ mit den Arten news, test,
  bericht und download; Ereignis `computerbase_neuer_beitrag` auf dem Bus, einmal je Beitrag.
- Dashboard-Karte `custom:computerbase-card`: gemeinsame Liste mehrerer Feeds mit Schaltern zum Ein- und
  Ausblenden, Regler, Art vor dem Titel, Vorschaubilder auf Wunsch, Reiter als Alternative, Editor.
- Automations-Vorlagen für Benachrichtigung (mit Bild) und eigene Aktionen.
- Tests, Prüfung mit hassfest und HACS-Action, `hacs.json`, Markenbilder, Projektseite.

[1.2.0]: https://github.com/rony-x2/computerbase-home-assistant/releases/tag/1.2.0
[1.1.0]: https://github.com/rony-x2/computerbase-home-assistant/releases/tag/1.1.0
[1.0.0]: https://github.com/rony-x2/computerbase-home-assistant/releases/tag/1.0.0
