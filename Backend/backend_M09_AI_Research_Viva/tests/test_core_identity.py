"""M09 takes its callers from Platform_Core's identity, and so from the shell's signed X-Identity.

Before this, M09 read `X-Role` and `X-Candidate-Id` itself, so with the shell in front of it
anyone who could reach the port could name themselves an admin (FINDINGS B2).
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time

import pytest
from ai_core import identity
from fastapi.testclient import TestClient
from starlette.requests import Request

from ..app import create_app
from ..viva import _identity_headers

SECRET = "m" * 32


def _signed(role: str, sub: str, secret: str = SECRET) -> dict[str, str]:
    body = base64.urlsafe_b64encode(json.dumps({"role": role, "sub": sub, "exp": int(time.time()) + 30}).encode()).rstrip(b"=").decode()
    mac = hmac.new(secret.encode(), f"v1.{body}".encode(), hashlib.sha256).digest()
    return {"X-Identity": f"v1.{body}." + base64.urlsafe_b64encode(mac).rstrip(b"=").decode()}


@pytest.fixture(autouse=True)
def _clean_identity(monkeypatch):
    monkeypatch.setattr(identity, "AUTH_MODE", "dev")
    monkeypatch.delenv("IDENTITY_SECRET", raising=False)
    monkeypatch.delenv("AI_REQUIRE_SIGNED_IDENTITY", raising=False)
    identity.set_resolver(None)
    yield
    identity.set_resolver(None)


@pytest.fixture()
def signed_client(tmp_path, monkeypatch):
    monkeypatch.setenv("IDENTITY_SECRET", SECRET)
    with TestClient(create_app(data_dir=tmp_path)) as c:
        yield c


READS = "/v1/ai-daily/reads"
DUE = "/v1/ai-daily/notifications/due"


def test_a_signed_student_is_a_student(signed_client):
    assert signed_client.get(READS, headers=_signed("student", "cand-1")).status_code == 200


def test_plain_headers_name_nobody_once_a_secret_is_set(signed_client):
    plain = {"X-Role": "student", "X-Candidate-Id": "cand-1"}
    assert signed_client.get(READS, headers=plain).status_code == 401
    assert signed_client.get(DUE, headers={"X-Role": "admin", "X-Candidate-Id": "x"}).status_code in (401, 403)


def test_a_forged_or_wrong_secret_identity_is_nobody(signed_client):
    assert signed_client.get(READS, headers=_signed("student", "cand-1", "z" * 32)).status_code == 401


def test_staff_routes_need_an_admin_or_reviewer(signed_client):
    assert signed_client.get(DUE, headers=_signed("admin", "ops-1")).status_code == 200
    assert signed_client.get(DUE, headers=_signed("reviewer", "rev-1")).status_code == 200
    assert signed_client.get(DUE, headers=_signed("student", "cand-1")).status_code == 403
    assert signed_client.get(DUE).status_code in (401, 403)


def test_a_student_erases_only_their_own_data(signed_client):
    me = _signed("student", "cand-1")
    assert signed_client.delete("/v1/ai-research/candidate/cand-2", headers=me).status_code == 403
    assert signed_client.delete("/v1/ai-research/candidate/cand-1", headers=me).status_code == 200
    assert signed_client.delete("/v1/ai-research/candidate/cand-2", headers=_signed("admin", "ops-1")).status_code == 200
    assert signed_client.delete("/v1/ai-research/candidate/cand-1").status_code == 401


def test_staff_is_not_a_role(tmp_path):
    """The shell never issues `staff`; Core has no such role. `admin` and `reviewer` are the staff."""
    with TestClient(create_app(data_dir=tmp_path)) as c:
        assert c.get(DUE, headers={"X-Role": "staff", "X-Candidate-Id": "s-1"}).status_code == 403
        assert c.get(DUE, headers={"X-Role": "admin", "X-Candidate-Id": "s-1"}).status_code == 200


def test_a_laptop_without_a_secret_still_trusts_headers(tmp_path):
    with TestClient(create_app(data_dir=tmp_path)) as c:
        assert c.get(READS, headers={"X-Role": "student", "X-Candidate-Id": "cand-1"}).status_code == 200


def test_a_deployment_that_requires_it_does_not_boot_without_it(tmp_path, monkeypatch):
    monkeypatch.setenv("AI_REQUIRE_SIGNED_IDENTITY", "1")
    with pytest.raises(RuntimeError, match="IDENTITY_SECRET"):
        with TestClient(create_app(data_dir=tmp_path)):
            pass


def _request(headers: dict[str, str]) -> Request:
    return Request({"type": "http", "headers": [(k.lower().encode(), v.encode()) for k, v in headers.items()]})


def test_calls_to_other_modules_carry_the_signed_identity():
    """M09 asks M06 on the student's behalf; M06 believes only what the shell signed."""
    signed = _signed("student", "cand-1")
    forwarded = _identity_headers(_request({**signed, "Authorization": "Bearer t"}))
    assert forwarded["x-identity"] == signed["X-Identity"]
    assert forwarded["authorization"] == "Bearer t"
