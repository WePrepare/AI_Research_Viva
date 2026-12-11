"""The spoken path of Talk about it and the room, headless.

    npm run dev:fixtures &  python tests/fake_m11.py &
    FAKE_AUDIO=/path/to/speech.wav python tests/voice_smoke.py

FAKE_AUDIO is any WAV of someone talking (Chrome loops it as the microphone);
without it Chrome's own fake mic only beeps, which the level detector rightly
does not count as speech.

Chrome's fake microphone plays a tone, which Core's level detector hears as
speech; fake_m11.py writes every stretch down as one sentence. So this checks
the wiring, not recognition: the mic opens after the question, the timer
starts at the first sound, the caption fills, "Done talking" ends the answer
with the recogniser's words, the follow-up replaces the question, and the
second answer lands on the feedback page. Then the same in the room.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("M09_WEB", "http://localhost:5209")
OUT = Path(__file__).resolve().parent / "out"


def main() -> int:
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=os.environ.get("CHROME") or None,
            args=[
                "--use-fake-ui-for-media-stream",
                "--use-fake-device-for-media-stream",
                *([f"--use-file-for-fake-audio-capture={os.environ['FAKE_AUDIO']}"] if os.environ.get("FAKE_AUDIO") else []),
                "--autoplay-policy=no-user-gesture-required",
            ],
        )
        context = browser.new_context(viewport={"width": 1440, "height": 900}, permissions=["microphone"])
        page = context.new_page()
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        try:
            page.goto(BASE + "/ai-research/today/halden-30b-reasoning/talk")
            # Speaking starts the clock: "0:0x of 1:00".
            expect(page.get_by_text(" of 1:00")).to_be_visible(timeout=20_000)
            # Long enough that the two answers pass "too short" (15 s spoken).
            page.wait_for_timeout(9000)
            page.screenshot(path=str(OUT / "voice-1-speaking.png"))
            page.get_by_role("button", name="Done talking").click()
            expect(page.get_by_text("Your last answer on this card")).to_be_visible(timeout=20_000)
            expect(page.get_by_text(" of 1:00")).to_be_visible(timeout=20_000)
            page.wait_for_timeout(8000)
            page.get_by_role("button", name="Done talking").click()
            expect(page.get_by_role("heading", level=1)).to_have_text("A clear answer, with one claim too far", timeout=20_000)

            page.goto(BASE + "/ai-research/session/kv-demo")
            expect(page.get_by_text("Listening")).to_be_visible(timeout=20_000)
            page.wait_for_timeout(3000)
            page.screenshot(path=str(OUT / "voice-2-room.png"))
            before = page.get_by_text("question 2 of 5").count()
            page.get_by_role("button", name="I'm done with this one").click()
            expect(page.get_by_text("question 3 of 5")).to_be_visible(timeout=20_000)
            assert before == 1
        except Exception as exc:  # noqa: BLE001
            page.screenshot(path=str(OUT / "voice-failed.png"), full_page=True)
            print("FAIL", exc)
            return 1
        finally:
            browser.close()
    if errors:
        print("FAIL page errors:", errors[:3])
        return 1
    print("ok: the spoken path works end to end")
    return 0


if __name__ == "__main__":
    sys.exit(main())
