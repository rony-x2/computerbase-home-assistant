#!/usr/bin/env python3
"""
vorfuehrung_holen.py – holt die aktuellen Beiträge aus den Feeds „News“, „Tests & Berichte“ und „Downloads“
und schreibt je Art bis zu zehn davon nach seite/vorfuehrung.json (für die Vorführung auf der Projektseite).

  python3 werkzeuge/vorfuehrung_holen.py              direkt von computerbase.de
  python3 werkzeuge/vorfuehrung_holen.py news.xml artikel.xml downloads.xml   aus Dateien
"""

from datetime import datetime
import importlib
import json
from pathlib import Path
import sys
import types
import urllib.request
from zoneinfo import ZoneInfo

WURZEL = Path(__file__).resolve().parent.parent
# feed.py und const.py ohne Home Assistant laden (das Paket-__init__ bleibt außen vor)
_paket = types.ModuleType("cb")
_paket.__path__ = [str(WURZEL / "custom_components" / "computerbase")]
sys.modules["cb"] = _paket
feed = importlib.import_module("cb.feed")

QUELLEN = {
    "news": "https://www.computerbase.de/rss/news.xml",
    "artikel": "https://www.computerbase.de/rss/artikel.xml",
    "downloads": "https://www.computerbase.de/rss/downloads.xml",
}
ANZAHL, TEXT = 10, 170


def lade(name: str, datei: str | None) -> bytes:
    if datei:
        return Path(datei).read_bytes()
    kopf = {"User-Agent": "computerbase-home-assistant (Projektseite)"}
    anfrage = urllib.request.Request(QUELLEN[name], headers=kopf)
    with urllib.request.urlopen(anfrage, timeout=20) as antwort:
        return antwort.read()


def main() -> None:
    dateien = [*sys.argv[1:4], None, None, None][:3]
    daten = {"abgerufen": datetime.now(ZoneInfo("Europe/Berlin")).isoformat(timespec="minutes")}
    for (name, _), datei in zip(QUELLEN.items(), dateien, strict=True):
        # je Art bis zu ANZAHL Beiträge, damit jeder Schalter der Karte den Regler bis 10 füllen kann
        zaehler: dict[str, int] = {}
        beitraege = []
        for b in feed.lies_feed(lade(name, datei)):
            if zaehler.get(b.art, 0) < ANZAHL:
                zaehler[b.art] = zaehler.get(b.art, 0) + 1
                beitraege.append(b)
        daten[name] = [
            {
                "titel": b.titel,
                "link": b.link,
                "text": feed.klartext(b.zusammenfassung, TEXT),
                "art": b.art,
                "zeit": b.veroeffentlicht.isoformat() if b.veroeffentlicht else None,
            }
            for b in beitraege
        ]
    ziel = WURZEL / "seite" / "vorfuehrung.json"
    ziel.write_text(json.dumps(daten, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print({k: len(v) for k, v in daten.items() if k != "abgerufen"}, "→", ziel)


if __name__ == "__main__":
    main()
