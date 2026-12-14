"""Lesen der Feeds."""

from datetime import datetime, timedelta, timezone

import pytest

from custom_components.computerbase.feed import FeedFehler, klartext, lies_feed

from .conftest import fixture


def test_lies_atom() -> None:
    beitraege = lies_feed(fixture("news.xml"))
    assert [b.titel for b in beitraege] == ["Erste Test-News zu Grafikkarten", "Zweite Test-News"]
    erster = beitraege[0]
    assert erster.zusammenfassung == "Ein kurzer Anriss & mehr."
    assert erster.veroeffentlicht == datetime(2026, 12, 14, 7, 30, tzinfo=timezone(timedelta(hours=1)))
    assert erster.bild == "https://pics.computerbase.de/1/2/3/1001/bild.jpg"
    assert beitraege[1].bild is None
    assert erster.art == "news"
    # dieselben Schlüssel wie beim früheren feedparser-Sensor, dazu Art, Thema, Autor und Bild
    assert erster.als_eintrag() == {
        "title": "Erste Test-News zu Grafikkarten",
        "link": "https://www.computerbase.de/news/grafikkarten/erste-test-news.1001/",
        "summary": "Ein kurzer Anriss & mehr.",
        "published": "Mon, 14 Dec 2026 07:30:00 +0100",
        "art": "news",
        "kategorie": "Grafikkarten",
        "autor": "Test Autor",
        "bild": "https://pics.computerbase.de/1/2/3/1001/bild.jpg",
    }


def test_arten() -> None:
    test, bericht = lies_feed(fixture("artikel.xml"))
    assert (test.art, bericht.art) == ("test", "bericht")
    (download,) = lies_feed(fixture("downloads.rss"))
    assert download.art == "download"
    assert download.zusammenfassung == "Ein Werkzeug für Beispiele."


def test_klartext_kuerzt_an_wortgrenze() -> None:
    assert klartext("<p>" + "Wort " * 100 + "</p>", 30) == "Wort Wort Wort Wort Wort Wort …"


@pytest.mark.parametrize("inhalt", ["kein xml", "<foo></foo>", "<rss></rss>"])
def test_ungueltige_feeds(inhalt: str) -> None:
    with pytest.raises(FeedFehler):
        lies_feed(inhalt)
