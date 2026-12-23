from fastapi import HTTPException

from .auth import address, string
from .db import check, clean, integer, money, when
from .trade import (
    active,
    adjust,
    advance,
    choice,
    expectation,
    methods,
    move,
    order,
    payment,
    priorities,
    purchase,
    receive,
    returned,
    stages,
    tasks,
)

operational = "customers leads tasks orders products suppliers purchases employees departments movements".split()
financial = "payments invoices expenses expected settlements cases ledger reviews allocations recoveries imports".split()
readable = {
    "Admin": operational + financial + ["keys", "events", "audit"],
    "Manager": operational + ["invoices", "expenses", "imports", "ledger"],
    "Accountant": financial
    + ["customers", "orders", "products", "purchases", "suppliers"],
    "Employee": ["orders", "products", "customers", "tasks"],
}
writeable = {
    "Admin": operational + financial,
    "Manager": operational,
    "Accountant": financial,
    "Employee": ["customers", "orders", "tasks"],
}
fields = {
    "customers": "company email phone billing shipping city state country postal type tags notes",
    "suppliers": "email phone address contact notes lead_days",
    "employees": "email phone department designation",
    "departments": "description",
    "products": "barcode description location lead_days",
    "leads": "email phone priority source notes",
    "tasks": "priority description",
    "expenses": "description recurring class",
}
categories = [
    "Rent",
    "Salaries",
    "Electricity",
    "Marketing",
    "Transportation",
    "Internet",
    "Maintenance",
    "Purchase expenses",
    "Software subscriptions",
    "Other expenses",
    "Income taxes",
]


def permit(r, k, write=False):
    check(k in (writeable if write else readable)[r.role], "Access denied", 403)


def visible(r, k, x):
    if k == "imports" and r.role == "Manager":
        return x["source"] in operational
    if r.role != "Employee":
        return True
    if k in ("tasks", "customers"):
        return x["owner"] == r.mid
    if k == "orders":
        return x["details"].get("creator") == r.mid
    return True


def guard(r, k, i, write=False):
    permit(r, k, write)
    x = r.get(k, i)
    check(visible(r, k, x), "Record not found", 404)
    return x


def public(r, k, x):
    x = dict(x)
    for f in ["digest", "content", "company_id", "fingerprint", "storage_key"]:
        x.pop(f, None)
    if r.role == "Employee":
        for f in ["cost", "paid", "refunded", "payment_status", "supplier_id"]:
            x.pop(f, None)
        if k == "products":
            x["details"] = {}
    return clean(x)


def owner(r, d, required=False):
    mid = d.get("owner") or (r.mid if required else None)
    if mid:
        m = r.get("memberships", mid)
        check(m["role"] != "Removed", "Inactive member")
        return m["id"]


def save(r, k, d, i=None):
    permit(r, k, True)
    old = guard(r, k, i, True) if i else {}
    if i:
        check(k in fields and old["status"] != "Archived", "Cannot edit record")
        d = {**old, **old["details"], **d}
    if k == "orders":
        guard(r, "customers", d["customer_id"])
        if r.role == "Employee":
            check(money(d.get("discount", 0)) == 0, "Discount requires manager", 403)
        return order(r, d)
    if k == "purchases":
        return purchase(r, d)
    if k == "movements":
        return adjust(r, d)
    if k == "payments":
        return payment(r, d)
    if k == "expected":
        return expectation(r, d)
    if k == "settlements":
        from .recon import settle

        return settle(r, d)
    check(k in fields, "Unsupported operation")
    details = {f: str(d.get(f) or "").strip()[:2500] for f in fields[k].split()}
    if details.get("email"):
        details["email"] = address(details["email"])
    args = dict(name=string(d["name"]), details=details)
    if k in ["customers", "tasks", "leads"]:
        args["owner"] = owner(r, d, True) if r.role != "Employee" else r.mid
    if k == "customers":
        args["status"] = choice(d.get("status", "Active"), ["Active", "Inactive"])
    if k == "employees":
        args["member_id"] = owner(r, {"owner": d.get("member_id")})
    if k in ["tasks", "leads"]:
        details["priority"] = choice(d.get("priority") or "Medium", priorities)
        args["status"] = choice(
            d.get("status") or ("New" if k == "leads" else "To Do"),
            stages if k == "leads" else tasks,
        )
        args["due"] = when(d["due"]) if d.get("due") or k == "tasks" else None
        if k == "leads":
            args["amount"] = money(d.get("amount") or 0)
        if k == "tasks" and r.role == "Employee":
            check(i, "Only managers assign tasks", 403)
            args = dict(status=args["status"])
    if k == "products":
        sid = d.get("supplier_id")
        args.update(
            sku=string(d["sku"]),
            category=string(d["category"]),
            price=money(d["price"]),
            cost=money(d["cost"]),
            tax=money(d.get("tax", 0)),
            reorder=integer(d.get("reorder", 5), 0),
            supplier_id=active(r, "suppliers", sid)["id"] if sid else None,
        )
        check(args["tax"] <= 100, "Invalid tax rate")
        if details.get("lead_days"):
            integer(details["lead_days"], 0)
        if not i:
            args.update(stock=0, reserved=0)
    if k == "expenses":
        check(not old or old["status"] == "Draft", "Approved expenses are immutable")
        args.update(
            amount=money(d["amount"]),
            category=choice(d["category"], categories),
            method=choice(d.get("method", "Cash"), methods),
            date=when(d.get("date") or r.day),
            status="Draft",
        )
        check(args["amount"] > 0, "Enter a positive amount")
        details["recurring"] = choice(
            details["recurring"] or "None", ["None", "Monthly", "Weekly"]
        )
    x = r.edit(k, i, **args) if i else r.add(k, **args)
    if k == "products" and not i:
        move(r, x["id"], integer(d.get("stock", 0), 0), "Opening balance", args["sku"])
        x = r.get(k, x["id"])
    return x


def command(r, k, i, act, d):
    x = guard(r, k, i, True)
    check(
        r.role != "Employee"
        or (k == "tasks" and act in ["stage", "note"])
        or (k == "customers" and act == "note"),
        "Access denied",
        403,
    )
    if act == "note":
        return r.add(
            "notes", entity=k, record_id=i, author=r.user, name=string(d["name"], 2500)
        )
    if act == "archive" and k in [
        "customers",
        "products",
        "suppliers",
        "employees",
        "departments",
        "leads",
        "tasks",
    ]:
        check(not x.get("reserved"), "Reserved stock remains")
        return r.edit(k, i, status="Archived")
    if act == "stage" and k in ["leads", "tasks"]:
        return save(r, k, {"status": d["status"]}, i)
    if k == "leads" and act == "convert":
        check(not x["customer_id"], "Already converted", 409)
        c = save(r, "customers", dict(**x["details"], name=x["name"], owner=x["owner"]))
        return r.edit(k, i, customer_id=c["id"], status="Won")
    if k == "orders":
        if act == "stage":
            return advance(r, i, d)
        if act == "return":
            return returned(r, i, d)
    if k == "purchases" and act in ["stage", "receive"]:
        return receive(r, i, d)
    if k == "expenses" and act == "approve":
        check(x["status"] == "Draft", "Already approved", 409)
        account = {
            "Other expenses": "Other expenses",
            "Income taxes": "Income taxes",
        }.get(x["category"], "Expenses")
        r.add(
            "ledger",
            name=x["name"],
            account=account,
            amount=x["amount"],
            actor=r.user,
            date=x["date"],
        )
        return r.edit(k, i, status="Approved")
    if k == "expected" and act == "terms":
        args = {
            f: money(d.get(f, x[f]))
            for f in ["commission", "fees", "deductions", "refund"]
        }
        check(
            not x["order_id"] or args["refund"] == x["refund"],
            "Use the order return workflow",
        )
        return r.edit(k, i, amount=money(x["gross"] - sum(args.values())), **args)
    raise HTTPException(422, "Invalid operation")
