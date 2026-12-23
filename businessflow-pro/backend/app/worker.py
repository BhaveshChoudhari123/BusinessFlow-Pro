"""Database outbox with bounded retry. Run scheduler separately from the sender."""

import logging
import os
import smtplib
import sys
import time
from datetime import date, timedelta
from email.message import EmailMessage

import sqlalchemy as sa
from sqlalchemy import select

from .auth import current, roles
from .db import (
    Repo,
    companies,
    insert,
    mail,
    members,
    now,
    one,
    prod,
    tables,
    transaction,
)
from .records import operational, readable, save
from .trade import after


def notify(r):
    t = tables["notifications"]

    def alert(k, x, title, extra=""):
        code = f"{k}-{x['id']}-{x['status']}-{extra}"
        if r.find("notifications", member_id=r.mid, code=code):
            return
        with r.c.begin_nested() as nested:
            try:
                r.add(
                    "notifications",
                    name=title + " · " + x["name"],
                    target=k,
                    member_id=r.mid,
                    code=code,
                    status="Unread",
                )
            except sa.exc.IntegrityError:
                nested.rollback()

    if r.role in ["Admin", "Accountant"]:
        t = tables["settlements"]
        refs = r.c.execute(
            select(t.c.reference).where(t.c.company_id == r.cid)
        ).scalars()
        linked = set(refs)
        for x in r.c.execute(
            r.q("expected").order_by(tables["expected"].c.id.desc()).limit(15)
        ).mappings():
            if (
                x["name"] not in linked
                and after(x["date"], int(r.settings["days"])) < r.day
            ):
                alert("reconciliation", x, "Check settlement reference")
        for x in r.all("reviews", status="Under investigation"):
            alert("anomalies", x, "Unusual transaction")
    for x in r.all("exports", member_id=r.mid, status="Failed"):
        alert("reports", x, "Report failed")
    for k in ["tasks", "leads", "products", "invoices", "orders", "imports", "cases"]:
        if k not in readable[r.role]:
            continue
        t = tables[k]
        q = r.q(k).where(t.c.status != "Archived")
        if k == "products":
            q = q.where(t.c.stock - t.c.reserved <= t.c.reorder)
        if k in ["tasks", "leads"]:
            q = q.where(
                t.c.owner == r.mid, t.c.status.not_in(["Won", "Lost", "Completed"])
            )
        if k == "invoices":
            q = q.where(t.c.balance > 0)
        if k == "imports" and r.role == "Manager":
            q = q.where(t.c.source.in_(operational))
        if k == "orders" and r.role == "Employee":
            q = q.where(t.c.details["creator"].as_integer() == r.mid)
        if k == "cases":
            q = q.where(t.c.owner == r.mid, t.c.status != "Resolved")
        for x in r.c.execute(q.order_by(t.c.id.desc()).limit(6)).mappings():
            title = {
                "tasks": "Task assigned",
                "leads": "Follow-up",
                "products": "Low stock",
                "orders": "Order " + x["status"],
                "invoices": "Payment pending",
                "imports": "Import complete",
                "cases": "Investigation assigned",
            }[k]
            if x.get("due") and x["due"] < r.day:
                title = "Overdue " + k.rstrip("s")
            if k == "products" and x["stock"] == x["reserved"]:
                title = "Out of stock"
            alert(k, x, title, title)


def send():
    if not os.getenv("SMTP_HOST"):
        return
    with transaction() as c:
        x = one(
            c,
            select(mail)
            .where(mail.c.sent == False, mail.c.tries < 6, mail.c.next_at <= now())
            .order_by(mail.c.id)
            .with_for_update(skip_locked=True)
            .limit(1),
        )
        if not x:
            return
        try:
            msg = EmailMessage()
            msg["Subject"] = x["subject"]
            msg["To"] = x["recipient"]
            msg["From"] = os.getenv("EMAIL_FROM", "flow@localhost")
            msg.set_content(x["body"])
            if x["attachment"]:
                msg.add_attachment(
                    x["attachment"],
                    maintype="application",
                    subtype="pdf",
                    filename="invoice.pdf",
                )
            with smtplib.SMTP(
                os.environ["SMTP_HOST"], int(os.getenv("SMTP_PORT", 1025)), timeout=8
            ) as client:
                if prod or os.getenv("SMTP_TLS") == "1":
                    client.starttls()
                if os.getenv("SMTP_USERNAME"):
                    client.login(
                        os.environ["SMTP_USERNAME"], os.environ["SMTP_PASSWORD"]
                    )
                client.send_message(msg)
            data = dict(sent=True, body="", attachment=None)
        except Exception:
            data = dict(
                tries=x["tries"] + 1,
                next_at=now() + timedelta(seconds=10 * 2 ** x["tries"]),
            )
        c.execute(mail.update().where(mail.c.id == x["id"]).values(**data))


def schedule():
    with transaction() as c:
        for co in c.execute(select(companies).with_for_update()).mappings():
            cid = co["id"]
            for m in c.execute(
                select(members).where(
                    members.c.company_id == cid, members.c.role.in_(roles)
                )
            ).mappings():
                r = Repo(c, cid, m["user_id"], m["role"], m["id"])
                u = current(r)
                if not u["active"]:
                    continue
                notify(r)
                alerts = [
                    x["name"]
                    for x in r.all("notifications", member_id=r.mid, status="Unread")
                ]
                if u["verified"]:
                    for freq in ["daily", "weekly", "alerts"]:
                        if (
                            not u["preferences"].get(freq)
                            or (
                                freq == "weekly"
                                and date.fromisoformat(r.day).weekday() != 0
                            )
                            or (freq == "alerts" and not alerts)
                        ):
                            continue
                        key = f"{freq}-{r.mid}-{r.day}"
                        if not one(c, select(mail.c.id).where(mail.c.dedupe == key)):
                            insert(
                                c,
                                mail,
                                company_id=cid,
                                recipient=u["email"],
                                subject=co["name"] + " · " + freq,
                                body="Open notifications: "
                                + str(len(alerts))
                                + "\n"
                                + "\n".join(alerts[:20]),
                                dedupe=key,
                            )
                if r.role == "Admin":
                    for x in r.all("expenses", status="Approved"):
                        freq = x["details"].get("recurring")
                        if freq not in ("Monthly", "Weekly") or x["details"].get(
                            "scheduled"
                        ):
                            continue
                        from calendar import monthrange

                        dt = date.fromisoformat(x["date"])
                        next_month = dt.replace(day=28) + timedelta(days=5)
                        due = (
                            after(x["date"], 7)
                            if freq == "Weekly"
                            else next_month.replace(
                                day=min(
                                    dt.day,
                                    monthrange(next_month.year, next_month.month)[1],
                                )
                            ).isoformat()
                        )
                        if due <= r.day:
                            save(r, "expenses", {**x, **x["details"], "date": due})
                            r.edit(
                                "expenses",
                                x["id"],
                                details={**x["details"], "scheduled": due},
                            )


if __name__ == "__main__":
    scheduler = "schedule" in sys.argv
    from .jobs import expire, export_one, heartbeat

    while True:
        try:
            heartbeat("scheduler" if scheduler else "worker")
            if scheduler:
                schedule()
                expire()
            else:
                send()
                export_one()
        except Exception as ex:
            logging.error("Job failed %s", type(ex).__name__)
        time.sleep(300 if scheduler else 2)
