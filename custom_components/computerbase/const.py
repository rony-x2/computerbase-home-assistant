"""Konstanten der Integration ComputerBase."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "computerbase"
NAME: Final = "ComputerBase"
BASIS_URL: Final = "https://www.computerbase.de"

CONF_FEEDS: Final = "feeds"
CONF_INTERVALL: Final = "intervall"

STANDARD_FEEDS: Final = ["news", "artikel"]  # wie im früheren YAML-Paket
STANDARD_INTERVALL: Final = 10  # Minuten
MIN_INTERVALL: Final = 5
MAX_INTERVALL: Final = 240
MAX_EINTRAEGE: Final = 100

# Regler für die Zahl der Beiträge in der Karte (ersetzt input_number.computerbase_count)
ANZAHL_MIN: Final = 1
ANZAHL_MAX: Final = 40
ANZAHL_STANDARD: Final = 10

EREIGNIS: Final = "computerbase_neuer_beitrag"
TYP_NEWS: Final = "news"
TYP_TEST: Final = "test"
TYP_BERICHT: Final = "bericht"
TYP_DOWNLOAD: Final = "download"
EREIGNISTYPEN: Final = [TYP_NEWS, TYP_TEST, TYP_BERICHT, TYP_DOWNLOAD]

GEMERKT_MAX: Final = 400
KARTE_URL: Final = "/computerbase_static/computerbase-card.js"

# Allgemeine Feeds und Themen-Feeds: Kennung -> (Anzeigename, Pfad).
# News und Artikel behalten die Entitäts-IDs des YAML-Pakets (sensor.computerbase_news, sensor.computerbase_artikel).
ALLGEMEIN: Final[dict[str, tuple[str, str]]] = {
    "news": ("News", "/rss/news.xml"),
    "artikel": ("Tests & Berichte", "/rss/artikel.xml"),
    "downloads": ("Downloads", "/rss/downloads.xml"),
}
THEMEN: Final[dict[str, str]] = {
    "apps": "Apps",
    "arbeitsspeicher": "Arbeitsspeicher",
    "audio-video-foto": "Audio/Video/Foto",
    "betriebssysteme": "Betriebssysteme",
    "gaming": "Gaming",
    "gehaeuse": "Gehäuse",
    "grafikkarten": "Grafikkarten",
    "in-eigener-sache": "In eigener Sache",
    "internet": "Internet",
    "kuehlung": "Kühlung",
    "mainboards": "Mainboards",
    "maeuse": "Mäuse",
    "mobilitaet": "Mobilität",
    "monitore": "Monitore",
    "netzpolitik": "Netzpolitik",
    "netzteile": "Netzteile",
    "notebooks": "Notebooks",
    "pc-systeme": "PC-Systeme",
    "prozessoren": "Prozessoren",
    "smart-home": "Smart Home",
    "smartphones": "Smartphones",
    "storage": "Storage",
    "tablets": "Tablets",
    "tastaturen": "Tastaturen",
    "wearables": "Wearables",
    "wirtschaft": "Wirtschaft",
}
FEEDS: Final[dict[str, tuple[str, str]]] = {
    **ALLGEMEIN,
    **{slug: (name, f"/news/{slug}/index.atom") for slug, name in THEMEN.items()},
}


def objekt_id(feed: str) -> str:
    """Grundlage der Entitäts-IDs: „computerbase_<feed>“, Bindestriche als Unterstriche."""
    return f"{DOMAIN}_{feed.replace('-', '_')}"


def feed_url(feed: str) -> str:
    return BASIS_URL + FEEDS[feed][1]
