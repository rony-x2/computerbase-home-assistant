#!/usr/bin/env python3
"""Zeichen der Integration als PNG für brand/ rendern: das Favicon von ComputerBase, hell und dunkel.

Quelle: https://www.computerbase.de/favicon.svg (Kopie in werkzeuge/computerbase-favicon.svg).
Das Favicon gehört der ComputerBase GmbH. Die Verwendung für diese Integration hat ComputerBase am
21.12.2026 erlaubt, unter der Bedingung, dass Beschreibung und Repository das Projekt klar als inoffizielles
Community-Projekt ausweisen; die Erlaubnis ist widerruflich. Für andere Zwecke gilt sie nicht.

Das SVG bringt eine eigene dunkle Fassung mit (prefers-color-scheme: dark); daraus entstehen dark_icon*.png.
"""

import asyncio
from pathlib import Path
import re

HIER = Path(__file__).resolve().parent
SVG = (HIER / "computerbase-favicon.svg").read_text(encoding="utf-8")
ZIEL = HIER.parent / "custom_components" / "computerbase" / "brand"


async def main() -> None:
    from playwright.async_api import async_playwright

    ZIEL.mkdir(exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for schema, vorsilbe in (("light", ""), ("dark", "dark_")):
            for name, px in (("icon.png", 256), ("icon@2x.png", 512)):
                seite = await b.new_page(viewport={"width": px, "height": px}, color_scheme=schema)
                svg = re.sub(r'width="64" height="64"', f'width="{px}" height="{px}" viewBox="0 0 64 64"', SVG, count=1)
                await seite.set_content(f'<html><body style="margin:0;background:transparent">{svg}</body></html>')
                await seite.screenshot(path=str(ZIEL / f"{vorsilbe}{name}"), omit_background=True)
        await b.close()


if __name__ == "__main__":
    asyncio.run(main())
