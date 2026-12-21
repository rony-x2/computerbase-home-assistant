# ComputerBase für Home Assistant

<img src="custom_components/computerbase/brand/icon.png" alt="" width="96" align="right">

News, Tests, Berichte und Downloads von [ComputerBase](https://www.computerbase.de) in Home Assistant: als gemeinsame Liste im Dashboard mit Art, Uhrzeit, Schlagzeile und kurzem Anrisstext, Feeds zum Ein- und Ausblenden und einem Regler für die Anzahl – und mit Ereignissen für Automationen, sobald ein neuer Beitrag erscheint.

Projektseite mit Vorführung und Beispielen: [poc.deutschkaemer.info/computerbase-home-assistant](https://poc.deutschkaemer.info/computerbase-home-assistant/)

*English version below.*

> **Inoffizielles Community-Projekt.** Diese Integration stammt nicht von ComputerBase und wird von ComputerBase nicht unterstützt. Fragen, Fehler und Wünsche bitte als [Issue](https://github.com/rony-x2/computerbase-home-assistant/issues) hier, nicht an ComputerBase. Das Favicon von ComputerBase dient mit freundlicher Genehmigung der ComputerBase GmbH als Symbol der Integration.

> **Ab Version 1.0.0 eine eigene Integration** statt eines YAML-Pakets mit feedparser: Einrichtung über die Oberfläche, installierbar über den Marketplace. Wer das Paket bisher nutzt, findet unten den [Umstieg](#umstieg-vom-yaml-paket).

## Was die Integration macht

- **29 Feeds zur Wahl:** News (alle Meldungen, dazu neue Tests und Berichte), Tests & Berichte, Downloads (neue Programmversionen) und 26 Themen von Apps bis Wirtschaft. Gewählt wird bei der Einrichtung, ändern lässt sich die Auswahl über „Konfigurieren“.
- **Je Feed ein Gerät** mit drei Entitäten:

  | Entität | Inhalt |
  |---|---|
  | `sensor.computerbase_news` bzw. `sensor.computerbase_<feed>` | Zahl der Beiträge; die Beiträge im Attribut `entries` mit `title`, `link`, `summary`, `published` – wie beim früheren feedparser-Sensor – sowie `art`, `kategorie`, `autor` und `bild` |
  | `sensor.computerbase_<feed>_neuester_beitrag` | Titel des neuesten Beitrags mit Bild, dazu Link, Zeit, Art und Zusammenfassung |
  | `event.computerbase_<feed>_neuer_beitrag` | löst je neuem Beitrag aus, Art `news`, `test`, `bericht` oder `download` |

- **Regler `number.computerbase_count`** (1–40) für die Zahl der Beiträge in der Karte; er ersetzt `input_number.computerbase_count` und behält seinen Wert über Neustarts.
- **Ereignis `computerbase_neuer_beitrag`** auf dem Bus, einmal je neuem Beitrag, auch wenn er in mehreren gewählten Feeds zugleich erscheint (etwa in den News und im Themen-Feed).
- **Dashboard-Karte** `custom:computerbase-card`, wird mit der Integration geladen: eine gemeinsame, nach Zeit sortierte Liste mehrerer Feeds, Feeds direkt in der Karte ein- und ausblenden (ersetzt die beiden `input_boolean` des Pakets), auf Wunsch mit Vorschaubildern oder als Reiter.
- **Zwei Automations-Vorlagen** (Benachrichtigung, eigene Aktionen), werden bei der Einrichtung unter `blueprints/automation/computerbase/` abgelegt.

Abgerufen werden die öffentlichen Feeds alle 10 Minuten (einstellbar ab 5). Beim ersten Abruf eines Feeds wird nichts gemeldet, nur gemerkt; nach einem Neustart zählen nur Beiträge der letzten Stunde als neu. Die Art eines Beitrags leitet die Integration aus Adresse und Titel ab: `/news/` ist News, `/downloads/` ein Download, Beiträge unter `/artikel/` sind Tests, wenn Titel oder Adresse das sagen, sonst Berichte.

## Installation

**Über den Marketplace:** Einstellungen → Marketplace → ⋮ → Benutzerdefinierte Repositories → `https://github.com/rony-x2/computerbase-home-assistant`, Typ „Integration“. Danach „ComputerBase“ installieren und Home Assistant neu starten.

**Im Terminal:**

```bash
cd /config && mkdir -p custom_components && \
  curl -fsSL https://github.com/rony-x2/computerbase-home-assistant/archive/refs/heads/main.tar.gz | \
  tar xz --strip-components=2 -C custom_components computerbase-home-assistant-main/custom_components/computerbase && \
  ha core restart
```

Dann Einstellungen → Geräte & Dienste → Integration hinzufügen → „ComputerBase“.

## Umstieg vom YAML-Paket

1. Die beiden feedparser-Einträge für ComputerBase (Einstellungen → Geräte & Dienste → feedparser) und `packages/computerbase.yaml` entfernen, dann Home Assistant neu starten. Erst dann sind `sensor.computerbase_news` und `sensor.computerbase_artikel` frei.
2. Die Integration wie oben installieren und einrichten; News und Tests & Berichte sind voreingestellt. Beide Sensoren sind wieder da, mit denselben Schlüsseln im Attribut `entries`.
3. Die alte Karte durch die neue ersetzen (siehe unten). Die Schalter `input_boolean.computerbase_show_news` und `input_boolean.computerbase_show_artikel` entfallen, die Karte blendet Arten und Feeds selbst ein und aus. Aus `input_number.computerbase_count` wird `number.computerbase_count`.
4. Die Template-Sensoren `sensor.neueste_computerbase_news` und `sensor.neuester_computerbase_bericht` heißen jetzt `sensor.computerbase_news_neuester_beitrag` und `sensor.computerbase_artikel_neuester_beitrag`; für Automationen sind die Event-Entitäten und das Ereignis `computerbase_neuer_beitrag` der bessere Auslöser.

## Dashboard-Karte

Im Dashboard „Karte hinzufügen“ → „ComputerBase“; alles lässt sich im Editor einstellen. In YAML:

```yaml
type: custom:computerbase-card
entities:
  - sensor.computerbase_news
  - sensor.computerbase_artikel
zusammen: true                      # eine gemeinsame Liste, sonst Reiter
schalter: art                       # Schalter nach Art (News, Tests, Berichte, Downloads) oder: feed
regler: true                        # Regler für die Anzahl in der Karte
anzahl_entitaet: number.computerbase_count
teaser: true                        # Anrisstext
art: true                           # News, Test, Bericht, Download vor dem Titel
bilder: false                       # Vorschaubilder
```

Die Schalter blenden Arten ein und aus, unabhängig vom Feed: ComputerBase führt neue Tests auch im News-Feed, unter „News“ stehen deshalb nur Meldungen. Mit `schalter: feed` schalten sie stattdessen ganze Feeds. Die Auswahl merkt sich der Browser je Karte.

## Automationen

Unter Einstellungen → Automationen → Blueprints liegen nach der Einrichtung **„ComputerBase: Neuer Beitrag – Benachrichtigung“** (Mitteilung an die Companion-App, auf Wunsch mit Bild) und **„ComputerBase: Neuer Beitrag – Aktionen“**. Beide filtern nach Feeds, Art (News, Tests, Berichte, Downloads) und Stichwörtern.

Daten des Ereignisses `computerbase_neuer_beitrag`: `titel`, `link`, `zusammenfassung`, `veroeffentlicht` (ISO-Zeit), `art`, `kategorie`, `autor`, `bild`, `feed`, `feed_name`, `feeds` (Feeds, in denen der Beitrag jetzt neu ist) und `frueher` (Feeds, in denen er schon gemeldet war).

## Anwendungsbeispiele

Ein paar Ideen zum Kopieren; Namen wie `notify.mobile_app_dein_handy` durch die eigenen ersetzen. Schreibweise `triggers:`/`actions:` ab Home Assistant 2024.10.

### Neuer Test aufs Handy

Jeder neue Test als Mitteilung mit Vorschaubild; ein Tipp öffnet ihn auf computerbase.de.

```yaml
alias: ComputerBase – neuer Test aufs Handy
triggers:
  - trigger: state
    entity_id: event.computerbase_artikel_neuer_beitrag
    not_from: [unavailable, unknown]
conditions:
  - "{{ trigger.to_state.attributes.event_type == 'test' }}"
actions:
  - action: notify.mobile_app_dein_handy
    data:
      title: "{{ trigger.to_state.attributes.titel }}"
      message: "{{ trigger.to_state.attributes.zusammenfassung | truncate(200) }}"
      data:
        image: "{{ trigger.to_state.attributes.bild }}"
        clickAction: "{{ trigger.to_state.attributes.link }}"
        url: "{{ trigger.to_state.attributes.link }}"
```

### Nur Beiträge zu einem Stichwort

Über das Ereignis auf dem Bus, über alle eingerichteten Feeds; mehrere Stichwörter mit | trennen.

```yaml
alias: ComputerBase – Beiträge zu einem Stichwort
triggers:
  - trigger: event
    event_type: computerbase_neuer_beitrag
conditions:
  - "{{ not trigger.event.data.frueher }}"
  - "{{ trigger.event.data.titel is search('linux|raspberry', ignorecase=true) }}"
actions:
  - action: notify.mobile_app_dein_handy
    data:
      title: "{{ trigger.event.data.titel }}"
      message: "{{ trigger.event.data.kategorie }}"
      data:
        url: "{{ trigger.event.data.link }}"
```

### Update eines Programms

Der Downloads-Feed meldet neue Versionen; hier nur, wenn ein bestimmtes Programm dabei ist.

```yaml
alias: ComputerBase – neue Version eines Programms
triggers:
  - trigger: state
    entity_id: event.computerbase_downloads_neuer_beitrag
    not_from: [unavailable, unknown]
conditions:
  - "{{ trigger.to_state.attributes.titel is search('^(VLC|Firefox|7-Zip) ', ignorecase=true) }}"
actions:
  - action: persistent_notification.create
    data:
      title: "Neue Version: {{ trigger.to_state.attributes.titel }}"
      message: "[Zum Download]({{ trigger.to_state.attributes.link }})"
```

### Fragen per Sprachassistent

„Was gibt es Neues bei ComputerBase?“ – Assist antwortet mit den drei neuesten Schlagzeilen.

```yaml
alias: ComputerBase – Sprachassistent
triggers:
  - trigger: conversation
    command:
      - "Was gibt es Neues bei ComputerBase"
      - "Was schreibt ComputerBase"
actions:
  - set_conversation_response: >
      {% for e in (state_attr('sensor.computerbase_news', 'entries') or [])[:3] %}
      {{ e.title }}.
      {% endfor %}
```

## Feeds

| Feed | Kennung | Adresse |
|---|---|---|
| News | `news` | `https://www.computerbase.de/rss/news.xml` |
| Tests & Berichte | `artikel` | `https://www.computerbase.de/rss/artikel.xml` |
| Downloads | `downloads` | `https://www.computerbase.de/rss/downloads.xml` |

Dazu 26 Themen-Feeds unter `https://www.computerbase.de/news/<kennung>/index.atom`: Apps (`apps`), Arbeitsspeicher (`arbeitsspeicher`), Audio/Video/Foto (`audio-video-foto`), Betriebssysteme (`betriebssysteme`), Gaming (`gaming`), Gehäuse (`gehaeuse`), Grafikkarten (`grafikkarten`), In eigener Sache (`in-eigener-sache`), Internet (`internet`), Kühlung (`kuehlung`), Mainboards (`mainboards`), Mäuse (`maeuse`), Mobilität (`mobilitaet`), Monitore (`monitore`), Netzpolitik (`netzpolitik`), Netzteile (`netzteile`), Notebooks (`notebooks`), PC-Systeme (`pc-systeme`), Prozessoren (`prozessoren`), Smart Home (`smart-home`), Smartphones (`smartphones`), Storage (`storage`), Tablets (`tablets`), Tastaturen (`tastaturen`), Wearables (`wearables`), Wirtschaft (`wirtschaft`). Die Entitäts-IDs folgen der Kennung, Bindestriche werden zu Unterstrichen, also `sensor.computerbase_smart_home`.

## Hinweise

- Die Beiträge und alle Rechte daran liegen bei der ComputerBase GmbH; es gelten deren Bedingungen für die öffentlichen Feeds. Die Integration zeigt Titel, Anrisstext und auf Wunsch das Vorschaubild und verlinkt auf den Beitrag.
- Inoffizielles Community-Projekt, nicht von ComputerBase und ohne Unterstützung durch ComputerBase.
- Symbol: das Favicon von ComputerBase, Eigentum der ComputerBase GmbH. ComputerBase hat die Verwendung für diese Integration erlaubt; die Erlaubnis gilt nur hierfür und kann widerrufen werden. Für Forks und andere Projekte gilt sie nicht.
- Fehler und Wünsche bitte als [Issue](https://github.com/rony-x2/computerbase-home-assistant/issues).

---

## English

Brings news, tests, reports and downloads from [ComputerBase](https://www.computerbase.de) (German tech magazine) into Home Assistant.

- **29 feeds** (news, tests & reports, downloads and 26 topics), selectable during setup and via “Configure”.
- **One device per feed:** a sensor with the number of posts and all posts in the `entries` attribute (same keys as the former feedparser sensor plus type, topic, author and image; news and tests & reports keep `sensor.computerbase_news` and `sensor.computerbase_artikel`), a *latest post* sensor and a *new post* event entity with the types `news`, `test`, `bericht` (report) and `download`.
- **Slider `number.computerbase_count`** for the number of posts shown in the card (replaces `input_number.computerbase_count`).
- **Bus event `computerbase_neuer_beitrag`**, fired once per new post, even if it appears in several selected feeds.
- **Dashboard card** `custom:computerbase-card`, loaded automatically: one merged list of several feeds with toggles by type (news, tests, reports, downloads) or by feed (replaces the two `input_boolean` helpers), optional thumbnails, or tabs.
- **Two blueprints** (notification, generic actions).

Version 1.0.0 replaces the former YAML package with feedparser. To migrate, remove the two feedparser entries and `packages/computerbase.yaml`, restart, then install the integration through the Marketplace as a custom repository (`https://github.com/rony-x2/computerbase-home-assistant`, type “Integration”) or copy `custom_components/computerbase` to `/config/custom_components/`. Content and all rights belong to ComputerBase GmbH. **Unofficial community project**, not made or supported by ComputerBase; please report issues here, not to ComputerBase. The ComputerBase favicon is used as the integration icon with kind permission of ComputerBase GmbH; the permission covers this integration only and may be revoked.

## Lizenz

MIT, siehe [LICENSE](LICENSE). © 2026 Dennis Deutschkämer
