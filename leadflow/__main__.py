import argparse
import json
import logging
from contextlib import closing
from pathlib import Path

from .guardrails import mask
from .llm import LLM
from .pipeline import delivery_state, expire_awaiting, handle_webhook, recover
from .store import Store


def display(row, known):
    safe = dict(row)
    for key in ("name", "email", "phone", "instagram_handle", "ig_id", "destination"):
        if safe.get(key):
            safe[key] = "[redacted]"
    for key in ("sources", "signals", "extracted", "detail", "decision", "model_output"):
        if safe.get(key) is not None:
            safe[key] = json.loads(safe[key])
    if isinstance(safe.get("detail"), dict) and "event_key" in safe["detail"]:
        safe["detail"]["event_key"] = mask(safe["detail"]["event_key"], *known)
    if safe.get("extracted"):
        safe["extracted"] = {
            key: mask(value, *known) if isinstance(value, str) else value
            for key, value in safe["extracted"].items()
        }
    safe.pop("contact_context", None)
    for key in ("company", "text", "body", "payload", "error", "event_key"):
        if safe.get(key):
            safe[key] = mask(safe[key], *known)
    return safe


def main():
    parser = argparse.ArgumentParser(prog="python -m leadflow")
    commands = parser.add_subparsers(dest="command", required=True)
    ingest = commands.add_parser("ingest")
    ingest.add_argument("files", type=Path, nargs="+")
    expire = commands.add_parser("expire")
    expire.add_argument("--hours", type=int, default=48, help="hours since clarification was sent (default: 48)")
    recovery = commands.add_parser("recover")
    recovery.add_argument("--hours", type=int, default=0, help="minimum age of processing claims to list (default: 0)")
    commands.add_parser("leads")
    show = commands.add_parser("show")
    show.add_argument("lead_id", type=int)
    args = parser.parse_args()
    if args.command in {"expire", "recover"} and args.hours < 0:
        parser.error("--hours must be non-negative")

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    db = Store()
    with closing(db.conn):
        if args.command == "ingest":
            llm = LLM()
            result = [handle_webhook(db, llm, json.loads(path.read_text())) for path in args.files]
            for event in result:
                if "lead_id" in event:
                    event["delivery"] = delivery_state(db, event["lead_id"])
        elif args.command == "expire":
            result = {"expired": expire_awaiting(db, LLM(), older_than_hours=args.hours)}
        elif args.command == "recover":
            result = recover(db, older_than_hours=args.hours)
        elif args.command == "leads":
            result = [display(row, db.known_contacts(row["id"])) for row in db.conn.execute("SELECT * FROM leads ORDER BY id")]
        else:
            try:
                lead = db.lead(args.lead_id)
            except KeyError:
                parser.error("Lead not found")
            known = db.known_contacts(args.lead_id)
            result = {"lead": display(lead, known)}
            for table in ("messages", "outbox", "activity", "audit", "error_queue"):
                rows = db.conn.execute(f"SELECT * FROM {table} WHERE lead_id = ? ORDER BY rowid", (args.lead_id,))
                result[table] = [display(row, known) for row in rows]
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
