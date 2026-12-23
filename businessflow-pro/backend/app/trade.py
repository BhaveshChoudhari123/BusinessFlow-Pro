"""Order commands. Values are Decimal until the JSON boundary."""

from datetime import date, timedelta
from decimal import Decimal

from .auth import string
from .db import check, integer, money, uid, when

methods = [
    "Cash",
    "Cash on Delivery",
    "UPI",
    "Bank Transfer",
    "Credit Card",
    "Debit Card",
    "External Payment Gateway",
]
flow = ["Draft", "Pending", "Confirmed", "Processing", "Packed", "Shipped", "Delivered"]
stages = [
    "New",
    "Contacted",
    "Qualified",
    "Proposal Sent",
    "Negotiation",
    "Won",
    "Lost",
]
tasks = ["To Do", "In Progress", "Under Review", "Completed", "Overdue"]
priorities = ["Low", "Medium", "High", "Urgent"]


def choice(v, options):
    check(v in options, "Choose one of " + ", ".join(map(str, options)))
    return v


def after(d, n):
    return (date.fromisoformat(d) + timedelta(days=n)).isoformat()


def active(r, k, i):
    x = r.get(k, i)
    check(x["status"] != "Archived", "Archived record")
    return x


def post(r, name, account, amount, oid=None):
    if amount:
        r.add(
            "ledger",
            name=name,
            order_id=oid,
            actor=r.user,
            account=account,
            amount=money(amount, True),
        )


def move(r, pid, delta, reason, refname, reserve=0, src="Main", dst="Main", transfer=0):
    p = r.get("products", pid)
    stock = p["stock"] + delta
    held = p["reserved"] + reserve
    check(stock >= held >= 0, "Insufficient available stock for " + p["name"], 409)

    def bin_update(label, n):
        b = r.find("bins", product_id=pid, name=label)
        qty = (b["qty"] if b else 0) + n
        check(
            qty >= (held if label == "Main" else 0),
            "Insufficient stock at " + label,
            409,
        )
        if b:
            r.edit("bins", b["id"], qty=qty)
        else:
            r.add("bins", product_id=pid, name=label, qty=qty)

    if transfer:
        check(src != dst, "Select different locations")
        bin_update(src, -transfer)
        bin_update(dst, transfer)
    else:
        bin_update(src if delta < 0 else dst, delta)
    r.edit("products", pid, stock=stock, reserved=held)
    return r.add(
        "movements",
        name=refname,
        product_id=pid,
        before=p["stock"],
        change=delta,
        after=stock,
        reserved=held,
        reason=reason,
        actor=r.user,
        details=dict(
            source=src, destination=dst, transfer=transfer, held_change=reserve
        ),
    )


def adjust(r, d):
    op = choice(
        d["reason"], ["Stock in", "Stock out", "Damage", "Adjustment", "Transfer"]
    )
    p = active(r, "products", d["product_id"])
    q = integer(d["qty"], 0 if op == "Adjustment" else 1)
    delta = {"Transfer": 0, "Stock in": q, "Adjustment": q - p["stock"]}.get(op, -q)
    return move(
        r,
        p["id"],
        delta,
        op,
        string(d.get("name") or op),
        src=string(d.get("source") or "Main"),
        dst=string(d.get("destination") or "Main"),
        transfer=q if op == "Transfer" else 0,
    )


def bill(r, o):
    due = 0 if o["status"] == "Cancelled" else o["amount"] - o["returned"]
    net = o["paid"] - o["refunded"]
    bal = max(0, due - net)
    state = "Paid" if bal == 0 else "Partially Paid" if net else "Pending"
    if o["refunded"]:
        state = "Refunded" if net == 0 else "Partially Refunded"
    r.edit("orders", o["id"], payment_status=state)
    inv = r.find("invoices", order_id=o["id"])
    args = dict(
        amount=due,
        balance=bal,
        status="Void" if o["status"] == "Cancelled" else "Paid" if not bal else "Open",
    )
    if inv:
        return r.edit("invoices", inv["id"], **args)
    return r.add(
        "invoices",
        order_id=o["id"],
        name=f"INV-{o['id']:06}",
        due=after(r.day, 14),
        **args,
    )


def lines(r, d):
    rows = d["items"]
    check(isinstance(rows, list) and 1 <= len(rows) <= 100, "Add 1–100 items")
    seen = set()
    for x in rows:
        p = active(r, "products", x["product_id"])
        check(p["id"] not in seen, "Combine duplicate product quantities")
        seen.add(p["id"])
        yield p, integer(x["qty"]), x


def order(r, d):
    cust = active(r, "customers", d["customer_id"])
    name = string(d.get("name") or "SO-" + uid()[:9].upper())
    items = list(lines(r, d))
    subtotal = sum(q * p["price"] for p, q, _ in items)
    disc = money(d.get("discount", 0))
    ship = money(d.get("shipping", 0))
    check(subtotal > 0 and disc <= subtotal, "Invalid subtotal or discount")
    out = []
    tax = used = base = Decimal(0)
    for p, q, x in items:
        gross = p["price"] * q
        base += gross
        # Allocate the rounded cumulative discount so line totals always tie.
        share = money(disc * base / subtotal) - used
        used += share
        gst = money((gross - share) * p["tax"] / 100)
        tax += gst
        out.append(
            dict(
                name=p["name"],
                product_id=p["id"],
                qty=q,
                returned=0,
                price=p["price"],
                cost=p["cost"],
                tax_rate=p["tax"],
                tax=gst,
                discount=share,
                amount=gross - share + gst,
                details={"category": p["category"]},
            )
        )
    state = choice(d.get("status", "Pending"), ["Draft", "Pending"])
    o = r.add(
        "orders",
        name=name,
        customer_id=cust["id"],
        subtotal=subtotal,
        discount=disc,
        shipping=ship,
        tax=tax,
        amount=money(subtotal - disc + tax + ship),
        paid=0,
        refunded=0,
        returned=0,
        status=state,
        method=choice(d.get("method", "Cash"), methods),
        payment_status="Pending",
        details={
            "customer": cust["name"],
            "tax_mode": choice(
                d.get("tax_mode", "CGST + SGST"), ["CGST + SGST", "IGST"]
            ),
            "creator": r.mid,
        },
    )
    for row in out:
        r.add("items", order_id=o["id"], **row)
        move(r, row["product_id"], 0, "Reserve", name, row["qty"])
    r.add("history", order_id=o["id"], name=state, actor=r.user)
    bill(r, o)
    return o


def expectation(r, d, oid=None):
    name = string(d["name"])
    args = {
        k: money(d.get(k, 0))
        for k in ["gross", "refund", "commission", "fees", "deductions"]
    }
    net = args["gross"] - sum(
        args[k] for k in ["refund", "commission", "fees", "deductions"]
    )
    check(net >= 0, "Negative expected amount")
    details = {
        k: str(d.get(k) or "")[:128]
        for k in ["invoice", "customer", "method", "payment", "transaction"]
    }
    return r.add(
        "expected",
        name=name,
        order_id=oid,
        details=details,
        amount=net,
        date=when(d.get("date") or r.day),
        **args,
    )


def advance(r, i, d):
    o = r.get("orders", i)
    a, b = o["status"], d["status"]
    check(
        a in flow[:-1]
        and (flow[flow.index(a) + 1] == b or (b == "Cancelled" and a != "Shipped")),
        "Invalid order transition",
        409,
    )
    rows = r.all("items", order_id=i)
    if b in ["Shipped", "Cancelled"]:
        for x in rows:
            move(
                r,
                x["product_id"],
                -x["qty"] if b == "Shipped" else 0,
                b,
                o["name"],
                -x["qty"],
            )
    if b == "Delivered":
        for account, amt in [
            ("Sales", o["subtotal"]),
            ("Discounts", o["discount"]),
            ("Shipping", o["shipping"]),
            ("Tax", o["tax"]),
            ("COGS", sum(x["qty"] * x["cost"] for x in rows)),
        ]:
            post(r, o["name"], account, amt, i)
        inv = r.find("invoices", order_id=i)
        expectation(
            r,
            dict(
                name=o["name"],
                gross=o["amount"],
                invoice=inv["name"],
                customer=o["details"]["customer"],
                method=o["method"],
            ),
            i,
        )
    r.add("history", order_id=i, name=b, actor=r.user)
    o = r.edit("orders", i, status=b)
    bill(r, o)
    return o


def returned(r, i, d):
    o = r.get("orders", i)
    x = r.get("items", d["item_id"])
    q = integer(d["qty"])
    condition = choice(d["condition"], ["Resellable", "Damaged"])
    n = x["returned"] + q
    check(
        x["order_id"] == i
        and o["status"] in ["Delivered", "Partially Returned"]
        and n <= x["qty"],
        "Return exceeds delivered quantity",
        409,
    )

    def portion(v):
        return money(v * n / x["qty"]) - money(v * x["returned"] / x["qty"])

    gst = portion(x["tax"])
    net = portion(x["amount"] - x["tax"])
    credit = gst + net
    if condition == "Resellable":
        move(r, x["product_id"], q, "Return received", o["name"])
        post(r, o["name"], "COGS", -x["cost"] * q, i)
    post(r, o["name"], "Returns", net, i)
    post(r, o["name"], "Tax", -gst, i)
    r.edit("items", x["id"], returned=n)
    full = all(t["qty"] == t["returned"] for t in r.all("items", order_id=i))
    state = "Returned" if full else "Partially Returned"
    o = r.edit("orders", i, returned=o["returned"] + credit, status=state)
    r.add("history", order_id=i, name=state, actor=r.user)
    bill(r, o)
    e = r.find("expected", order_id=i)
    check(e["amount"] >= credit, "Review settlement deductions before returning")
    r.edit(
        "expected", e["id"], refund=e["refund"] + credit, amount=e["amount"] - credit
    )
    return r.add(
        "returns",
        name=o["name"],
        order_id=i,
        item_id=x["id"],
        qty=q,
        amount=credit,
        condition=condition,
        status="Accepted",
        details={"tax": str(gst)},
    )


def payment(r, d):
    mode = choice(
        d.get("status", "Received"),
        ["Received", "Refund", "Failed", "Other income", "Supplier payment"],
    )
    value = money(d["amount"])
    check(value > 0, "Enter positive amount")
    name = string(d["name"])
    target = {}
    if mode == "Supplier payment":
        p = r.get("purchases", d["purchase_id"])
        check(value <= p["received"] - p["paid"], "Exceeds payable")
        target = {"purchase_id": p["id"]}
        r.edit("purchases", p["id"], paid=p["paid"] + value)
    elif mode != "Other income":
        o = r.get("orders", d["order_id"])
        i = o["id"]
        target = {"order_id": i}
        if mode == "Received":
            check(
                o["status"] != "Cancelled"
                and value <= o["amount"] - o["returned"] - o["paid"] + o["refunded"],
                "Exceeds balance",
            )
            o = r.edit("orders", i, paid=o["paid"] + value)
        elif mode == "Refund":
            due = 0 if o["status"] == "Cancelled" else o["amount"] - o["returned"]
            check(value <= o["paid"] - o["refunded"] - due, "Exceeds refundable credit")
            o = r.edit("orders", i, refunded=o["refunded"] + value)
        if mode != "Failed":
            bill(r, o)
        elif o["paid"] == 0:
            r.edit("orders", i, payment_status="Failed")
    if mode != "Failed":
        post(r, name, mode, value, target.get("order_id"))
    return r.add(
        "payments",
        name=name,
        amount=value,
        method=choice(d.get("method", "Cash"), methods),
        status=mode,
        **target,
    )


def purchase(r, d):
    sup = active(r, "suppliers", d["supplier_id"])
    rows = [
        dict(
            product_id=p["id"],
            name=p["name"],
            qty=q,
            cost=money(x.get("cost") or p["cost"]),
            received=0,
        )
        for p, q, x in lines(r, d)
    ]
    p = r.add(
        "purchases",
        name=string(d.get("name") or "PO-" + uid()[:8].upper()),
        supplier_id=sup["id"],
        status="Draft",
        amount=money(sum(x["cost"] * x["qty"] for x in rows)),
        paid=0,
        received=0,
        due=when(d["due"]),
        details={"supplier": sup["name"], "invoice": str(d.get("invoice", ""))[:80]},
    )
    for x in rows:
        r.add("purchase_items", purchase_id=p["id"], **x)
    return p


def receive(r, i, d):
    p = r.get("purchases", i)
    a = p["status"]
    if d.get("status"):
        b = d["status"]
        check(
            a in ["Draft", "Submitted", "Approved"]
            and (
                b == "Cancelled"
                or (a, b) in [("Draft", "Submitted"), ("Submitted", "Approved")]
            ),
            "Invalid purchase transition",
        )
        return r.edit("purchases", i, status=b)
    check(a in ["Approved", "Partially Received"], "Approve purchase first")
    x = r.get("purchase_items", d["item_id"])
    q = integer(d["qty"])
    check(x["purchase_id"] == i and x["received"] + q <= x["qty"], "Excess receipt")
    r.edit("purchase_items", x["id"], received=x["received"] + q)
    move(r, x["product_id"], q, "Goods received", p["name"])
    value = x["cost"] * q
    r.add(
        "receipts", purchase_id=i, item_id=x["id"], name=p["name"], qty=q, amount=value
    )
    full = all(
        x["qty"] == x["received"] for x in r.all("purchase_items", purchase_id=i)
    )
    return r.edit(
        "purchases",
        i,
        status="Received" if full else "Partially Received",
        received=p["received"] + value,
        details={**p["details"], "last_receipt": r.day},
    )
