"""Who is asking, in the platform's dev-header convention.

Platform_Core's `ai_core.guard` reads `X-Role` and `X-Candidate-Id` (a dev header
until a real resolver replaces it) and a student may touch only their own rows.
This module does the same in the few lines M09 needs, so the backend runs without
Platform_Core installed. When M09 moves onto Core (spec TODO Day 1), these two
functions are replaced by `candidate_guard()` and `require_role()`; the routes do
not change, because they only ever call `student()` and `staff()`.
"""

from __future__ import annotations

from fastapi import Header, HTTPException

STAFF_ROLES = {"staff", "admin", "reviewer"}


def student(x_candidate_id: str | None = Header(default=None), x_role: str | None = Header(default=None)) -> str:
    """The calling student's id. A staff caller must name the student in the path or query instead."""
    if not x_candidate_id:
        raise HTTPException(401, "Sign in to use this.")
    if x_role and x_role not in {"student", *STAFF_ROLES}:
        raise HTTPException(403, "That role cannot use this.")
    return x_candidate_id


def staff(x_role: str | None = Header(default=None), x_candidate_id: str | None = Header(default=None)) -> str:
    """A staff caller; returns who, for the audit trail of a takedown or an approval."""
    if x_role not in STAFF_ROLES:
        raise HTTPException(403, "Staff only.")
    return x_candidate_id or x_role


def may_act_for(caller_role: str | None, caller_id: str | None, candidate_id: str) -> bool:
    """A student acts only for themselves; staff may act for anyone (the erase request, a data subject's right)."""
    return caller_role in STAFF_ROLES or caller_id == candidate_id
