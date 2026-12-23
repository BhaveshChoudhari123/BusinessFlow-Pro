"""Synthetic demonstration data only. Run explicitly in development."""

import os
import pathlib
import random
import secrets
import sys
from decimal import Decimal

from sqlalchemy import select

from .auth import ph, roles, tenant
from .db import (
    Repo,
    check,
    companies,
    insert,
    members,
    money,
    one,
    prod,
    transaction,
    users,
)
from .recon import settle
from .records import categories, command, save
from .trade import (
    adjust,
    advance,
    after,
    flow,
    methods,
    order,
    payment,
    priorities,
    purchase,
    tasks,
)


def seed(size="small"):
    check(
        not prod and os.getenv("APP_ENV", "development") == "development",
        "Demo mode disabled",
    )
    sizes = {
        "small": (45, 16, 5, 145, 26, 4),
        "large": (2000, 500, 50, 10000, 2000, 20),
        "benchmark": (3000, 500, 70, 20000, 2500, 20),
    }
    nc, np, ns, no, ne, nu = sizes[size]
    rng = random.Random(29)
    names = ["Orbit Supply Company", "Nova Electronics", "Sunrise Retail"]
    path = pathlib.Path(os.getenv("DEMO_PATH", "demo-access.txt"))
    with transaction() as c:
        if one(c, select(companies).where(companies.c.demo == True)):
            print("Demo already present. Existing credentials unchanged.")
            return
        check(not path.exists(), "Move previous demo access file first")
        rows = []
        creds = []
        for j in range(nu):
            email = (
                roles[j].lower() if j < 4 else "member" + str(j)
            ) + "@flow.example.org"
            pwd = secrets.token_urlsafe(15)
            rows.append(
                insert(
                    c,
                    users,
                    name=["Aarav Shah", "Meera Nair", "Kabir Rao", "Riya Joshi"][j % 4]
                    + (" " + str(j) if j >= 4 else ""),
                    email=email,
                    password_hash=ph.hash(pwd),
                    verified=True,
                )
            )
            creds.append(email + "  " + pwd)
        for index, name in enumerate(names):
            cid = tenant(c, rows[0]["id"], name, True)
            for j, u in enumerate(rows[1:], 1):
                insert(
                    c, members, user_id=u["id"], company_id=cid, role=roles[min(3, j)]
                )
            team = Repo(c, cid, rows[0]["id"]).roster()
            team.sort(key=lambda x: x["id"])
            r = Repo(c, cid, rows[0]["id"], mid=team[0]["id"])
            day = r.day
            r.day = after(day, -365)
            suppliers = [
                save(
                    r,
                    "suppliers",
                    dict(
                        name=["Kaveri", "Sahyadri", "Northstar", "Indigo", "Cedar"][
                            j % 5
                        ]
                        + " Wholesale "
                        + str(j + 1),
                        contact="Vijay",
                        lead_days=5,
                    ),
                )
                for j in range(ns if not index else 3)
            ]
            products = []
            for j in range(np if not index else 6):
                label, cat = [
                    ("USB-C Hub", "Accessories"),
                    ("Air Keyboard", "Peripherals"),
                    ("Travel Adapter", "Accessories"),
                    ("Studio Headset", "Audio"),
                    ("Office Monitor", "Displays"),
                    ("Mini Speaker", "Audio"),
                    ("Web Camera", "Peripherals"),
                    ("Smart Cable", "Accessories"),
                ][j % 8]
                cost = rng.randrange(3, 28) * 100
                products.append(
                    save(
                        r,
                        "products",
                        dict(
                            name=label + " " + str(j // 8 + 1),
                            sku=f"BF-{j + 100}",
                            category=cat,
                            cost=cost,
                            price=money(cost * Decimal("1.8")),
                            tax=18,
                            stock=40 if size == "small" else 350,
                            reorder=8,
                            supplier_id=rng.choice(suppliers)["id"],
                            lead_days=6,
                        ),
                    )
                )
            customers = []
            for j in range(nc if not index else 15):
                r.day = after(day, -rng.randrange(0, 365))
                customers.append(
                    save(
                        r,
                        "customers",
                        dict(
                            name=rng.choice(
                                [
                                    "Reva",
                                    "Om",
                                    "Kayra",
                                    "Veda",
                                    "Nila",
                                    "Mira",
                                    "Asha",
                                    "Vikram",
                                    "Dev",
                                    "Arjun",
                                ]
                            )
                            + " "
                            + rng.choice(
                                [
                                    "Shah",
                                    "Patil",
                                    "Nair",
                                    "Rao",
                                    "Joshi",
                                    "Menon",
                                    "Jain",
                                ]
                            )
                            + " "
                            + str(j + 1),
                            city=rng.choice(
                                ["Pune", "Mumbai", "Nashik", "Indore", "Surat"]
                            ),
                            email=f"client{j}@example.org",
                            owner=team[j % 4]["id"],
                        ),
                    )
                )
            bulk = not index and size != "small"
            if bulk:
                from .bulk import history

                history(r, day, customers, products, no, rng)
            for j in range(0 if bulk else no if not index else 12):
                r.day = after(day, -int((1 - j / (no if not index else 12)) ** 2 * 363))
                p = products[j % len(products)]
                cust = next(
                    (
                        x
                        for x in customers[j % len(customers) :] + customers
                        if x["date"] <= r.day
                    ),
                    customers[0],
                )
                if cust["date"] > r.day:
                    r.edit("customers", cust["id"], date=r.day)
                    cust["date"] = r.day
                o = order(
                    r,
                    dict(
                        name=f"SO-{10001 + j}",
                        method=methods[j % 5],
                        customer_id=cust["id"],
                        items=[{"product_id": p["id"], "qty": rng.randint(1, 2)}],
                        discount=50 if j % 5 == 0 else 0,
                    ),
                )
                oid = o["id"]
                if size != "small" and (j % 31 == 30 or j % 9 == 0):
                    for z in range(2):
                        payment(
                            r,
                            dict(
                                name=f"FAIL-{j}-{z}",
                                status="Failed",
                                order_id=oid,
                                amount=o["amount"],
                                method=o["method"],
                            ),
                        )
                if j % 31 == 30:
                    advance(r, oid, {"status": "Cancelled"})
                    continue
                for state in flow[2:]:
                    if j % 16 == 13 and state == "Packed":
                        break
                    if j % 16 == 14 and state == "Delivered":
                        break
                    o = advance(r, oid, {"status": state})
                if j % 9 != 0:
                    half = money(o["amount"] / 2)
                    for z, val in enumerate(
                        [half, o["amount"] - half]
                        if j % 19 == 0 or size != "small"
                        else [o["amount"]]
                    ):
                        payment(
                            r,
                            dict(
                                name=f"TX-{10001 + j}-{z}",
                                order_id=oid,
                                amount=val,
                                method=o["method"],
                            ),
                        )
                if o["status"] == "Delivered" and j % 9:
                    net = o["amount"] - (350 if j % 11 == 0 else 0)
                    s = settle(
                        r,
                        dict(
                            name="ST-" + str(j),
                            reference=o["name"],
                            amount=net,
                            source="gateway",
                            transaction="REPEAT" if j in [1, 2] else "TR-" + str(j),
                            refund=100 if j == 4 else 0,
                            date=min(day, after(r.day, 9 if j % 23 == 0 else 1)),
                        ),
                    )
                    if j in [1, 2, 4]:
                        r.edit(
                            "settlements",
                            s["id"],
                            details={
                                **s["details"],
                                "truth": "Duplicate" if j < 4 else "Refund Mismatch",
                            },
                        )
            for j in range(ne if not index else 6):
                r.day = after(day, -rng.randrange(0, 120 if size == "small" else 365))
                x = save(
                    r,
                    "expenses",
                    dict(
                        name=categories[j % 8] + " · " + str(j + 1),
                        category=categories[j % 8],
                        amount=rng.randint(8, 65) * 100,
                    ),
                )
                command(r, "expenses", x["id"], "approve", {})
            r.day = day
            for p in products[:3]:
                adjust(
                    r,
                    dict(
                        product_id=p["id"],
                        qty=r.get("products", p["id"])["reserved"] + 2,
                        reason="Adjustment",
                        name="Cycle count",
                    ),
                )
            for j, s in enumerate(
                [
                    "New",
                    "Contacted",
                    "Qualified",
                    "Proposal Sent",
                    "Negotiation",
                    "Won",
                    "Lost",
                ]
            ):
                save(
                    r,
                    "leads",
                    dict(
                        name=[
                            "Vista Works",
                            "Saffron Labs",
                            "River Retail",
                            "Studio Pune",
                            "Skyline Trading",
                            "Lotus Mart",
                            "Zenith Tech",
                        ][j],
                        source="Referral",
                        amount=5000 + j * 1300,
                        status=s,
                        due=after(day, j - 1),
                        priority=priorities[j % 4],
                    ),
                )
            for j, title in enumerate(
                [
                    "Confirm warehouse count",
                    "Review supplier quote",
                    "Call customer about dispatch",
                    "Check courier receipts",
                    "Plan next purchase",
                ]
            ):
                save(
                    r,
                    "tasks",
                    dict(
                        name=title,
                        owner=team[3 if j == 2 else 0]["id"],
                        status=tasks[j],
                        priority=priorities[j % 4],
                        due=after(day, j - 1),
                    ),
                )
            save(r, "departments", {"name": "Operations"})
            for member in team:
                save(
                    r,
                    "employees",
                    dict(
                        name=member["name"],
                        email=member["email"],
                        member_id=member["id"],
                        department="Operations",
                    ),
                )
            purchase(
                r,
                dict(
                    supplier_id=suppliers[0]["id"],
                    due=after(day, 5),
                    items=[dict(product_id=products[0]["id"], qty=25)],
                ),
            )
            r.audit("Synthetic dataset created", size)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x") as f:
            path.chmod(0o600)
            f.write("\n".join(creds) + "\n")
    print("Demo access saved privately to", path)


if __name__ == "__main__":
    seed(sys.argv[1] if len(sys.argv) > 1 else "small")
