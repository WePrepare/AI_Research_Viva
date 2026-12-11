"""Render the design screens to PNG at 1440 px wide and 2x density (2880 px), light and dark.

    python render.py                  # every screen, light and dark
    python render.py 01-today-in-ai   # one screen

Needs Playwright for Python and Microsoft Edge (channel="msedge"); no other setup.
"""
from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
OUT = HERE / "screens"
WIDTH, HEIGHT, SCALE = 1440, 900, 2


def render(names: list[str]) -> None:
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=SCALE)
        for name in names:
            for theme in ("light", "dark"):
                page.goto((HERE / f"{name}.html").as_uri() + ("?dark" if theme == "dark" else ""))
                page.evaluate("document.fonts.ready")
                page.wait_for_timeout(250)
                out = OUT / f"{name}-{theme}.png"
                page.screenshot(path=str(out), full_page=True)
                print(out.relative_to(HERE))
        browser.close()


if __name__ == "__main__":
    wanted = sys.argv[1:] or sorted(p.stem for p in HERE.glob("[0-9][0-9]-*.html"))
    render(wanted)
