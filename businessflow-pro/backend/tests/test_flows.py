import csv
import hashlib
import hmac
import io
import secrets
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from openpyxl import load_workbook
from pypdf import PdfReader
from sqlalchemy import func, select

from app.db import mail, money, now, sessions, transaction, uid
from app.exchange import download, reports
from app.main import app
from app.trade import flow

P = "/api/v1/"


def client():
    return TestClient(app, headers={"x-flow": "1"})


def post(c, path, expected_code=200, **kw):
    res = c.post(P + path, json=kw)
    assert res.status_code == expected_code, (path, res.text[:300])
    return res.json()


def add(c, path, **kw):
    return post(c, path, 201, **kw)


def get(c, path, code=200):
    res = c.get(P + path)
    assert res.status_code == code, (path, res.text[:200])
    return res.json()


def new():
    c = client()
    c.mail = uid() + "@example.org"
    c.pwd = secrets.token_urlsafe(20)
    post(
        c,
        "auth/register",
        name="QA",
        company="Synthetic tests",
        password=c.pwd,
        email=c.mail,
    )
    c.me = get(c, "auth/me")
    return c


@pytest.fixture
def c():
    return new()


def token(c, kind):
    with transaction(False) as db:
        body = db.scalar(
            select(mail.c.body)
            .where(mail.c.recipient == c.mail, mail.c.subject.like("%" + kind))
            .order_by(mail.c.id.desc())
        )
        return body.split("=")[-1]


def member(c, role):
    e = client()
    e.mail = uid() + "@example.org"
    if not get(c, "auth/me")["user"]["verified"]:
        post(c, "auth/verify", token=token(c, "verify"))
    post(c, "account/invite", email=e.mail, role=role)
    post(
        e,
        "auth/invite",
        name="Team",
        token=token(e, "invite"),
        password=secrets.token_urlsafe(20),
    )
    return e


def product(c, n=10):
    return add(
        c,
        "products",
        name="Lamp",
        sku=uid(),
        category="Home",
        cost="40",
        price="100",
        tax=10,
        stock=n,
    )


def setup(c, n=10):
    p = product(c, n)
    u = add(c, "customers", name="Example", email="buyer@example.org")
    return (
        p,
        u,
        dict(
            customer_id=u["id"],
            items=[dict(product_id=p["id"], qty=2)],
            discount=20,
            shipping=12,
        ),
    )


def deliver(c, i):
    for s in flow[2:]:
        post(c, f"orders/{i}/stage", status=s)


def record(c, k, x):
    return get(c, k + "/" + str(x["id"]))["record"]


def summary(c):
    return get(c, "dashboard?start=" + c.me["day"] + "&end=" + c.me["day"])["current"]


def sale(c):
    p, u, d = setup(c)
    o = add(c, "orders", **d)
    deliver(c, o["id"])
    return p, o


def test_registration_session_logout(c):
    assert summary(c)["orders"] == 0
    post(c, "account/logout")
    get(c, "auth/me", 401)
    post(c, "auth/login", email=c.mail, password=c.pwd)
    assert get(c, "auth/me")["company"]["name"] == "Synthetic tests"


def test_auth_expiry(c):
    with transaction() as db:
        db.execute(
            sessions.update()
            .where(sessions.c.user_id == c.me["user"]["id"])
            .values(expires=now() - timedelta(days=1))
        )
    get(c, "auth/me", 401)


def test_reset_used_once(c):
    post(c, "auth/forgot", email=c.mail)
    t = token(c, "reset")
    pwd = secrets.token_urlsafe(16)
    post(c, "auth/reset", token=t, password=pwd)
    get(c, "auth/me", 401)
    post(c, "auth/reset", 400, token=t, password=pwd)
    post(c, "auth/login", 401, email=c.mail, password=c.pwd)
    post(c, "auth/login", email=c.mail, password=pwd)


def test_change_password(c):
    post(c, "account/password", current=c.pwd, password=secrets.token_urlsafe(18))
    get(c, "auth/me", 401)


def test_bad_password_logged(c):
    post(c, "auth/login", 401, email=c.mail, password="Invalid")
    assert get(c, "audit")["rows"][0]["name"] == "Failed login"


def test_csrf(c):
    assert TestClient(app).post(P + "auth/register", json={}).status_code == 403


def test_injection_literal(c):
    add(c, "customers", name="O'Neil")
    assert get(c, "customers?q=%27%20OR%201%3D1")["total"] == 0


def test_isolation(c):
    p = product(c)
    other = new()
    get(other, "products/" + str(p["id"]), 404)
    post(other, "account/switch", 403, id=c.me["company"]["id"])
    post(other, "movements", 404, product_id=p["id"], reason="Stock in", qty=1)
    assert not get(other, "products")["rows"]


def test_switch_and_return(c):
    p = product(c)
    post(c, "account/company", company="Another")
    assert get(c, "products")["total"] == 0
    post(c, "account/switch", id=c.me["company"]["id"])
    assert record(c, "products", p)["sku"] == p["sku"]


@pytest.mark.parametrize(
    "role,path",
    [
        (role, path)
        for role, paths in [
            (
                "Employee",
                [
                    "ledger",
                    "payments",
                    "expenses",
                    "audit",
                    "anomalies",
                    "reconciliation",
                    "reports/inventory.pdf",
                    "invoices",
                    "expected",
                    "team",
                    "integrations",
                    "forecasting",
                ],
            ),
            ("Manager", ["payments", "audit", "keys", "reconciliation", "team"]),
            ("Accountant", ["tasks", "employees", "team", "audit"]),
        ]
        for path in paths
    ],
)
def test_denied(c, role, path):
    get(member(c, role), path, 403)


def test_employee_owner(c):
    e = member(c, "Employee")
    p, u, d = setup(c)
    assert "cost" not in get(e, "products")["rows"][0]
    get(e, "customers/" + str(u["id"]), 404)
    u = add(e, "customers", name="Owned")
    d.update(customer_id=u["id"], discount=0)
    o = add(e, "orders", **d)
    assert (
        "paid" not in o and "cost" not in get(e, "orders/" + str(o["id"]))["items"][0]
    )
    post(e, "orders/" + str(o["id"]) + "/stage", 403, status="Confirmed")
    assert (
        "profit" not in get(e, "dashboard?start=2026-01-01&end=2026-12-31")["current"]
    )
    post(e, "assistant", 403, question="Show profit", thread="a")


def test_demotion(c):
    e = member(c, "Manager")
    post(c, "account/role", id=get(e, "auth/me")["mid"], role="Employee")
    get(e, "auth/me", 401)


def test_api_scope(c):
    key = post(c, "integrations/keys", name="Stock", scope="products")["key"]
    external = client()
    external.headers.update({"x-api-key": key})
    get(external, "products")
    get(external, "customers", 403)
    post(external, "products", 403, name="blocked")
    post(c, "integrations/keys", id=get(c, "keys")["rows"][0]["id"])
    get(external, "products", 401)


def test_signed_hook(c, monkeypatch):
    key = uid()
    monkeypatch.setenv("WEBHOOK_SECRET", key)
    monkeypatch.setenv("WEBHOOK_COMPANY", str(c.me["company"]["id"]))
    raw = b'{"id":"123","type":"notice"}'
    assert c.post(P + "webhooks", content=raw).status_code == 403
    for _ in range(2):
        assert (
            c.post(
                P + "webhooks",
                content=raw,
                headers={
                    "x-signature": hmac.new(
                        key.encode(), raw, hashlib.sha256
                    ).hexdigest()
                },
            ).status_code
            == 200
        )
    assert get(c, "events")["total"] == 1


def test_customer_update_archive(c):
    x = add(c, "customers", name="Example")
    path = "customers/" + str(x["id"])
    assert c.patch(P + path, json={"name": "Revised"}).json()["name"] == "Revised"
    post(c, path + "/archive")
    assert get(c, "customers")["total"] == 0


def test_conversion_once(c):
    l = add(c, "leads", name="New buyer")
    url = "leads/" + str(l["id"]) + "/convert"
    post(c, url)
    post(c, url, 409)
    assert get(c, "customers")["total"] == 1


def test_tasks(c):
    e = member(c, "Employee")
    t = add(c, "tasks", owner=get(e, "auth/me")["mid"], name="Check", due=c.me["day"])
    post(e, f"tasks/{t['id']}/stage", status="Completed")
    assert record(c, "tasks", t)["status"] == "Completed"


def test_purchase_partial(c):
    p = product(c)
    s = add(c, "suppliers", name="S")
    po = add(
        c,
        "purchases",
        supplier_id=s["id"],
        due=c.me["day"],
        items=[dict(product_id=p["id"], qty=4)],
    )
    path = "purchases/" + str(po["id"])
    for state in ["Submitted", "Approved"]:
        post(c, path + "/stage", status=state)
    row = get(c, path)["purchase_items"][0]
    post(c, path + "/receive", item_id=row["id"], qty=3)
    post(c, path + "/receive", 422, item_id=row["id"], qty=2)
    assert record(c, "products", p)["stock"] == 13
    add(
        c,
        "payments",
        name="Paid",
        status="Supplier payment",
        purchase_id=po["id"],
        amount=40,
    )
    assert money(summary(c)["payable"]) == 80
    assert money(summary(c)["profit"]) == 0


@pytest.mark.parametrize(
    "op,qty,stock",
    [
        ("Stock in", 2, 12),
        ("Stock out", 4, 6),
        ("Damage", 1, 9),
        ("Adjustment", 3, 3),
        ("Transfer", 2, 10),
    ],
)
def test_ledger(c, op, qty, stock):
    p = product(c)
    x = add(
        c,
        "movements",
        reason=op,
        qty=qty,
        product_id=p["id"],
        destination="Annex" if op == "Transfer" else "Main",
    )
    assert (
        x["before"] == 10
        and x["after"] == stock
        and record(c, "products", p)["stock"] == stock
    )


def test_multi_order(c):
    p, u, d = setup(c)
    other = product(c)
    d["items"].append({"product_id": other["id"], "qty": 1})
    o = add(c, "orders", **d)
    assert money(o["amount"]) == 320 and record(c, "products", p)["reserved"] == 2
    assert len(get(c, "orders/" + str(o["id"]))["items"]) == 2


def test_cancel_release(c):
    p, u, d = setup(c)
    o = add(c, "orders", **d)
    path = "orders/" + str(o["id"]) + "/stage"
    post(c, path, 409, status="Delivered")
    post(c, path, status="Cancelled")
    assert record(c, "products", p)["reserved"] == 0
    post(c, path, 409, status="Cancelled")
    assert get(c, "invoices")["rows"][0]["status"] == "Void"


def test_failed_rollback(c):
    p, u, d = setup(c)
    other = product(c, 0)
    d["items"].append(dict(product_id=other["id"], qty=1))
    post(c, "orders", 409, **d)
    assert record(c, "products", p)["reserved"] == 0 and not get(c, "orders")["rows"]


def test_simultaneous(c):
    p, u, d = setup(c, 2)

    def send(n):
        with client() as worker:
            worker.cookies.update(c.cookies)
            return worker.post(P + "orders", json=d).status_code

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(send, range(2))) == [201, 409]
    assert record(c, "products", p)["reserved"] == 2


def test_idempotency(c):
    p, u, d = setup(c)
    ids = [
        c.post(P + "orders", json=d, headers={"Idempotency-Key": "unique"}).json()["id"]
        for _ in range(2)
    ]
    assert len(set(ids)) == 1 and get(c, "orders")["total"] == 1


def test_delivery_and_margin(c):
    p, o = sale(c)
    assert money(o["amount"]) == 210
    assert money(summary(c)["profit"]) == 112
    assert (
        money(summary(c)["pending"]) == 210 and record(c, "products", p)["stock"] == 8
    )
    pay = add(c, "payments", order_id=o["id"], name="TR", amount=210)
    assert money(summary(c)["cash_flow"]) == 210 and money(summary(c)["profit"]) == 112
    post(c, "payments", 422, order_id=o["id"], name="TR2", amount=1)
    assert c.get(
        P + "documents/invoices/" + str(get(c, "invoices")["rows"][0]["id"])
    ).content.startswith(b"%PDF")


def test_snapshot_cost(c):
    p, u, d = setup(c)
    o = add(c, "orders", **d)
    assert (
        c.patch(
            P + "products/" + str(p["id"]), json={"price": 999, "cost": 888}
        ).status_code
        == 200
    )
    deliver(c, o["id"])
    assert money(summary(c)["profit"]) == 112


@pytest.mark.parametrize(
    "condition,stock,profit", [("Damaged", 8, 22), ("Resellable", 9, 62)]
)
def test_partial_refund(c, condition, stock, profit):
    p, o = sale(c)
    path = "orders/" + str(o["id"])
    i = get(c, path)["items"][0]
    add(c, "payments", name="A", order_id=o["id"], amount=210)
    post(c, path + "/return", item_id=i["id"], condition=condition, qty=1)
    post(c, path + "/return", 409, item_id=i["id"], condition=condition, qty=2)
    assert record(c, "products", p)["stock"] == stock
    assert money(summary(c)["profit"]) == profit
    add(c, "payments", name="B", status="Refund", order_id=o["id"], amount=99)
    post(c, "payments", 422, name="C", status="Refund", order_id=o["id"], amount=1)
    assert money(summary(c)["cash_flow"]) == 111


def test_expense_approval(c):
    x = add(c, "expenses", name="Lease", amount=1500, category="Rent")
    assert money(summary(c)["profit"]) == 0
    post(c, f"expenses/{x['id']}/approve")
    post(c, f"expenses/{x['id']}/approve", 409)
    assert Decimal(summary(c)["profit"]) == -1500


def test_risk_example(c):
    add(c, "expected", name="A", gross=1010000, commission=10000)
    add(c, "settlements", name="Bank", amount=920000, reference="A")
    x = get(c, "reconciliation")
    assert money(x["totals"]["risk"]) == 80000 and not x["totals"]["loss"]
    post(
        c,
        "discrepancies",
        key=x["rows"][0]["key"],
        status="Investigating",
        recovery=10000,
        loss=5000,
    )
    assert money(get(c, "reconciliation")["totals"]["risk"]) == 65000


@pytest.mark.parametrize(
    "amt,attrs,reason",
    [
        (99, {}, "Short Payment"),
        (110, {}, "Overpayment"),
        (100, {}, "Matched"),
        (100, {"commission": 7}, "Commission Mismatch"),
        (100, {"refund": 5}, "Refund Mismatch"),
        (100, {"fees": 10}, "Unauthorized deductions"),
        (100, {"date": "2025-02-22"}, "Delayed settlement"),
    ],
)
def test_reasons(c, amt, attrs, reason):
    add(c, "expected", name="SO", gross=100, date="2025-02-01")
    add(
        c,
        "settlements",
        name="ST",
        amount=amt,
        reference="SO",
        **{"date": "2025-02-01", **attrs},
    )
    assert get(c, "reconciliation")["rows"][0]["reason"] == reason


def test_missing_cod(c):
    add(
        c,
        "expected",
        name="SO",
        gross=600,
        date="2020-01-01",
        method="Cash on Delivery",
    )
    assert get(c, "reconciliation")["rows"][0]["reason"] == "Missing COD"


def test_partial_settlements(c):
    add(c, "expected", name="SO", gross=100)
    for x in [40, 60]:
        add(c, "settlements", name=str(x), amount=x, reference="SO")
    assert get(c, "reconciliation")["rows"][0]["reason"] == "Matched"


def test_many_to_one(c):
    es = [add(c, "expected", name=uid(), gross=v) for v in [20, 80]]
    s = add(c, "settlements", name="Batch", reference="bank", amount=100)
    post(
        c,
        "reconciliation/allocate",
        settlement_id=s["id"],
        items=[{"expected_id": x["id"], "amount": x["amount"]} for x in es],
    )
    assert get(c, "reconciliation")["totals"]["open"] == 0


def test_duplicate_anomaly(c):
    for i in range(2):
        add(
            c,
            "settlements",
            name=uid(),
            reference="none",
            amount=100,
            transaction="Dup",
        )
    assert get(c, "anomalies")[0]["reason"] == "Duplicate"


def test_new_forecast(c):
    product(c)
    x = get(c, "forecasting?days=90")[0]
    assert (
        x["confidence"] == "Limited history" and x["scores"] == {} and x["demand"] == 0
    )


def test_fallback(c, monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "ollama")
    monkeypatch.delenv("OLLAMA_BASE_URL", raising=False)
    x = post(c, "assistant", question="Revenue?", thread="demo")
    assert (
        "unavailable" in x["details"]["note"]
        and x["details"]["rows"][0]["metric"] == "revenue"
    )


def test_import(c):
    p, o = sale(c)
    raw = f"order_id,name,amount\n{o['id']},TX,100\n{o['id']},bad,-20\n".encode()

    def upload(v):
        return c.post(
            P + "import/payments", data={"confirm": v}, files={"file": ("tx.csv", raw)}
        )

    assert upload("false").json()["failed"] == 1 and get(c, "payments")["total"] == 0
    assert upload("true").json()["success"] == 1 and upload("true").status_code == 409
    assert get(c, "payments")["total"] == 1


def test_excel_map(c):
    data = download("customers", "xlsx", [{"Full name": "Chitra"}]).body
    assert (
        c.post(
            P + "import/customers",
            data={"mapping": '{"name":"Full name"}', "confirm": "true"},
            files={"file": ("a.xlsx", data)},
        ).json()["success"]
        == 1
    )
    assert get(c, "customers")["rows"][0]["name"] == "Chitra"


def test_files(c):
    p = product(c)
    assert (
        c.post(
            P + f"files/products/{p['id']}", files={"file": ("bad.html", b"<script>")}
        ).status_code
        == 422
    )


def test_csv_injection():
    data = download("test", "csv", [{"name": "=1+2"}]).body.decode("utf-8-sig")
    assert list(csv.reader(io.StringIO(data)))[1][0] == "'=1+2"


@pytest.fixture(scope="module")
def populated():
    c = new()
    p, o = sale(c)
    add(c, "payments", name="Payment", order_id=o["id"], amount=100)
    add(c, "expenses", name="Rent", category="Rent", amount=200)
    add(c, "leads", name="A")
    add(c, "tasks", name="Confirm", due=c.me["day"])
    s = add(c, "suppliers", name="Supplier")
    add(
        c,
        "purchases",
        supplier_id=s["id"],
        due=c.me["day"],
        items=[{"product_id": p["id"], "qty": 1}],
    )
    add(c, "settlements", name="Test", reference=o["name"], amount=50)
    return c


@pytest.mark.parametrize("kind", list(reports))
@pytest.mark.parametrize("fmt", ["csv", "xlsx", "pdf"])
def test_report_formats(populated, kind, fmt):
    res = populated.get(P + f"reports/{kind}.{fmt}")
    assert res.status_code == 200
    data = io.BytesIO(res.content)
    if fmt == "pdf":
        doc = PdfReader(data)
        assert len(doc.pages) > 0 and "Synthetic tests" in doc.pages[0].extract_text()
    if fmt == "csv":
        assert len(next(csv.reader(io.StringIO(res.content.decode("utf-8-sig"))))) > 0
    if fmt == "xlsx":
        book = load_workbook(data)
        assert (
            "Records" in book.sheetnames
            and "Synthetic tests" in book["Summary"]["A1"].value
        )


def test_queued_export_is_private(c):
    from app.jobs import export_one

    job = post(
        c,
        "reports/queue",
        kind="inventory",
        fmt="xlsx",
        start=c.me["day"],
        end=c.me["day"],
    )
    export_one()
    url = "reports/download/" + str(job["id"])
    assert c.get(P + url).content.startswith(b"PK")
    get(new(), url, 404)
    get(member(c, "Manager"), url, 404)


def test_reconciliation_files(c):
    from pathlib import Path

    for k, fmt in [("expected", "xlsx"), ("bank", "csv")]:
        f = (
            Path("../sample_data")
            / ("excel" if fmt == "xlsx" else "csv")
            / f"example_{k}.{fmt}"
        )
        resp = c.post(
            P + "import/" + k,
            data={"confirm": "true"},
            files={"file": (f.name, f.read_bytes())},
        )
        assert resp.json()["failed"] == 0
    x = get(c, "reconciliation")
    assert Decimal(x["totals"]["expected"]) == 1000000
    assert Decimal(x["totals"]["actual"]) == 920000
    assert Decimal(x["totals"]["risk"]) == 80000
    assert set(z["reason"] for z in x["rows"]) == {
        "Missing COD",
        "Unauthorized deductions",
        "Short Payment",
    }


def test_attachment_cross_tenant(c):
    task = add(c, "tasks", name="Docs", due=c.me["day"])
    doc = download("test", "pdf", [{"data": 1}]).body
    assert (
        c.post(
            P + "files/tasks/" + str(task["id"]), files={"file": ("note.pdf", doc)}
        ).status_code
        == 200
    )
    file = get(c, "tasks/" + str(task["id"]))["files"][0]
    path = "files/" + str(file["id"])
    assert c.get(P + path).content == doc
    get(new(), path, 404)


def test_otp(c):
    import pyotp

    secret = post(c, "account/setup", current=c.pwd)["secret"]
    code = pyotp.TOTP(secret).now()
    post(c, "account/otp", current=c.pwd, token=secret, code=code)
    post(c, "auth/login", 401, email=c.mail, password=c.pwd)
    post(c, "auth/login", email=c.mail, password=c.pwd, code=pyotp.TOTP(secret).now())


def test_email_worker(c, monkeypatch):
    from app import worker
    from app.jobs import check_worker, heartbeat

    heartbeat("worker")
    assert check_worker("worker")
    monkeypatch.setenv("SMTP_HOST", "example.org")

    def fail(*args, **kwargs):
        raise ConnectionError()

    monkeypatch.setattr(worker.smtplib, "SMTP", fail)
    worker.send()
    with transaction(False) as db:
        assert (
            db.scalar(select(func.count()).select_from(mail).where(mail.c.tries > 0))
            >= 1
        )
    assert get(c, "auth/me")["user"]["email"] == c.mail


def test_stale_tab_guard(c):
    old = c.me["company"]["id"]
    post(c, "account/company", company="B")
    res = c.post(
        P + "customers", json={"name": "Old tab"}, headers={"X-Workspace": str(old)}
    )
    assert res.status_code == 409 and get(c, "customers")["total"] == 0


def test_employee_cannot_export_file(c):
    e = member(c, "Employee")
    post(
        e,
        "reports/queue",
        403,
        kind="inventory",
        fmt="xlsx",
        start=c.me["day"],
        end=c.me["day"],
    )


def test_notifications_private(c):
    p = product(c, 0)
    first = get(c, "notifications")
    assert any(p["name"] in f["name"] for f in first)
    post(c, "notifications")
    assert all(x["status"] == "Read" for x in get(c, "notifications"))
    assert get(new(), "notifications") == []


def test_terms_adjust(c):
    e = add(c, "expected", name="Ext", gross=1000)
    x = post(
        c,
        "expected/" + str(e["id"]) + "/terms",
        fees=10,
        commission=15,
        deductions=20,
        refund=30,
    )
    assert Decimal(x["amount"]) == 925
