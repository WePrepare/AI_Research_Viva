"""Smoke sweep of M09's screens, against `npm run dev:fixtures` on :5209.

    npm run dev:fixtures          (in another terminal; restart it for a clean slate)
    python tests/smoke.py         every screen, light and dark, into tests/out/
    python tests/smoke.py --flow  then click through Talk about it and a whole viva

Checks each screen has its one h1 (the room has none: its heading is the
question) and no console errors other than M11's (the voice engine is not
running here, and the screens say so). Writes a full-page screenshot per
screen and theme at 1440 px, the design's width, to compare with
plan_in_depth/ui_ai_research/screens/.

The flow runs in typed mode, because headless Chrome has no microphone: the
same mode a student gets when voice is down (ui §2, states).

Needs Playwright for Python and a Chromium (or Chrome: set CHROME=/path).
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

from playwright.sync_api import Browser, Page, expect, sync_playwright

BASE = os.environ.get("M09_WEB", "http://localhost:5209")
OUT = Path(__file__).resolve().parent / "out"
LONG_ANSWER = (
    "Halden released a thirty billion parameter open weights model, and the interesting part is how they trained it. "
    "They say the gains come from reinforcement learning on problems where the answer can be checked, maths and code, "
    "rather than from more pretraining, and it beats every larger model on reasoning."
)


def ist_date(offset_days: int = 0) -> str:
    """The briefing runs on Indian time: today's date there, give or take days."""
    now = datetime.now(timezone.utc) + timedelta(hours=5, minutes=30, days=offset_days)
    return now.date().isoformat()


def post(path: str, body: dict) -> dict:
    req = urllib.request.Request(
        BASE + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req) as res:
        return json.loads(res.read() or b"{}")


def finished_attempt(item: str) -> str:
    attempt = post("/v1/ai-daily/talk", {"item_id": item})
    for _ in range(2):
        post(f"/v1/ai-daily/talk/{attempt['id']}/answer", {"text": LONG_ANSWER, "spoken": True, "duration_ms": 26000})
    return attempt["id"]


# Paths are functions, so the attempts the feedback screens need are made
# only after Today in AI has been photographed as it starts.
SCREENS: list[tuple[str, Callable[[], str], bool]] = [
    ("01-today-in-ai", lambda: "/ai-research/today", True),
    ("02-talk-about-it", lambda: "/ai-research/today/halden-30b-reasoning/talk", True),
    ("03-talk-feedback", lambda: f"/ai-research/today/halden-30b-reasoning/talk/{finished_attempt('halden-30b-reasoning')}", True),
    ("03b-talk-feedback-all-good", lambda: f"/ai-research/today/arxiv%3A2612.04411/talk/{finished_attempt('arxiv:2612.04411')}", True),
    ("04-viva-home", lambda: "/ai-research", True),
    ("05-viva-room", lambda: "/ai-research/session/kv-demo", False),
    ("06-report", lambda: "/ai-research/session/kv-demo/report", True),
    ("07-archive", lambda: "/ai-research/today/archive", True),
    ("08-yesterday", lambda: f"/ai-research/today?date={ist_date(-1)}", True),
]


def open_page(browser: Browser, theme: str, errors: list[str]) -> Page:
    page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page.on(
        "console",
        lambda m: errors.append(m.text)
        if m.type == "error" and "/v1/voice" not in m.text and "Failed to load resource" not in m.text
        else None,
    )
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.add_init_script(f"localStorage.setItem('m09.theme', '{theme}')")
    return page


def settle(page: Page) -> None:
    page.wait_for_load_state("networkidle")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(400)


def sweep(browser: Browser, failures: list[str]) -> None:
    for name, path_of, has_h1 in SCREENS:
        path = path_of()
        for theme in ("light", "dark"):
            errors: list[str] = []
            page = open_page(browser, theme, errors)
            page.goto(BASE + path)
            settle(page)
            h1 = page.locator("h1").count()
            if has_h1 and h1 != 1:
                failures.append(f"{name} ({theme}): {h1} h1 elements")
            if errors:
                failures.append(f"{name} ({theme}): console: {errors[:3]}")
            page.screenshot(path=str(OUT / f"{name}-{theme}.png"), full_page=True)
            page.close()


def flow(browser: Browser, failures: list[str]) -> None:
    errors: list[str] = []
    page = open_page(browser, "light", errors)
    try:
        # Talk about it, typed: the opening, the follow-up, then the feedback.
        page.goto(BASE + "/ai-research/today")
        settle(page)
        page.get_by_role("button", name="Talk about it · 2 min").click()
        answer = page.get_by_label("Your answer")
        expect(answer).to_be_visible(timeout=10_000)
        answer.fill(LONG_ANSWER)
        page.get_by_role("button", name="Send my answer").click()
        expect(page.get_by_text("Your last answer on this card")).to_be_visible()
        page.get_by_label("Your answer").fill(
            "I think the gains are mostly the reinforcement learning, because the size is modest and the data claims are vague."
        )
        page.get_by_role("button", name="Send my answer").click()
        expect(page.get_by_role("heading", level=1)).to_have_text("A clear answer, with one claim too far")
        page.screenshot(path=str(OUT / "flow-1-feedback.png"), full_page=True)

        # Too short: no checks, "say a little more".
        page.get_by_role("button", name="Try again").click()
        page.get_by_label("Your answer").fill("It is a model.")
        page.get_by_role("button", name="Send my answer").click()
        expect(page.get_by_text("Your last answer on this card")).to_be_visible()
        page.get_by_label("Your answer").fill("It is good.")
        page.get_by_role("button", name="Send my answer").click()
        expect(page.get_by_role("heading", level=1)).to_have_text("Say a little more")

        # Save a card on Today in AI.
        page.goto(BASE + "/ai-research/today")
        settle(page)
        before = page.get_by_role("button", name="Saved", exact=True).count()
        page.get_by_role("button", name="Save", exact=True).first.click()
        expect(page.get_by_role("button", name="Saved", exact=True)).to_have_count(before + 1)

        # A whole viva: start, answer by typing, show working, a hint, pause, end.
        page.goto(BASE + "/ai-research")
        settle(page)
        page.get_by_role("radio", name="15 min").click()
        start = page.get_by_role("button", name="Start the viva · 15 min")
        expect(start).to_be_enabled()
        start.click()
        expect(page.get_by_text("question 1 of 3")).to_be_visible(timeout=10_000)
        page.get_by_label("Your answer").fill("The baseline was a lead-three summary, scored with ROUGE on twenty held-out articles.")
        page.keyboard.press("Control+Enter")
        expect(page.get_by_text("question 2 of 3")).to_be_visible()
        page.get_by_role("tab", name="Working").click()
        page.get_by_label("Add a line of working").fill("= 131,072 B per token")
        page.keyboard.press("Enter")
        expect(page.get_by_text("≈ 128 KiB")).to_be_visible()
        page.get_by_role("button", name="Hint").click()
        expect(page.get_by_text("Hint:")).to_be_visible()
        expect(page.get_by_role("button", name="Hint used")).to_be_disabled()
        page.get_by_role("button", name="Pause").click()
        expect(page.get_by_text("Paused ·")).to_be_visible()
        page.screenshot(path=str(OUT / "flow-2-paused.png"))
        page.get_by_role("button", name="Resume").click()
        expect(page.get_by_text("Paused ·")).to_be_hidden()
        page.get_by_role("button", name="End", exact=True).click()
        page.get_by_role("button", name="End", exact=True).click()
        expect(page.get_by_role("heading", level=1)).to_have_text("Strong on transformers; post-training is the gap")
        expect(page.get_by_text("You ended early")).to_be_visible()
        page.screenshot(path=str(OUT / "flow-3-report-ended-early.png"), full_page=True)

        # The home page offers nothing to continue once the viva has ended.
        page.goto(BASE + "/ai-research")
        settle(page)
        expect(page.get_by_text("is still open")).to_be_hidden()
    except Exception as exc:  # noqa: BLE001 - reported, with a screenshot of where it stopped
        page.screenshot(path=str(OUT / "flow-failed.png"), full_page=True)
        failures.append(f"flow: {exc}")
    if errors:
        failures.append(f"flow: console: {errors[:3]}")
    page.close()


def main() -> int:
    OUT.mkdir(exist_ok=True)
    failures: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROME") or None)
        sweep(browser, failures)
        if "--flow" in sys.argv:
            flow(browser, failures)
        browser.close()
    for f in failures:
        print("FAIL", f)
    print(f"{'ok' if not failures else 'failed'}: screenshots in {OUT}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
