"""The worker takes row locks per job. Failed attempts back off and stop at five."""

from datetime import timedelta

from sqlalchemy import select

from .db import (
    Repo,
    check,
    insert,
    members,
    now,
    one,
    sessions,
    tables,
    tokens,
    transaction,
    users,
)
from .exchange import download, logo_for, report_data


def heartbeat(name):
    t = tables["heartbeats"]
    with transaction() as c:
        if not c.execute(
            t.update().where(t.c.process == name).values(updated_at=now())
        ).rowcount:
            insert(c, t, process=name)


def check_worker(name):
    with transaction(False) as c:
        t = tables["heartbeats"]
        last = c.scalar(select(t.c.updated_at).where(t.c.process == name))
        return bool(
            last
            and now() - last < timedelta(seconds=660 if name == "scheduler" else 200)
        )


def export_one():
    t = tables["exports"]
    with transaction() as c:
        job = one(
            c,
            select(t)
            .where(t.c.status == "Queued", t.c.next_at <= now())
            .order_by(t.c.id)
            .with_for_update(skip_locked=True)
            .limit(1),
        )
        if not job:
            return
        user = one(
            c,
            select(members)
            .join(users)
            .where(
                members.c.id == job["member_id"],
                members.c.company_id == job["company_id"],
                users.c.active == True,
            ),
        )
        try:
            with c.begin_nested():
                check(
                    user
                    and user["role"] == job["role"]
                    and user["role"] in ("Admin", "Accountant", "Manager"),
                    "Permissions changed",
                )
                r = Repo(
                    c, job["company_id"], user["user_id"], user["role"], user["id"]
                )
                rows = report_data(r, job["name"], job["start"], job["end"])
                caption = " · ".join(
                    [r.company["name"], job["start"], job["end"], r.day]
                )
                content = download(
                    job["name"], job["fmt"], rows, caption, logo_for(r)
                ).body
                check(len(content) < 25_000_000, "Split this report by date")
                r.audit("Export ready", "exports", job["id"], rows=len(rows))
                data = dict(status="Ready", content=content)
        except Exception:
            attempt = job["tries"] + 1
            data = dict(
                status="Failed" if attempt >= 5 else "Queued",
                tries=attempt,
                next_at=now() + timedelta(seconds=2**attempt * 5),
            )
        c.execute(t.update().where(t.c.id == job["id"]).values(**data))


def expire():
    t = tables["exports"]
    with transaction() as c:
        c.execute(
            t.update()
            .where(t.c.status == "Ready", t.c.updated_at < now() - timedelta(days=1))
            .values(status="Expired", content=None)
        )
        c.execute(sessions.delete().where(sessions.c.expires < now()))
        c.execute(tokens.delete().where(tokens.c.expires < now()))


if __name__ == "__main__":
    import sys

    sys.exit(0 if check_worker(sys.argv[1]) else 1)
