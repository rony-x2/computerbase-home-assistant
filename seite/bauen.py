#!/usr/bin/env python3
"""
bauen.py – baut die Projektseite „ComputerBase für Home Assistant“ nach seite/dist/.

  python3 seite/bauen.py                Seite, Zeichen und Vorschaubild schreiben
  python3 seite/bauen.py --ohne-bilder  nur die Seite

Die Vorführung zeigt die echte Karte aus custom_components/computerbase/frontend mit einem Abzug der Feeds
„News“ und „Tests & Berichte“ (seite/vorfuehrung.json, neu holen mit werkzeuge/vorfuehrung_holen.py).
"""

import asyncio
from datetime import date
import hashlib
import html
import json
from pathlib import Path
import re
import shutil
import sys

from beispiele import BEISPIELE, FEEDS

HIER = Path(__file__).resolve().parent
WURZEL = HIER.parent
ZIEL = HIER / "dist"
SEITE = "https://poc.deutschkaemer.info/computerbase-home-assistant/"
GITHUB = "https://github.com/rony-x2/computerbase-home-assistant"
KARTE = WURZEL / "custom_components" / "computerbase" / "frontend" / "computerbase-card.js"
V_CSS, V_JS = 1, 4
BESCHREIBUNG = (
    "News, Tests, Berichte und Downloads von ComputerBase in Home Assistant: eine gemeinsame Liste im Dashboard, "
    "29 Feeds bis hin zu einzelnen Themen und Ereignisse für Automationen."
)
BEFEHL_ZEILEN = (
    "cd /config && mkdir -p custom_components && \\\n"
    f"  curl -fsSL {GITHUB}/archive/refs/heads/main.tar.gz | \\\n"
    "  tar xz --strip-components=2 -C custom_components \\\n"
    "  computerbase-home-assistant-main/custom_components/computerbase && \\\n"
    "  ha core restart"
)
BEFEHL = re.sub(r"\s*\\\n\s*", " ", BEFEHL_ZEILEN)

VORFUEHRUNG = json.loads((HIER / "vorfuehrung.json").read_text(encoding="utf-8"))


def stand() -> str:
    """Abrufzeit des Abzugs, z. B. „14.12.2026, 13:10 Uhr“."""
    from datetime import datetime

    t = datetime.fromisoformat(VORFUEHRUNG["abgerufen"])
    return f"{t:%d.%m.%Y, %H:%M} Uhr"


FARBE, LINIE = "#e8580c", "#ffffff"
GLYPHE = (
    '<rect x="7" y="7" width="10" height="10" rx="1.6"/>'
    '<path d="M10 10h4v4h-4zM9.5 4.5V7M14.5 4.5V7M9.5 17v2.5M14.5 17v2.5M4.5 9.5H7M4.5 14.5H7M17 9.5h2.5M17 14.5h2.5"/>'
)

IKONEN = {
    "menue": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "schliessen": '<path d="M6 6l12 12M18 6L6 18"/>',
    "code": '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M13.5 4.5l-3 15"/>',
    "haken": '<circle cx="12" cy="12" r="9"/><path d="M8 12.4l2.8 2.8L16.2 9.6"/>',
    "karte": '<rect x="3.5" y="4" width="17" height="16" rx="2.5"/><path d="M7 8.5h10M7 12h10M7 15.5h6"/>',
    "blitz": '<path d="M13 3L5.5 13.5H11L10 21l7.5-10.5H12z"/>',
    "glocke": '<path d="M6.5 16.5V11a5.5 5.5 0 0 1 11 0v5.5l1.5 1.5H5z"/><path d="M10 20.5a2.2 2.2 0 0 0 4 0"/>',
    "rss": '<path d="M5 11a8 8 0 0 1 8 8M5 5a14 14 0 0 1 14 14"/><circle cx="6" cy="18" r="1.4"/>',
    "regler": '<path d="M5 7h9M18 7h1M5 17h3M12 17h7"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/>',
    "datei": '<path d="M7 3.5h7l4 4v13H7z"/><path d="M14 3.5v4h4M9.5 12h6M9.5 15.5h6"/>',
    "zaehler": '<path d="M4 17V7M8 17V7M12 17V7M16 17V7"/><path d="M3 12h18"/>',
    "lupe": '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5.5 5.5"/>',
    "lautsprecher": '<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"/>',
    "paket": '<path d="M12 3.5l8 4.5v8l-8 4.5-8-4.5V8z"/><path d="M4 8l8 4.5L20 8M12 12.5v8.5"/>',
    "konsole": '<rect x="3" y="4.5" width="18" height="15" rx="2"/><path d="M7 9.5l3 2.5-3 2.5M12.5 15h4.5"/>',
    "pfeil": '<path d="M7 17L17 7M9 7h8v8"/>',
    "mikrofon": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/>',
}

h = lambda s: html.escape(str(s), quote=True)  # noqa: E731


def ikon(name: str, klasse: str = "ikon") -> str:
    return (
        f'<svg class="{klasse}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{IKONEN[name]}</svg>'
    )


def zeichen(klasse: str = "projektzeichen kachelzeichen", eckig: bool = False) -> str:
    """Projektzeichen: Chip auf eigenem Orange (bewusst kein Logo von ComputerBase)."""
    return (
        f'<svg class="{klasse}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
        f'<rect width="24" height="24" rx="{0 if eckig else 5.5}" fill="{FARBE}"/>'
        f'<g fill="none" stroke="{LINIE}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
        f"{GLYPHE}</g></svg>"
    )


def code(text: str) -> str:
    """Für <pre>: maskiert, geschweifte Klammern als Zeichenreferenz (die Vorlage nutzt {{…}})."""
    return h(text.rstrip("\n")).replace("{", "&#123;").replace("}", "&#125;")


def beispiele_html() -> str:
    return "\n".join(
        f"""        <article class="kachel code-kachel beispiel">
          <h3 class="mit-logo">{ikon(name, "ikon logo")}{h(titel)}</h3>
          <p class="unter">{h(text)}</p>
          <pre class="code">{code(yaml)}</pre>
        </article>"""
        for name, titel, text, yaml in BEISPIELE
    )


def feeds_html() -> str:
    return "\n".join(f"            <li><span>{h(name)}</span><code>{h(pfad)}</code></li>" for name, pfad in FEEDS)


def import_link(datei: str) -> str:
    import urllib.parse

    quelle = f"{GITHUB}/blob/main/custom_components/computerbase/blueprints/{datei}"
    return "https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=" + urllib.parse.quote(
        quelle, safe=""
    )


def schema() -> str:
    person = {
        "@type": "Person",
        "@id": "https://deutschkaemer.info/#person",
        "name": "Dennis Deutschkämer",
        "url": "https://deutschkaemer.info",
    }
    quelle = {
        "@type": "NewsMediaOrganization",
        "@id": "https://www.computerbase.de/#organisation",
        "name": "ComputerBase",
        "url": "https://www.computerbase.de",
    }
    software = {
        "@type": "SoftwareApplication",
        "@id": SEITE + "#paket",
        "name": "ComputerBase für Home Assistant",
        "description": BESCHREIBUNG,
        "applicationCategory": "UtilitiesApplication",
        "operatingSystem": "Home Assistant",
        "isAccessibleForFree": True,
        "inLanguage": ["de", "en"],
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
        "softwareVersion": "1.0.0",
        "downloadUrl": GITHUB,
        "license": "https://opensource.org/license/mit",
        "author": {"@id": person["@id"]},
        "about": {"@id": quelle["@id"]},
    }
    quelltext = {
        "@type": "SoftwareSourceCode",
        "@id": SEITE + "#quelltext",
        "name": "computerbase-home-assistant",
        "codeRepository": GITHUB,
        "programmingLanguage": ["Python", "JavaScript"],
        "license": "https://opensource.org/license/mit",
        "author": {"@id": person["@id"]},
        "targetProduct": {"@id": software["@id"]},
    }
    seite = {
        "@type": "WebPage",
        "@id": SEITE + "#seite",
        "url": SEITE,
        "name": "ComputerBase für Home Assistant",
        "description": BESCHREIBUNG,
        "inLanguage": "de",
        "dateModified": date.today().isoformat(),
        "isPartOf": {
            "@type": "WebSite",
            "@id": "https://poc.deutschkaemer.info/#website",
            "name": "Proof of Concepts – Dennis Deutschkämer",
            "url": "https://poc.deutschkaemer.info/",
            "author": {"@id": person["@id"]},
        },
        "about": {"@id": quelle["@id"]},
        "mainEntity": {"@id": software["@id"]},
        "author": {"@id": person["@id"]},
        "primaryImageOfPage": SEITE + "og.png",
        "breadcrumb": {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": 1,
                    "name": "Proof of Concepts",
                    "item": "https://poc.deutschkaemer.info/",
                },
                {"@type": "ListItem", "position": 2, "name": "ComputerBase für Home Assistant", "item": SEITE},
            ],
        },
    }
    graph = {"@context": "https://schema.org", "@graph": [seite, software, quelltext, quelle, person]}
    return (
        '  <script type="application/ld+json">\n'
        + json.dumps(graph, ensure_ascii=False, indent=1).replace("</", "<\\/")
        + "\n  </script>"
    )


def vorschau_html() -> str:
    zeilen = "".join(
        f'<div class="z"><b><i>{h(art)}</i>{h(z)} – {h(t)}</b><span>{h(a)}</span></div>'
        for art, z, t, a in (
            ("News", "09:42", "Neuer Mini-PC mit leisem Lüfter vorgestellt", "Das Gehäuse fasst bis zu zwei SSDs …"),
            ("Test", "08:15", "Beispiel-Tastatur im Test: leise und flach", "Wie schlägt sich das flache Layout …"),
            ("News", "07:30", "Treiber-Update bringt mehr Leistung", "Vor allem ältere Spiele profitieren …"),
        )
    )
    return f"""<html><head><style>
body {{ margin:0; width:1200px; height:630px; background:#0f1115; color:#e8eaf0; font-family: system-ui, sans-serif;
  display:grid; grid-template-columns: 1fr 1.05fr; align-items:center; gap:48px; padding:0 72px; box-sizing:border-box; }}
.k {{ font-size:22px; letter-spacing:.12em; text-transform:uppercase; color:#f08a4b; margin:0 0 18px; }}
h1 {{ font-size:62px; line-height:1.05; margin:0 0 22px; }}
p {{ font-size:26px; line-height:1.4; color:#aab0bd; margin:0; }}
.karte {{ background:#1a1d24; border:1px solid #2a2f3a; border-radius:20px; padding:22px 24px; }}
.reiter {{ display:flex; gap:10px; margin-bottom:12px; }}
.reiter span {{ font-size:17px; border:1px solid #3a3f4a; border-radius:999px; padding:4px 14px; color:#cfd3dc; }}
.reiter span.an {{ background:#e8580c; border-color:#e8580c; color:#fff; }}
.kopf {{ display:flex; align-items:center; gap:12px; font-size:26px; font-weight:600; margin-bottom:10px; }}
.kopf svg {{ width:34px; height:34px; }}
.z {{ padding:11px 0; display:flex; flex-direction:column; gap:4px; }}
.z b {{ font-size:20px; color:#f0905a; }} .z span {{ font-size:16px; color:#8c93a1; }}
.z i {{ font-style:normal; font-size:13px; border:1px solid #3a3f4a; border-radius:4px; padding:0 6px; margin-right:8px; color:#aab0bd; vertical-align:2px; }}
.zeichen svg {{ width:88px; height:88px; margin-bottom:22px; }}
</style></head><body>
<div><div class="zeichen">{zeichen("")}</div><p class="k">Proof of Concept · Home Assistant</p>
<h1>ComputerBase für Home Assistant</h1><p>News, Tests und Berichte in einer Liste im Dashboard, mit Ereignissen für Automationen.</p></div>
<div class="karte"><div class="kopf">{zeichen("")}ComputerBase</div><div class="reiter"><span class="an">News</span><span class="an">Tests &amp; Berichte</span><span>Downloads</span></div>{zeilen}</div>
</body></html>"""


async def bilder() -> None:
    from playwright.async_api import async_playwright

    (ZIEL / "favicon.svg").write_text(zeichen("").replace(' class=""', ' xmlns="http://www.w3.org/2000/svg"') + "\n")
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, px, eckig in (
            ("favicon-32.png", 32, False),
            ("icon-192.png", 192, False),
            ("icon-512.png", 512, False),
            ("apple-touch-icon.png", 180, True),
        ):
            pg = await b.new_page(viewport={"width": px, "height": px})
            svg = zeichen("", eckig).replace("<svg ", f'<svg width="{px}" height="{px}" ', 1)
            await pg.set_content(f'<html><body style="margin:0;background:transparent">{svg}</body></html>')
            await pg.screenshot(path=str(ZIEL / name), omit_background=True)
            await pg.close()
        pg = await b.new_page(viewport={"width": 1200, "height": 630})
        await pg.set_content(vorschau_html())
        await pg.screenshot(path=str(ZIEL / "og.png"))
        await b.close()


def main() -> None:
    ZIEL.mkdir(exist_ok=True)
    ersetzen = {
        "SEITE": SEITE,
        "GITHUB": GITHUB,
        "BESCHREIBUNG": h(BESCHREIBUNG),
        "SCHEMA": schema(),
        "BEFEHL": h(BEFEHL),
        "BEFEHL_ZEILEN": h(BEFEHL_ZEILEN),
        "ZEICHEN": zeichen(),
        "IMPORT_BENACHRICHTIGUNG": h(import_link("benachrichtigung.yaml")),
        "IMPORT_AKTIONEN": h(import_link("neuer_beitrag.yaml")),
        "V_KARTE": hashlib.sha256(KARTE.read_bytes()).hexdigest()[:10],
        "FEEDS": feeds_html(),
        "BEISPIELE": beispiele_html(),
        "DEMO_DATEN": json.dumps(VORFUEHRUNG, ensure_ascii=False).replace("</", "<\\/"),
        "DEMO_STAND": h(stand()),
        "V_CSS": str(V_CSS),
        "V_JS": str(V_JS),
    }
    text = (HIER / "vorlage.html").read_text(encoding="utf-8")
    for k, v in ersetzen.items():
        text = text.replace("{{" + k + "}}", v)
    text = re.sub(r"\{\{ikon:([^:}]+)(?::([^}]+))?\}\}", lambda m: ikon(m[1], m[2] or "ikon"), text)
    assert "{{" not in text, re.findall(r"\{\{[^}]*\}\}", text)
    assert "—" not in text, "Geviertstrich gefunden"
    (ZIEL / "index.html").write_text(text, encoding="utf-8")
    for datei in ("seite.css", "seite.js"):
        shutil.copyfile(HIER / datei, ZIEL / datei)
    shutil.copyfile(KARTE, ZIEL / "computerbase-card.js")
    if "--ohne-bilder" not in sys.argv:
        asyncio.run(bilder())
    print("geschrieben:", ZIEL)


if __name__ == "__main__":
    main()
