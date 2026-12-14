#!/usr/bin/env python3
"""Zeichen der Integration (Chip auf eigenem Orange) als PNG für brand/ rendern."""

import asyncio
from pathlib import Path

FARBE = "#e8580c"
SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
    f'<rect width="24" height="24" rx="5.5" fill="{FARBE}"/>'
    '<g fill="none" stroke="#fff" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
    '<rect x="7" y="7" width="10" height="10" rx="1.6"/>'
    '<path d="M10 10h4v4h-4zM9.5 4.5V7M14.5 4.5V7M9.5 17v2.5M14.5 17v2.5M4.5 9.5H7M4.5 14.5H7M17 9.5h2.5M17 14.5h2.5"/>'
    "</g></svg>"
)
ZIEL = Path(__file__).resolve().parent.parent / "custom_components" / "computerbase" / "brand"


async def main() -> None:
    from playwright.async_api import async_playwright

    ZIEL.mkdir(exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, px in (("icon.png", 256), ("icon@2x.png", 512)):
            seite = await b.new_page(viewport={"width": px, "height": px})
            svg = SVG.replace("<svg ", f'<svg width="{px}" height="{px}" ', 1)
            await seite.set_content(f'<html><body style="margin:0;background:transparent">{svg}</body></html>')
            await seite.screenshot(path=str(ZIEL / name), omit_background=True)
        await b.close()


if __name__ == "__main__":
    asyncio.run(main())
