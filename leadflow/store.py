import json
import os
import sqlite3
import time
from datetime import UTC, datetime
from pathlib import Path

from .guardrails import mask
from .models import InboundLead, Status

SCHEMA = """
CREATE TABLE IF NOT EXISTS leads (
    id INTEGER PRIMARY KEY, name TEXT, email TEXT, phone TEXT, instagram_handle TEXT, ig_id TEXT,
    company TEXT, sources TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'new', score TEXT,
    reason TEXT, confidence REAL, signals TEXT, extracted TEXT, route TEXT, owner TEXT,
    clarify_count INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS identities (
    kind TEXT NOT NULL, value TEXT NOT NULL, lead_id INTEGER NOT NULL REFERENCES leads(id),
    PRIMARY KEY(kind, value)
);
CREATE TABLE IF NOT EXISTS events (
    event_key TEXT PRIMARY KEY, lead_id INTEGER NOT NULL REFERENCES leads(id),
    state TEXT NOT NULL CHECK(state IN ('processing','done')), received_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS messages (
    lead_id INTEGER NOT NULL REFERENCES leads(id), direction TEXT NOT NULL DEFAULT 'in',
    source TEXT NOT NULL, channel TEXT NOT NULL, ig_id TEXT, text TEXT NOT NULL,
    at TEXT NOT NULL, received_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS outbox (
    lead_id INTEGER NOT NULL REFERENCES leads(id), idem_key TEXT NOT NULL UNIQUE,
    template TEXT NOT NULL, channel TEXT NOT NULL, destination TEXT NOT NULL, body TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','sent','failed','cancelled')),
    attempts INTEGER NOT NULL DEFAULT 0, at TEXT NOT NULL, sent_at TEXT
);
CREATE TABLE IF NOT EXISTS activity (
    lead_id INTEGER NOT NULL REFERENCES leads(id), at TEXT NOT NULL, kind TEXT NOT NULL, detail TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audit (
    lead_id INTEGER NOT NULL REFERENCES leads(id), at TEXT NOT NULL, model TEXT, prompt_version TEXT,
    input_masked TEXT NOT NULL, model_output TEXT NOT NULL, decision TEXT NOT NULL,
    action TEXT, latency_ms REAL, cost_usd REAL
);
CREATE TABLE IF NOT EXISTS error_queue (
    at TEXT NOT NULL, stage TEXT NOT NULL, lead_id INTEGER REFERENCES leads(id),
    payload TEXT NOT NULL, error TEXT NOT NULL, resolved INTEGER NOT NULL DEFAULT 0
);
"""

ALLOWED = {
    Status.NEW: {Status.QUALIFYING, Status.OPTED_OUT, Status.HANDED_OVER},
    Status.QUALIFYING: {Status.AWAITING_INFO, Status.SCORED, Status.HANDED_OVER, Status.OPTED_OUT},
    Status.AWAITING_INFO: {Status.QUALIFYING, Status.SCORED, Status.HANDED_OVER, Status.OPTED_OUT},
    Status.SCORED: {
        Status.QUALIFYING, Status.AWAITING_INFO, Status.FOLLOWUP_SENT, Status.NURTURE,
        Status.HANDED_OVER, Status.OPTED_OUT,
    },
    Status.FOLLOWUP_SENT: {Status.QUALIFYING, Status.HANDED_OVER, Status.CLOSED, Status.OPTED_OUT},
    Status.NURTURE: {Status.QUALIFYING, Status.HANDED_OVER, Status.CLOSED, Status.OPTED_OUT},
    Status.HANDED_OVER: {Status.CLOSED, Status.OPTED_OUT},
    Status.CLOSED: {Status.QUALIFYING, Status.OPTED_OUT},
    Status.OPTED_OUT: set(),
}


class InvalidTransition(ValueError):
    pass


def now() -> str:
    return datetime.now(UTC).isoformat()


def dump(value) -> str:
    return json.dumps(value, ensure_ascii=False)


def contacts(lead) -> tuple:
    return tuple(lead[key] for key in ("name", "email", "phone", "instagram_handle", "ig_id"))


class Store:
    def __init__(self, path=None):
        self.conn = sqlite3.connect(path or os.getenv("DB_PATH") or "leads.db", isolation_level=None)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.write(lambda: self.conn.executescript(SCHEMA), stage="schema")

    def write(self, operation, *, stage, lead_id=None, payload=""):
        for attempt in range(4):
            try:
                self.conn.execute("BEGIN IMMEDIATE")
                result = operation()
                self.conn.commit()
                return result
            except BaseException as exc:
                self.conn.rollback()
                if not isinstance(exc, sqlite3.OperationalError):
                    raise
                if attempt < 3:
                    time.sleep(0.05 * 2**attempt)
                    continue
                with Path("errors.jsonl").open("a", encoding="utf-8") as file:
                    file.write(dump({
                        "at": now(), "stage": stage, "lead_id": lead_id,
                        "payload": mask(payload), "error": mask(str(exc)),
                    }) + "\n")
                raise

    def lead(self, lead_id):
        lead = self.conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
        if lead is None:
            raise KeyError(f"Unknown lead {lead_id}")
        return lead

    def activity(self, lead_id, kind, detail):
        self.conn.execute(
            "INSERT INTO activity (lead_id, at, kind, detail) VALUES (?, ?, ?, ?)",
            (lead_id, now(), kind, dump(detail)),
        )

    def transition(self, lead_id, target: Status):
        current = self.lead(lead_id)["status"]
        if target not in ALLOWED[current]:
            raise InvalidTransition(f"{current} -> {target}")
        self.conn.execute(
            "UPDATE leads SET status = ?, updated_at = ? WHERE id = ?", (target, now(), lead_id),
        )
        self.activity(lead_id, "transition", {"from": current, "to": target})

    def error(self, stage, lead_id, payload, error):
        known = contacts(self.lead(lead_id))
        self.conn.execute(
            "INSERT INTO error_queue (at, stage, lead_id, payload, error) VALUES (?, ?, ?, ?, ?)",
            (now(), stage, lead_id, mask(payload, *known), mask(error, *known)[:200]),
        )

    def claim(self, lead: InboundLead) -> tuple[int, str, list[int]]:
        event = self.conn.execute(
            "SELECT * FROM events WHERE event_key = ?", (lead.event_key,),
        ).fetchone()
        if event:
            return event["lead_id"], event["state"], []

        identities = {
            kind: value for kind in ("email", "phone", "ig_id") if (value := getattr(lead, kind))
        }
        matches = set()
        for kind, value in identities.items():
            match = self.conn.execute(
                "SELECT lead_id FROM identities WHERE kind = ? AND value = ?", (kind, value),
            ).fetchone()
            if match:
                matches.add(match["lead_id"])
        ordered = sorted(matches, key=lambda lead_id: (self.lead(lead_id)["created_at"], lead_id))
        if ordered:
            lead_id = ordered[0]
        else:
            lead_id = self.conn.execute(
                "INSERT INTO leads (sources, created_at, updated_at) VALUES ('[]', ?, ?)",
                (now(), now()),
            ).lastrowid

        current = self.lead(lead_id)
        if len(ordered) < 2:
            for kind, value in identities.items():
                self.conn.execute(
                    "INSERT OR IGNORE INTO identities VALUES (?, ?, ?)", (kind, value, lead_id),
                )
            self.conn.execute(
                """UPDATE leads SET name = coalesce(?, name), email = coalesce(?, email),
                   phone = coalesce(?, phone), instagram_handle = coalesce(?, instagram_handle),
                   ig_id = coalesce(?, ig_id), company = coalesce(?, company) WHERE id = ?""",
                (lead.name, lead.email, lead.phone, lead.instagram_handle, lead.ig_id, lead.company, lead_id),
            )
        sources = sorted(set(json.loads(current["sources"])) | {lead.source})
        self.conn.execute("UPDATE leads SET sources = ? WHERE id = ?", (dump(sources), lead_id))
        received = lead.received_at.isoformat()
        self.conn.execute(
            "INSERT INTO events VALUES (?, ?, 'processing', ?)", (lead.event_key, lead_id, received),
        )
        self.conn.execute(
            """INSERT INTO messages (lead_id, source, channel, ig_id, text, at, received_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (lead_id, lead.source, lead.channel, lead.ig_id, lead.message, now(), received),
        )
        return lead_id, "new", ordered if len(ordered) > 1 else []

    def finish(self, event_key):
        self.conn.execute("UPDATE events SET state = 'done' WHERE event_key = ?", (event_key,))
