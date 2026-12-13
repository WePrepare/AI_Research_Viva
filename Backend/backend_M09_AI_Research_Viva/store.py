"""M09's storage: one SQLite file (spec §9).

Editions are published files; this store is where they are loaded to and where a
student's own rows live. Everything a student creates is keyed by `candidate_id`,
and `erase_candidate` removes all of it (FR-9.19, the platform's erase convention).
All datetimes are timezone-aware UTC ISO strings.
"""

from __future__ import annotations

import json
import sqlite3
import threading
from datetime import UTC, datetime
from pathlib import Path

_SCHEMA = """
CREATE TABLE IF NOT EXISTS editions (date TEXT PRIMARY KEY, body TEXT NOT NULL, loaded_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS withdrawals (item_id TEXT PRIMARY KEY, on_date TEXT NOT NULL, reason TEXT NOT NULL, by TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS points (candidate_id TEXT, item_id TEXT, saved_at TEXT, practised INTEGER DEFAULT 0,
                                   PRIMARY KEY (candidate_id, item_id));
CREATE TABLE IF NOT EXISTS reads (candidate_id TEXT, date TEXT, PRIMARY KEY (candidate_id, date));
CREATE TABLE IF NOT EXISTS talks (id TEXT PRIMARY KEY, candidate_id TEXT, item_id TEXT, body TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS prefs (candidate_id TEXT PRIMARY KEY, rovix INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS rovix_delivery (candidate_id TEXT PRIMARY KEY, edition_date TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS observations (id INTEGER PRIMARY KEY AUTOINCREMENT, candidate_id TEXT, concept TEXT,
                                         body TEXT, created_at TEXT, sent INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS engagement (candidate_id TEXT, item_id TEXT, kind TEXT, at TEXT);
CREATE TABLE IF NOT EXISTS weight_proposals (id INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT, status TEXT,
                                             created_at TEXT, reviewed_by TEXT, reviewed_at TEXT);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, body TEXT);
CREATE TABLE IF NOT EXISTS vivas (id TEXT PRIMARY KEY, candidate_id TEXT NOT NULL, body TEXT NOT NULL);
"""

#: Tables that hold a student's own rows. Erasing a student clears every one.
CANDIDATE_TABLES = ("points", "reads", "talks", "prefs", "rovix_delivery", "observations", "engagement", "vivas")


def now_iso() -> str:
    return datetime.now(UTC).isoformat()


class Store:
    def __init__(self, path: Path | str = ":memory:") -> None:
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(str(path), check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._lock = threading.RLock()
        with self._lock:
            self._db.executescript(_SCHEMA)

    def close(self) -> None:
        with self._lock:
            self._db.close()

    def _run(self, sql: str, args: tuple = ()) -> sqlite3.Cursor:
        with self._lock:
            cur = self._db.execute(sql, args)
            self._db.commit()
            return cur

    def _all(self, sql: str, args: tuple = ()) -> list[sqlite3.Row]:
        with self._lock:
            return self._db.execute(sql, args).fetchall()

    def _one(self, sql: str, args: tuple = ()) -> sqlite3.Row | None:
        with self._lock:
            return self._db.execute(sql, args).fetchone()

    def save_viva(self, candidate: str, session_id: str, body: dict) -> None:
        self._run("INSERT INTO vivas VALUES (?,?,?)", (session_id, candidate, json.dumps(body)))

    def vivas(self, candidate: str, session_id: str | None = None) -> dict[str, dict]:
        if session_id is None:
            rows = self._all("SELECT id, body FROM vivas WHERE candidate_id=?", (candidate,))
        else:
            rows = self._all("SELECT id, body FROM vivas WHERE candidate_id=? AND id=?", (candidate, session_id))
        return {row["id"]: json.loads(row["body"]) for row in rows}

    # ── editions and takedowns ───────────────────────────────────────────────

    def save_edition(self, edition: dict) -> None:
        self._run(
            "INSERT INTO editions (date, body, loaded_at) VALUES (?,?,?) ON CONFLICT(date) DO UPDATE SET body=excluded.body, loaded_at=excluded.loaded_at",
            (edition["date"], json.dumps(edition, ensure_ascii=False), now_iso()),
        )

    def edition_dates(self) -> list[str]:
        return [r["date"] for r in self._all("SELECT date FROM editions ORDER BY date DESC")]

    def edition(self, date: str) -> dict | None:
        row = self._one("SELECT body FROM editions WHERE date=?", (date,))
        return json.loads(row["body"]) if row else None

    def withdraw(self, item_id: str, reason: str, by: str) -> None:
        self._run(
            "INSERT INTO withdrawals (item_id, on_date, reason, by) VALUES (?,?,?,?) ON CONFLICT(item_id) DO UPDATE SET reason=excluded.reason",
            (item_id, now_iso()[:10], reason, by),
        )

    def restore(self, item_id: str) -> None:
        self._run("DELETE FROM withdrawals WHERE item_id=?", (item_id,))

    def withdrawals(self) -> dict[str, dict]:
        return {r["item_id"]: {"on": r["on_date"], "reason": r["reason"]} for r in self._all("SELECT * FROM withdrawals")}

    # ── a student's saved points and reading ─────────────────────────────────

    def save_point(self, candidate_id: str, item_id: str) -> None:
        self._run("INSERT OR IGNORE INTO points (candidate_id, item_id, saved_at) VALUES (?,?,?)", (candidate_id, item_id, now_iso()))

    def delete_point(self, candidate_id: str, item_id: str) -> None:
        self._run("DELETE FROM points WHERE candidate_id=? AND item_id=?", (candidate_id, item_id))

    def points(self, candidate_id: str) -> list[dict]:
        rows = self._all("SELECT * FROM points WHERE candidate_id=? ORDER BY saved_at DESC", (candidate_id,))
        return [dict(r) for r in rows]

    def bump_practised(self, candidate_id: str, item_id: str) -> None:
        self._run("UPDATE points SET practised = practised + 1 WHERE candidate_id=? AND item_id=?", (candidate_id, item_id))

    def mark_read(self, candidate_id: str, date: str) -> None:
        self._run("INSERT OR IGNORE INTO reads (candidate_id, date) VALUES (?,?)", (candidate_id, date))

    def days_read(self, candidate_id: str) -> list[str]:
        return [r["date"] for r in self._all("SELECT date FROM reads WHERE candidate_id=? ORDER BY date", (candidate_id,))]

    # ── talk attempts ────────────────────────────────────────────────────────

    def save_talk(self, talk_id: str, candidate_id: str, item_id: str, body: dict) -> None:
        self._run(
            "INSERT INTO talks (id, candidate_id, item_id, body, created_at) VALUES (?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET body=excluded.body",
            (talk_id, candidate_id, item_id, json.dumps(body, ensure_ascii=False), now_iso()),
        )

    def talk(self, talk_id: str) -> tuple[str, dict] | None:
        row = self._one("SELECT candidate_id, body FROM talks WHERE id=?", (talk_id,))
        return (row["candidate_id"], json.loads(row["body"])) if row else None

    def talk_count(self, candidate_id: str, item_id: str) -> int:
        row = self._one("SELECT COUNT(*) AS n FROM talks WHERE candidate_id=? AND item_id=?", (candidate_id, item_id))
        return int(row["n"])

    # ── Rovix opt-in, M04 observations, engagement ──────────────────────────

    def set_rovix(self, candidate_id: str, on: bool) -> None:
        self._run("INSERT INTO prefs (candidate_id, rovix) VALUES (?,?) ON CONFLICT(candidate_id) DO UPDATE SET rovix=excluded.rovix", (candidate_id, int(on)))

    def rovix_optins(self) -> list[str]:
        return [r["candidate_id"] for r in self._all("SELECT candidate_id FROM prefs WHERE rovix=1")]

    def rovix_pending(self, edition_date: str) -> list[str]:
        return [
            row["candidate_id"]
            for row in self._all(
                """SELECT p.candidate_id FROM prefs p
                   LEFT JOIN rovix_delivery d ON d.candidate_id=p.candidate_id
                   WHERE p.rovix=1 AND (d.edition_date IS NULL OR d.edition_date < ?)""",
                (edition_date,),
            )
        ]

    def mark_rovix_delivered(self, candidate_id: str, edition_date: str) -> None:
        self._run(
            """INSERT INTO rovix_delivery
               SELECT candidate_id, ? FROM prefs WHERE candidate_id=? AND rovix=1
               ON CONFLICT(candidate_id) DO UPDATE SET edition_date=max(edition_date, excluded.edition_date)""",
            (edition_date, candidate_id),
        )

    def rovix_on(self, candidate_id: str) -> bool:
        row = self._one("SELECT rovix FROM prefs WHERE candidate_id=?", (candidate_id,))
        return bool(row and row["rovix"])

    def add_observation(self, candidate_id: str, concept: str, body: dict) -> None:
        self._run("INSERT INTO observations (candidate_id, concept, body, created_at) VALUES (?,?,?,?)", (candidate_id, concept, json.dumps(body), now_iso()))

    def save_viva_observations(self, candidate: str, session_id: str, observations: list[dict]) -> None:
        # Replace the session's projection atomically, including after a review is withdrawn.
        with self._lock, self._db:
            if not self._one("SELECT 1 FROM vivas WHERE id=? AND candidate_id=?", (session_id, candidate)):
                return
            current = self._all(
                "SELECT body FROM observations WHERE candidate_id=? AND json_extract(body, '$.session_id')=? ORDER BY id",
                (candidate, session_id),
            )
            if [json.loads(row["body"]) for row in current] == observations:
                return
            self._db.execute(
                "DELETE FROM observations WHERE candidate_id=? AND json_extract(body, '$.session_id')=?",
                (candidate, session_id),
            )
            self._db.executemany(
                "INSERT INTO observations (candidate_id, concept, body, created_at) VALUES (?,?,?,?)",
                [(candidate, row["concept_id"], json.dumps(row), now_iso()) for row in observations],
            )

    def observations(self, candidate_id: str | None = None) -> list[dict]:
        sql, args = "SELECT * FROM observations", ()
        if candidate_id:
            sql, args = sql + " WHERE candidate_id=?", (candidate_id,)
        return [{**dict(r), "body": json.loads(r["body"])} for r in self._all(sql + " ORDER BY id", args)]

    def log_engagement(self, candidate_id: str, item_id: str, kind: str) -> None:
        self._run("INSERT INTO engagement (candidate_id, item_id, kind, at) VALUES (?,?,?,?)", (candidate_id, item_id, kind, now_iso()))

    def engagement(self) -> list[dict]:
        return [dict(r) for r in self._all("SELECT * FROM engagement")]

    # ── ranking weights and their reviewed re-fit ────────────────────────────

    def current_weights(self) -> dict | None:
        row = self._one("SELECT body FROM settings WHERE key='weights'")
        return json.loads(row["body"]) if row else None

    def add_proposal(self, body: dict) -> int:
        cur = self._run("INSERT INTO weight_proposals (body, status, created_at) VALUES (?,?,?)", (json.dumps(body), "pending", now_iso()))
        return int(cur.lastrowid)

    def proposals(self, status: str | None = None) -> list[dict]:
        if status:
            rows = self._all("SELECT * FROM weight_proposals WHERE status=? ORDER BY id", (status,))
        else:
            rows = self._all("SELECT * FROM weight_proposals ORDER BY id")
        return [{**dict(r), "body": json.loads(r["body"])} for r in rows]

    def review_proposal(self, proposal_id: int, approve: bool, reviewer: str) -> dict | None:
        row = self._one("SELECT * FROM weight_proposals WHERE id=? AND status='pending'", (proposal_id,))
        if not row:
            return None
        body = json.loads(row["body"])
        self._run(
            "UPDATE weight_proposals SET status=?, reviewed_by=?, reviewed_at=? WHERE id=?", ("approved" if approve else "rejected", reviewer, now_iso(), proposal_id)
        )
        if approve:
            self._run("INSERT INTO settings (key, body) VALUES ('weights', ?) ON CONFLICT(key) DO UPDATE SET body=excluded.body", (json.dumps(body["after"]),))
        return body

    # ── erase ────────────────────────────────────────────────────────────────

    def erase_candidate(self, candidate_id: str) -> dict[str, int]:
        """Remove everything this student created (FR-9.19). Returns rows removed per table."""
        removed: dict[str, int] = {}
        with self._lock:
            for table in CANDIDATE_TABLES:
                sql = f"DELETE FROM {table} WHERE candidate_id=?"  # noqa: S608 - table names are the constant above
                removed[table] = self._db.execute(sql, (candidate_id,)).rowcount
            self._db.commit()
        return removed
