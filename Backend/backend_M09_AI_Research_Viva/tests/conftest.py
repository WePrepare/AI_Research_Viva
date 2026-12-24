"""No test reads the published editions from GitHub."""

import pytest


@pytest.fixture(autouse=True)
def _no_edition_sync(monkeypatch):
    monkeypatch.setenv("M09_EDITION_SYNC", "off")
