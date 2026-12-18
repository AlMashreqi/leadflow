import logging
import os
import random

from .models import Status
from .store import now

TEMPLATES = {
    "clarify": "Hi {name}, thanks for reaching out to Prewise! So we can point you to the right person, could you share {questions}?",
    "booking": "Hi {name}, thanks for the details about {need}. The next step is a free 30-minute consultation on Google Meet or Microsoft Teams. Please pick a time that suits you here: {booking_url}",
    "followup": "Hi {name}, thanks for your interest in {need}. Whenever it suits you, you can book a free 30-minute consultation here: {booking_url}. Happy to answer any questions before then.",
    "nurture": "Hi {name}, thanks for getting in touch with Prewise. We'll share the occasional case study and update. Reply STOP at any time to opt out.",
    "booking_ack": "Thanks {name}, we've passed your message to our consultant, who will confirm a time with you directly. We won't confirm any slot automatically.",
}
SERVICE_LABELS = {
    "website": "a new website", "mobile_app": "a mobile app", "ecommerce": "an online store",
    "automation_ai": "automation and AI", "custom_software": "custom software",
    "marketing_seo": "SEO and digital marketing", "other": "your project",
}
QUESTIONS = {
    "need": "what you need", "budget": "your approximate budget", "timeline": "when you need it",
}
LOGGER = logging.getLogger(__name__)


def destination(lead, inbound) -> tuple[str, str] | None:
    if inbound and inbound["channel"] in {"dm", "comment"} and inbound["ig_id"]:
        return "ig_dm", inbound["ig_id"]
    if lead["phone"] and lead["phone_source"] != "text" and lead["email_source"] == "text":
        return "sms", lead["phone"]
    if lead["email"]:
        return "email", lead["email"]
    if lead["phone"]:
        return "sms", lead["phone"]
    return None


def cancel_pending(db, lead_id, except_template=""):
    db.conn.execute(
        """UPDATE outbox SET status = 'cancelled'
           WHERE lead_id = ? AND status = 'pending' AND template != ?""",
        (lead_id, except_template),
    )


def hand_over(db, lead_id, owner, *, reason=None):
    cancel_pending(db, lead_id)
    status = db.lead(lead_id)["status"]
    if status == Status.OPTED_OUT:
        return
    if status == Status.CLOSED:
        db.transition(lead_id, Status.QUALIFYING)
    if status != Status.HANDED_OVER:
        db.transition(lead_id, Status.HANDED_OVER)
    db.conn.execute(
        """UPDATE leads SET owner = ?, route = 'human', route_reason = ?,
           reason = CASE WHEN ? = 'delivery_failed' THEN ? ELSE reason END, updated_at = ?
           WHERE id = ?""", (owner, reason, reason, reason, now(), lead_id),
    )


def enqueue(db, lead, target, template, service_category, missing=()) -> bool:
    lead_id = lead["id"]
    if db.lead(lead_id)["status"] == Status.OPTED_OUT:
        return False
    idem_key = f"{lead_id}:{template}" + (":1" if template == "clarify" else "")
    count = db.conn.execute(
        """SELECT count(*) FROM outbox WHERE lead_id = ? AND status IN ('pending', 'sent')
           AND idem_key != ?""", (lead_id, idem_key),
    ).fetchone()[0]
    if count >= int(os.getenv("MAX_AUTO_MESSAGES", "3")):
        return False

    name = (lead["name"] or "").split(maxsplit=1)
    first = name[0] if name else ""
    if not first or not first[0].isalpha() or len(first) > 30 or not all(char.isalpha() or char == "-" for char in first):
        first = "there"
    body = TEMPLATES[template].format(
        name=first,
        need=SERVICE_LABELS[service_category],
        questions=" and ".join(QUESTIONS[key] for key in missing[:2]),
        booking_url=os.getenv("BOOKING_URL") or "https://example.com/book/prewise-consultation",
    )
    return bool(db.conn.execute(
        """INSERT INTO outbox (lead_id, idem_key, template, channel, destination, body, at)
           VALUES (?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(idem_key) DO UPDATE SET channel = excluded.channel,
               destination = excluded.destination, body = excluded.body, at = excluded.at,
               status = 'pending', attempts = 0
           WHERE outbox.status IN ('pending', 'cancelled') AND outbox.attempts = 0""",
        (lead_id, idem_key, template, *target, body, now()),
    ).rowcount)


def deliver(db, lead_id, *, fail_rate=0, sender=None):
    def eligible(message):
        if message["status"] != "pending":
            return False
        lead = db.lead(lead_id)
        if lead["status"] == Status.OPTED_OUT or (
            lead["status"] == Status.HANDED_OVER
            and not (message["template"] == "booking_ack" and lead["owner"] == "sales")
        ):
            db.conn.execute("UPDATE outbox SET status = 'cancelled' WHERE idem_key = ?", (message["idem_key"],))
            return False
        return db.conn.execute(
            "SELECT 1 FROM events WHERE lead_id = ? AND state = 'processing' LIMIT 1", (lead_id,),
        ).fetchone() is None

    for row in db.conn.execute(
        "SELECT rowid FROM outbox WHERE lead_id = ? AND status = 'pending' ORDER BY rowid", (lead_id,),
    ).fetchall():
        for _ in range(3):
            def claim_attempt():
                message = db.conn.execute("SELECT * FROM outbox WHERE rowid = ?", (row[0],)).fetchone()
                if message["in_flight"] or message["attempts"] >= 3 or not eligible(message):
                    return None
                db.conn.execute(
                    "UPDATE outbox SET in_flight = 1, attempts = attempts + 1 WHERE rowid = ?", (row[0],),
                )
                return message

            message = db.write(claim_attempt, stage="delivery_claim", lead_id=lead_id)
            if message is None:
                break
            received = None

            def receipt():
                nonlocal received
                if received is None:
                    current = db.conn.execute("SELECT * FROM outbox WHERE rowid = ?", (row[0],)).fetchone()
                    if not eligible(current):
                        db.conn.execute(
                            "UPDATE outbox SET in_flight = 0, attempts = attempts - 1 WHERE rowid = ?", (row[0],),
                        )
                        return False
                    try:
                        if random.random() < fail_rate:
                            raise OSError("Simulated delivery failure")
                        if sender is not None:
                            sender(dict(current), idem_key=current["idem_key"])
                    except Exception as exc:
                        received = (None, f"{type(exc).__name__}: delivery failed")
                    else:
                        received = (now(), None)
                sent_at, error = received
                if error:
                    db.conn.execute("UPDATE outbox SET in_flight = 0 WHERE rowid = ?", (row[0],))
                    if message["attempts"] + 1 < 3:
                        return True
                    db.conn.execute("UPDATE outbox SET status = 'failed' WHERE rowid = ?", (row[0],))
                    db.error("delivery", lead_id, message["body"], error)
                    hand_over(db, lead_id, "human", reason="delivery_failed")
                    return False

                db.conn.execute(
                    "UPDATE outbox SET status = 'sent', in_flight = 0, sent_at = ? WHERE rowid = ?", (sent_at, row[0]),
                )
                if message["template"] == "clarify":
                    db.conn.execute("UPDATE leads SET clarify_count = 1 WHERE id = ?", (lead_id,))
                return False

            if not db.write(receipt, stage="delivery_receipt", lead_id=lead_id):
                if received is not None and received[0]:
                    LOGGER.info("Sent template=%s lead_id=%s", message["template"], lead_id)
                break
