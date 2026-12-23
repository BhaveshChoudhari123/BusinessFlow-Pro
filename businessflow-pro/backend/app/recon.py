from collections import Counter, defaultdict
from datetime import date

from .auth import string
from .db import check, money, tables, when
from .records import owner
from .trade import after, choice, priorities


def settle(r, d):
    # Actual is always bank-net. Reported deductions are metadata only.
    reference = string(
        d.get("reference")
        or d.get("invoice")
        or d.get("payment")
        or d.get("transaction")
        or "Unreferenced"
    )
    details = {
        k: str(d[k])[:128]
        for k in ["invoice", "customer", "payment", "transaction", "payment_date"]
        if d.get(k)
    }
    for k in ["commission", "fees", "refund", "deductions", "delivery", "tax"]:
        if str(d.get(k, "")) != "":
            details[k] = str(money(d[k]))
    if details.get("payment_date"):
        details["payment_date"] = when(details["payment_date"])
    return r.add(
        "settlements",
        name=string(d["name"]),
        source=string(d.get("source") or "Bank"),
        date=when(d.get("date") or r.day),
        amount=money(d["amount"]),
        reference=reference,
        details=details,
    )


def allocate(r, d):
    s = r.get("settlements", d["settlement_id"])
    rows = d["items"]
    check(isinstance(rows, list) and 0 < len(rows) <= 100, "Select allocations")
    values = [(r.get("expected", x["expected_id"]), money(x["amount"])) for x in rows]
    check(
        sum(a for e, a in values) == s["amount"]
        and len(set(e["id"] for e, a in values)) == len(values)
        and all(a > 0 for e, a in values),
        "Allocate the full net settlement once",
    )
    t = tables["allocations"]
    r.c.execute(t.delete().where(t.c.company_id == r.cid, t.c.settlement_id == s["id"]))
    for e, a in values:
        r.add(
            "allocations",
            name=s["name"],
            settlement_id=s["id"],
            expected_id=e["id"],
            amount=a,
        )
    r.audit("Manual allocation", "settlements", s["id"], allocations=rows)
    return {"ok": True}


def reconcile(r):
    es = r.all("expected")
    ss = r.all("settlements")
    cases = {x["name"]: x for x in r.all("cases")}
    lookup = defaultdict(set)
    for e in es:
        for v in [e["name"]] + [
            e["details"].get(k) for k in ["invoice", "payment", "transaction"]
        ]:
            if v:
                lookup[v].add(e["id"])
    # A partial payment can share the order reference. A repeated transaction is held.
    counts = Counter(s["details"].get("transaction") for s in ss)
    alloc = defaultdict(list)
    for a in r.all("allocations"):
        alloc[a["settlement_id"]].append(a)
    groups = defaultdict(list)
    rows = []
    days = int(r.settings.get("days", 5))
    tolerance = money(r.settings.get("tolerance", 0))

    def append(key, ref, expected, actual, reason, day, **kw):
        c = cases.get(key, {})
        diff = expected - actual
        closed = c.get("status") == "Resolved"
        loss = c.get("loss", 0)
        recovery = c.get("recovered", 0)
        risk = (
            max(0, diff - loss - recovery) if reason != "Matched" and not closed else 0
        )
        rows.append(
            dict(
                name=ref,
                key=key,
                date=day,
                expected=expected,
                actual=actual,
                difference=diff,
                risk=risk,
                reason=reason,
                status="Resolved" if closed else reason,
                case=c,
                loss=loss,
                recovered=recovery,
                age=max(0, (date.fromisoformat(r.day) - date.fromisoformat(day)).days),
                **kw,
            )
        )

    for s in ss:
        if alloc[s["id"]]:
            for a in alloc[s["id"]]:
                groups[a["expected_id"]].append((s, a["amount"], True))
            continue
        matches = set()
        for v in [s["reference"]] + [
            s["details"].get(k) for k in ["invoice", "payment", "transaction"]
        ]:
            matches.update(lookup.get(v, set()))
        duplicate = (
            s["details"].get("transaction") and counts[s["details"]["transaction"]] > 1
        )
        if len(matches) == 1 and not duplicate:
            groups[next(iter(matches))].append((s, s["amount"], False))
        else:
            suggested = [
                e["name"]
                for e in es
                if abs(e["amount"] - s["amount"]) <= tolerance
                and abs(
                    (date.fromisoformat(e["date"]) - date.fromisoformat(s["date"])).days
                )
                <= days
            ][:5]
            append(
                "S" + str(s["id"]),
                s["name"],
                0,
                s["amount"],
                "Duplicate"
                if duplicate
                else "Requires Investigation"
                if suggested or matches
                else "Unmatched",
                s["date"],
                settlement_id=s["id"],
                suggested=suggested,
                reference=s["reference"],
            )
    invoices = Counter(e["details"].get("invoice") for e in es)
    for e in es:
        parts = groups[e["id"]]
        amount = sum(a for s, a, m in parts)
        diff = e["amount"] - amount
        reason = "Matched"
        inv = e["details"].get("invoice")
        if inv and invoices[inv] > 1:
            reason = "Duplicate"
        elif not parts and e["amount"]:
            reason = (
                "Settlement Pending"
                if after(e["date"], days) >= r.day
                else (
                    "Missing COD"
                    if e["details"].get("method") == "Cash on Delivery"
                    else "Missing payment"
                )
            )
        elif abs(diff) > tolerance:
            reason = (
                ("Partially Matched" if len(parts) > 1 else "Short Payment")
                if diff > 0
                else "Overpayment"
            )
        elif any(
            not m
            and abs(
                (date.fromisoformat(s["date"]) - date.fromisoformat(e["date"])).days
            )
            > days
            for s, a, m in parts
        ):
            reason = "Delayed settlement"
        for k, label in [
            ("fees", "Unauthorized deductions"),
            ("deductions", "Unauthorized deductions"),
            ("commission", "Commission Mismatch"),
            ("refund", "Refund Mismatch"),
        ]:
            reported = [
                money(s["details"][k])
                for s, a, m in parts
                if not m and k in s["details"]
            ]
            if reported and abs(sum(reported) - e[k]) > tolerance:
                reason = label
        for f in ["invoice", "payment", "transaction"]:
            if any(
                not m
                and s["details"].get(f)
                and e["details"].get(f)
                and e["details"][f] != s["details"][f]
                for s, a, m in parts
            ):
                reason = "Requires Investigation"
        deductions = [
            money(s["details"].get("delivery", 0)) + money(s["details"].get("tax", 0))
            for s, a, m in parts
            if not m and ("delivery" in s["details"] or "tax" in s["details"])
        ]
        if deductions and abs(sum(deductions) - e["deductions"]) > tolerance:
            reason = "Unauthorized deductions"
        if any(
            not m
            and (
                s["details"].get("customer")
                and e["details"].get("customer")
                and s["details"]["customer"] != e["details"]["customer"]
            )
            for s, a, m in parts
        ):
            reason = "Requires Investigation"
        append(
            "E" + str(e["id"]),
            e["name"],
            e["amount"],
            amount,
            reason,
            e["date"],
            expected_id=e["id"],
            references=[s["name"] for s, a, m in parts],
            method=e["details"].get("method"),
        )
    return sorted(rows, key=lambda x: (x["risk"], x["date"]), reverse=True)


def totals(rows):
    sums = {
        k: sum(x[k] for x in rows)
        for k in ["expected", "actual", "difference", "risk", "loss", "recovered"]
    }
    closed = sum(x["status"] == "Resolved" for x in rows)
    matched = sum(x["reason"] == "Matched" for x in rows)
    n = sum(x["status"] not in ["Resolved", "Matched"] for x in rows)
    return dict(
        **sums,
        open=n,
        resolved=closed,
        accuracy=round(matched * 100 / len(rows), 1) if rows else None,
        recovery_rate=round(
            100
            * sums["recovered"]
            / max(1, sums["recovered"] + sums["risk"] + sums["loss"]),
            1,
        ),
    )


def investigate(r, d):
    key = d["key"]
    x = next((x for x in reconcile(r) if x["key"] == key), None)
    check(x, "Unknown discrepancy")
    c = x["case"]
    recovery = money(d.get("recovery") or 0)
    recovered = x["recovered"] + recovery
    loss = money(d.get("loss", x["loss"]))
    check(
        recovered + loss <= max(0, x["difference"])
        or (not recovery and loss == x["loss"]),
        "Recovery or confirmed loss exceeds shortfall",
    )
    args = dict(
        priority=choice(d.get("priority", "Medium"), priorities),
        owner=owner(r, d, True),
        status=choice(d["status"], ["Open", "Investigating", "Resolved", "Reopened"]),
        recovered=recovered,
        loss=loss,
        details={"reference": x["name"]},
    )
    row = r.edit("cases", c["id"], **args) if c else r.add("cases", name=key, **args)
    if recovery:
        r.add("recoveries", case_id=row["id"], amount=recovery, name=x["name"])
    if d.get("note"):
        r.add(
            "notes",
            entity="cases",
            record_id=row["id"],
            author=r.user,
            name=string(d["note"], 2500),
        )
    r.audit("Investigation", "cases", row["id"], previous=c, updated=row)
    return row
