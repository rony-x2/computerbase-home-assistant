"""Inhalte für die Projektseite: Anwendungsbeispiele und Feeds (Vorführung: vorfuehrung.json)."""

# (Ikone, Titel, Beschreibung, YAML)
BEISPIELE = [
    (
        "glocke",
        "Neuer Test aufs Handy",
        "Jeder neue Test als Mitteilung mit Vorschaubild; ein Tipp öffnet ihn auf computerbase.de.",
        """alias: ComputerBase – neuer Test aufs Handy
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
        url: "{{ trigger.to_state.attributes.link }}\"""",
    ),
    (
        "lupe",
        "Nur Beiträge zu einem Stichwort",
        "Über das Ereignis auf dem Bus, über alle eingerichteten Feeds; mehrere Stichwörter mit | trennen.",
        """alias: ComputerBase – Beiträge zu einem Stichwort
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
        url: "{{ trigger.event.data.link }}\"""",
    ),
    (
        "paket",
        "Update eines Programms",
        "Der Downloads-Feed meldet neue Versionen; hier nur, wenn ein bestimmtes Programm dabei ist.",
        """alias: ComputerBase – neue Version eines Programms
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
      message: "[Zum Download]({{ trigger.to_state.attributes.link }})\"""",
    ),
    (
        "mikrofon",
        "Fragen per Sprachassistent",
        "„Was gibt es Neues bei ComputerBase?“ – Assist antwortet mit den drei neuesten Schlagzeilen.",
        """alias: ComputerBase – Sprachassistent
triggers:
  - trigger: conversation
    command:
      - "Was gibt es Neues bei ComputerBase"
      - "Was schreibt ComputerBase"
actions:
  - set_conversation_response: >
      {% for e in (state_attr('sensor.computerbase_news', 'entries') or [])[:3] %}
      {{ e.title }}.
      {% endfor %}""",
    ),
]

# Feeds zur Wahl bei der Einrichtung (geprüft im Dezember 2026): (Anzeigename, Pfad auf computerbase.de)
FEEDS = [
    ("News (Standard)", "/rss/news.xml"),
    ("Tests & Berichte (Standard)", "/rss/artikel.xml"),
    ("Downloads", "/rss/downloads.xml"),
    ("26 Themen, etwa Grafikkarten", "/news/grafikkarten/index.atom"),
    ("… Smart Home", "/news/smart-home/index.atom"),
    ("… Netzpolitik", "/news/netzpolitik/index.atom"),
]
