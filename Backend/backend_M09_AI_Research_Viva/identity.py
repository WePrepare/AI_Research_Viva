"""Who is asking: Platform_Core's identity, in the two or three shapes M09's routes need.

`principal_from_headers` is Core's single answer. Behind the shell it believes only the
signed `X-Identity` the shell adds (`ai_core.signed_identity`, installed at startup from
`IDENTITY_SECRET`); on a laptop with no secret it still reads `X-Role` and `X-Candidate-Id`.
The routes only ever call `student()` and `staff()`, so they did not change when M09 moved
off its own copy of that header convention (Deployment_Analysis FINDINGS B2).

Staff here are Core's `admin` and `reviewer`. There is no `staff` role: the shell never
issues one, and Core has none.
"""

from __future__ import annotations

from ai_core.identity import Principal, Role, principal_from_headers
from fastapi import HTTPException, Request

STAFF_ROLES = frozenset({Role.admin, Role.reviewer})


def who(request: Request) -> Principal:
    """The caller, or 401. Never trusts a header Core did not resolve."""
    principal = principal_from_headers(dict(request.headers))
    if principal is None:
        raise HTTPException(401, "Sign in to use this.")
    return principal


def student(request: Request) -> str:
    """The calling student's id. A staff caller must name the student in the path or query instead."""
    return who(request).subject


def staff(request: Request) -> str:
    """A staff caller; returns who, for the audit trail of a takedown or an approval."""
    principal = principal_from_headers(dict(request.headers))
    if principal is None or principal.role not in STAFF_ROLES:
        raise HTTPException(403, "Staff only.")  # 403 for nobody too: M09's answer before Core
    return principal.subject


def may_act_for(principal: Principal, candidate_id: str) -> bool:
    """A student acts only for themselves; staff may act for anyone (the erase request, a data subject's right)."""
    return principal.role in STAFF_ROLES or principal.subject == candidate_id
