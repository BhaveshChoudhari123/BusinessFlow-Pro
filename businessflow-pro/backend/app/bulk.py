"""Development-only, bounded-memory generator for historical closed orders."""

from collections import defaultdict
from decimal import Decimal
from .db import tables, money, check
from .trade import after, methods, flow


def history(r, day, customers, products, total, rng):
    # Capture generated parent keys in input order, then batch each dependent table.
    from sqlalchemy import bindparam

    def flush(k, rows, ids=False):
        if not rows:
            return []
        t = tables[k]
        for row in rows:
            row["company_id"] = r.cid
        stmt = t.insert()
        if ids:
            stmt = stmt.returning(t.c.id, sort_by_parameter_order=True)
        result = r.c.execute(stmt, rows)
        return list(result.scalars()) if ids else []

    customers.sort(key=lambda x: x["date"])
    if customers[0]["date"] > after(day, -364):
        customers[0]["date"] = after(day, -364)
        r.edit("customers", customers[0]["id"], date=customers[0]["date"])
    count = 1
    for start in range(0, total, 400):
        orders = []
        lines = []
        children = defaultdict(list)
        for j in range(start, min(start + 400, total)):
            dt = after(day, -int((1 - j / total) ** 2 * 363))
            while count < len(customers) and customers[count]["date"] <= dt:
                count += 1
            c = customers[rng.randrange(count)]
            p = products[rng.randrange(len(products))]
            q = rng.choice([1, 1, 1, 2, 3])
            gross = p["price"] * q
            discount = money(50 if j % 9 == 0 else 0)
            tax = money((gross - discount) * p["tax"] / 100)
            amt = gross - discount + tax
            paid = amt if j % 23 else Decimal(0)
            orders.append(
                dict(
                    date=dt,
                    name="SO-" + str(10001 + j),
                    customer_id=c["id"],
                    method=methods[j % 5],
                    subtotal=gross,
                    discount=discount,
                    tax=tax,
                    shipping=0,
                    amount=amt,
                    paid=paid,
                    returned=0,
                    refunded=0,
                    status="Delivered",
                    payment_status="Paid" if paid else "Failed",
                    details=dict(
                        customer=c["name"], tax_mode="CGST + SGST", creator=r.mid
                    ),
                )
            )
            lines.append((p, q))
        for n, oid in enumerate(flush("orders", orders, True)):
            j = start + n
            o = orders[n]
            p, q = lines[n]
            dt = o["date"]
            ref = o["name"]
            inv = f"INV-{oid:06}"
            amt = o["amount"]
            paid = o["paid"]
            link = dict(order_id=oid, date=dt)
            children["items"].append(
                dict(
                    **link,
                    product_id=p["id"],
                    name=p["name"],
                    qty=q,
                    returned=0,
                    price=p["price"],
                    cost=p["cost"],
                    tax_rate=p["tax"],
                    tax=o["tax"],
                    discount=o["discount"],
                    amount=amt,
                    details={"category": p["category"]},
                )
            )
            for status in flow[1:]:
                children["history"].append(dict(**link, name=status, actor=r.user))
            for state, change, held in [("Reserve", 0, q), ("Shipped", -q, 0)]:
                children["movements"].append(
                    dict(
                        date=dt,
                        name=ref,
                        product_id=p["id"],
                        before=p["stock"],
                        change=change,
                        after=p["stock"] + change,
                        reserved=held,
                        reason=state,
                        actor=r.user,
                    )
                )
                p["stock"] += change
                check(p["stock"] >= 0, "Demo stock exhausted")
            children["invoices"].append(
                dict(
                    **link,
                    name=inv,
                    due=after(dt, 14),
                    amount=amt,
                    balance=amt - paid,
                    status="Paid" if paid else "Open",
                )
            )
            children["expected"].append(
                dict(
                    **link,
                    name=ref,
                    gross=amt,
                    amount=amt,
                    refund=0,
                    commission=0,
                    fees=0,
                    deductions=0,
                    details=dict(
                        invoice=inv,
                        customer=o["details"]["customer"],
                        method=o["method"],
                    ),
                )
            )
            for account, value in [
                ("Sales", o["subtotal"]),
                ("COGS", p["cost"] * q),
                ("Tax", o["tax"]),
                ("Discounts", o["discount"]),
                ("Received", paid),
            ]:
                if value:
                    children["ledger"].append(
                        dict(
                            **link,
                            name=ref,
                            account=account,
                            actor=r.user,
                            amount=value,
                        )
                    )
            first = money(amt * Decimal(".4"))
            for i, value in enumerate([first, amt - first]):
                children["payments"].append(
                    dict(
                        **link,
                        name=f"TX-{j}-{i}",
                        amount=value,
                        method=o["method"],
                        status="Received" if paid else "Failed",
                    )
                )
            if paid:
                details = {"transaction": f"TRN-{j}"}
                if j in (1, 2):
                    details.update(transaction="REPEAT", truth="Duplicate")
                if j == 4:
                    details.update(refund="100", truth="Refund Mismatch")
                children["settlements"].append(
                    dict(
                        date=min(day, after(dt, 8 if j % 31 == 0 else 1)),
                        name=f"ST-{j}",
                        source="gateway",
                        reference=ref,
                        amount=paid - (100 if j % 17 == 0 else 0),
                        details=details,
                    )
                )
        for k, rows in children.items():
            flush(k, rows)
    for k, key in [("products", "stock"), ("bins", "qty")]:
        t = tables[k]
        identity = t.c.id if k == "products" else t.c.product_id
        stmt = (
            t.update()
            .where(t.c.company_id == r.cid, identity == bindparam("pid"))
            .values({key: bindparam("units")})
        )
        r.c.execute(stmt, [dict(pid=p["id"], units=p["stock"]) for p in products])
