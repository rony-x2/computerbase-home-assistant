"""Feeds von ComputerBase lesen (ohne Home-Assistant-Abhängigkeiten, damit leicht testbar).

ComputerBase liefert Atom-Feeds; RSS 2.0 wird zur Sicherheit ebenfalls verstanden.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import format_datetime, parsedate_to_datetime
import html
import re
from xml.etree import ElementTree as ET

from .const import TYP_BERICHT, TYP_DOWNLOAD, TYP_NEWS, TYP_TEST

ATOM = "{http://www.w3.org/2005/Atom}"
TEASER_LAENGE = 300
_TAG = re.compile(r"<[^>]+>")
_LEER = re.compile(r"\s+")
_BILD = re.compile(r"""<img[^>]+src=["']([^"']+)["']""", re.IGNORECASE)
_TEST = re.compile(r"\b(im (Vergleichs)?test|Test:|Benchmark-Test)\b", re.IGNORECASE)


class FeedFehler(Exception):
    """Der Feed ließ sich nicht lesen."""


@dataclass(frozen=True, slots=True)
class Beitrag:
    """Ein Eintrag aus einem Feed."""

    guid: str
    titel: str
    link: str
    zusammenfassung: str
    veroeffentlicht: datetime | None
    bild: str | None
    autor: str | None
    kategorie: str | None

    @property
    def art(self) -> str:
        """news, test, bericht oder download – aus der Adresse und dem Titel abgeleitet."""
        pfad = self.link.removeprefix("https://www.computerbase.de/").split("/", 1)[0]
        if pfad == "downloads":
            return TYP_DOWNLOAD
        if pfad == "artikel":
            return TYP_TEST if _TEST.search(self.titel) or "-test" in self.link else TYP_BERICHT
        return TYP_NEWS

    def als_eintrag(self) -> dict:
        """Form des Attributs ``entries`` – dieselben Schlüssel wie beim früheren feedparser-Sensor, dazu mehr."""
        return {
            "title": self.titel,
            "link": self.link,
            "summary": self.zusammenfassung,
            "published": format_datetime(self.veroeffentlicht) if self.veroeffentlicht else "",
            "art": self.art,
            "kategorie": self.kategorie,
            "autor": self.autor,
            "bild": self.bild,
        }

    def als_ereignis(self) -> dict:
        """Daten für Ereignisse (Zeit als ISO-Text)."""
        return {
            "titel": self.titel,
            "link": self.link,
            "zusammenfassung": self.zusammenfassung,
            "veroeffentlicht": self.veroeffentlicht.isoformat() if self.veroeffentlicht else None,
            "art": self.art,
            "kategorie": self.kategorie,
            "autor": self.autor,
            "bild": self.bild,
        }


def klartext(roh: str, laenge: int = TEASER_LAENGE) -> str:
    """HTML der Zusammenfassung in Klartext wandeln, bei Bedarf an einer Wortgrenze gekürzt."""
    text = _LEER.sub(" ", html.unescape(_TAG.sub(" ", roh))).strip()
    if len(text) <= laenge:
        return text
    return text[: laenge + 1].rsplit(" ", 1)[0].rstrip(" ,;:.–-") + " …"


def _bild(roh: str) -> str | None:
    treffer = _BILD.search(roh)
    if not treffer:
        return None
    url = html.unescape(treffer.group(1))
    return url if url.startswith("https://") else None


def _iso(roh: str) -> datetime | None:
    if not roh:
        return None
    try:
        zeit = datetime.fromisoformat(roh.strip())
    except ValueError:
        return None
    return zeit if zeit.tzinfo else zeit.replace(tzinfo=UTC)


def _rfc822(roh: str) -> datetime | None:
    if not roh:
        return None
    try:
        zeit = parsedate_to_datetime(roh)
    except (TypeError, ValueError):
        return None
    return zeit if zeit.tzinfo else zeit.replace(tzinfo=UTC)


def _text(element: ET.Element, name: str) -> str:
    return (element.findtext(name) or "").strip()


def _atom(wurzel: ET.Element) -> list[Beitrag]:
    beitraege = []
    for eintrag in wurzel.findall(f"{ATOM}entry"):
        link = ""
        for verweis in eintrag.findall(f"{ATOM}link"):
            if verweis.get("rel", "alternate") == "alternate" and verweis.get("href"):
                link = verweis.get("href", "").strip()
                break
        roh = eintrag.findtext(f"{ATOM}summary") or eintrag.findtext(f"{ATOM}content") or ""
        kategorie = eintrag.find(f"{ATOM}category")
        beitraege.append(
            Beitrag(
                guid=_text(eintrag, f"{ATOM}id") or link,
                titel=_LEER.sub(" ", html.unescape(_text(eintrag, f"{ATOM}title"))),
                link=link,
                zusammenfassung=klartext(roh),
                veroeffentlicht=_iso(_text(eintrag, f"{ATOM}published") or _text(eintrag, f"{ATOM}updated")),
                bild=_bild(roh),
                autor=(eintrag.findtext(f"{ATOM}author/{ATOM}name") or "").strip() or None,
                kategorie=(kategorie.get("term") or None) if kategorie is not None else None,
            )
        )
    return beitraege


def _rss(kanal: ET.Element) -> list[Beitrag]:
    beitraege = []
    for eintrag in kanal.findall("item"):
        link = _text(eintrag, "link")
        roh = eintrag.findtext("description") or ""
        beitraege.append(
            Beitrag(
                guid=_text(eintrag, "guid") or link,
                titel=_LEER.sub(" ", html.unescape(_text(eintrag, "title"))),
                link=link,
                zusammenfassung=klartext(roh),
                veroeffentlicht=_rfc822(_text(eintrag, "pubDate")),
                bild=_bild(roh),
                autor=_text(eintrag, "author") or None,
                kategorie=_text(eintrag, "category") or None,
            )
        )
    return beitraege


def lies_feed(xml_text: str | bytes, hoechstens: int = 100) -> list[Beitrag]:
    """Einträge eines Atom- oder RSS-Feeds, neueste zuerst, ohne Doppelte."""
    try:
        wurzel = ET.fromstring(xml_text)
    except ET.ParseError as err:
        raise FeedFehler(f"Feed ist kein gültiges XML: {err}") from err
    if wurzel.tag == f"{ATOM}feed":
        roh = _atom(wurzel)
    elif wurzel.tag == "rss" and (kanal := wurzel.find("channel")) is not None:
        roh = _rss(kanal)
    else:
        raise FeedFehler("Feed ist weder Atom noch RSS 2.0")

    beitraege: list[Beitrag] = []
    gesehen: set[str] = set()
    for beitrag in roh:
        if not beitrag.guid or not beitrag.titel or not beitrag.link or beitrag.guid in gesehen:
            continue
        gesehen.add(beitrag.guid)
        beitraege.append(beitrag)
    alt = datetime.min.replace(tzinfo=UTC)
    beitraege.sort(key=lambda b: b.veroeffentlicht or alt, reverse=True)
    return beitraege[:hoechstens]
