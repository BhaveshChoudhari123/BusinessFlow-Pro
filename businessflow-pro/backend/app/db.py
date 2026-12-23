"""Schema and request-scoped repository. A company row serializes commands."""

import json
import os
import secrets
from contextlib import contextmanager
from datetime import date, datetime, timezone
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from zoneinfo import ZoneInfo

import sqlalchemy as sa
from dotenv import load_dotenv
from fastapi import HTTPException
from sqlalchemy import JSON, Numeric, select
from sqlalchemy import Boolean as B
from sqlalchemy import Column as C
from sqlalchemy import ForeignKey as FK
from sqlalchemy import Integer as I
from sqlalchemy import String as S
from sqlalchemy import UniqueConstraint as U

load_dotenv()
url = os.getenv("DATABASE_URL") or "sqlite:///businessflow.db"
prod = os.getenv("APP_ENV", "development") == "production"
if prod and (
    not url.startswith("postgresql")
    or len(os.getenv("SECRET_KEY", "")) < 32
    or not os.getenv("APP_URL", "").startswith("https://")
):
    raise RuntimeError("Set production PostgreSQL URL, HTTPS APP_URL and SECRET_KEY")
engine = sa.create_engine(
    url,
    pool_pre_ping=True,
    connect_args={"timeout": 30, "check_same_thread": False}
    if url.startswith("sqlite")
    else {},
)
if engine.dialect.name == "sqlite":

    @sa.event.listens_for(engine, "connect")
    def pragmas(db, rec):
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA journal_mode=WAL")


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def today(tz="Asia/Kolkata"):
    return datetime.now(ZoneInfo(tz)).date().isoformat()


def uid():
    return secrets.token_hex(10)


def check(test, msg="Invalid input", status=422):
    if not test:
        raise HTTPException(status, msg)


def money(v, negative=False):
    try:
        n = Decimal(str(v)).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
        check(
            n.is_finite() and abs(n) < 10**13 and (negative or n >= 0),
            "Amount outside allowed range",
        )
        return n
    except (InvalidOperation, ValueError, TypeError):
        raise HTTPException(422, "Enter a valid amount")


def integer(v, minimum=1):
    try:
        n = int(str(v))
    except (TypeError, ValueError):
        raise HTTPException(422, "Whole number required")
    check(minimum <= n <= 1000000000, "Quantity or ID out of range")
    return n


def when(v):
    try:
        return date.fromisoformat(str(v)).isoformat()
    except ValueError:
        raise HTTPException(422, "Use YYYY-MM-DD")


def clean(obj):
    return json.loads(json.dumps(obj, default=str))


meta = sa.MetaData()
tables = meta.tables
M = Numeric(18, 2)


def ref(k, target, required=False):
    return C(k, I, FK(target + ".id"), nullable=not required, index=True)


def col(name, t=S):
    return C(name, t, nullable=False)


def table(name, *args, tenant=True, record=True):
    cols = [
        C("id", I, primary_key=True),
        C("created_at", sa.DateTime, default=now, nullable=False),
        C("updated_at", sa.DateTime, default=now, onupdate=now, nullable=False),
    ]
    if tenant:
        cols.append(ref("company_id", "companies", True))
    if record:
        cols.extend(
            [
                C("name", S, nullable=False, index=True),
                C("date", S(10), default=today, index=True, nullable=False),
                C("status", S, default="Active", nullable=False),
                C("details", JSON, default=dict, nullable=False),
            ]
        )
    tab = sa.Table(name, meta, *cols, *args)
    if tenant and record:
        sa.Index("ix_" + name + "_period", tab.c.company_id, tab.c.date, tab.c.status)
    return tab


def unique(k):
    return U("company_id", k)


users = table(
    "users",
    C("email", S, unique=True, nullable=False),
    col("name"),
    col("password_hash"),
    C("verified", B, default=False),
    C("active", B, default=True),
    C("otp", S),
    C("photo", sa.LargeBinary),
    C("preferences", JSON, default=dict),
    tenant=False,
    record=False,
)
companies = table(
    "companies",
    col("name"),
    C("settings", JSON, default=dict),
    C("demo", B, default=False),
    tenant=False,
    record=False,
)
members = table(
    "memberships",
    ref("user_id", "users", True),
    col("role"),
    unique("user_id"),
    record=False,
)
sessions = table(
    "sessions",
    ref("user_id", "users", True),
    C("digest", S, unique=True),
    col("expires", sa.DateTime),
    record=False,
)
tokens = table(
    "tokens",
    C("digest", S, unique=True),
    col("kind"),
    col("email"),
    C("role", S),
    ref("company_id", "companies"),
    col("expires", sa.DateTime),
    tenant=False,
    record=False,
)
mail = table(
    "outbox",
    col("recipient"),
    col("subject"),
    col("body"),
    C("attachment", sa.LargeBinary),
    C("tries", I, default=0),
    C("next_at", sa.DateTime, default=now),
    C("sent", B, default=False),
    ref("company_id", "companies"),
    C("dedupe", S, unique=True),
    tenant=False,
    record=False,
)
table(
    "keys",
    ref("user_id", "users", True),
    C("digest", S, unique=True),
    col("scope"),
    col("expires", sa.DateTime),
)
table("events", col("external_id"), unique("external_id"))
table("employees", ref("member_id", "memberships"))
table("departments", unique("name"))
table("customers", ref("owner", "memberships"))
table(
    "leads",
    ref("owner", "memberships"),
    col("amount", M),
    C("due", S),
    ref("customer_id", "customers"),
)
table("tasks", ref("owner", "memberships", True), col("due"))
table("notes", col("entity"), col("record_id", I), ref("author", "users", True))
table("suppliers")
table(
    "products",
    col("sku"),
    unique("sku"),
    col("category"),
    ref("supplier_id", "suppliers"),
    col("price", M),
    col("cost", M),
    col("tax", M),
    col("stock", I),
    col("reserved", I),
    col("reorder", I),
    sa.CheckConstraint("stock >= reserved and reserved >= 0"),
)
table(
    "bins",
    ref("product_id", "products", True),
    col("qty", I),
    U("company_id", "product_id", "name"),
    sa.CheckConstraint("qty>=0"),
)
table(
    "movements",
    ref("product_id", "products", True),
    col("before", I),
    col("change", I),
    col("after", I),
    col("reserved", I),
    col("reason"),
    ref("actor", "users", True),
)
table(
    "purchases",
    ref("supplier_id", "suppliers", True),
    col("due"),
    col("amount", M),
    col("paid", M),
    col("received", M),
    unique("name"),
)
table(
    "purchase_items",
    ref("purchase_id", "purchases", True),
    ref("product_id", "products", True),
    col("qty", I),
    col("received", I),
    col("cost", M),
)
table(
    "receipts",
    ref("purchase_id", "purchases", True),
    ref("item_id", "purchase_items", True),
    col("qty", I),
    col("amount", M),
)
table(
    "orders",
    ref("customer_id", "customers", True),
    col("method"),
    col("subtotal", M),
    col("discount", M),
    col("tax", M),
    col("shipping", M),
    col("amount", M),
    col("paid", M),
    col("returned", M),
    col("refunded", M),
    col("payment_status"),
    unique("name"),
)
table(
    "items",
    ref("order_id", "orders", True),
    ref("product_id", "products", True),
    col("qty", I),
    col("returned", I),
    col("price", M),
    col("cost", M),
    col("tax_rate", M),
    col("tax", M),
    col("discount", M),
    col("amount", M),
)
table("history", ref("order_id", "orders", True), ref("actor", "users", True))
table(
    "returns",
    ref("order_id", "orders", True),
    ref("item_id", "items", True),
    col("qty", I),
    col("amount", M),
    col("condition"),
)
table(
    "invoices",
    ref("order_id", "orders", True),
    unique("order_id"),
    unique("name"),
    col("due"),
    col("amount", M),
    col("balance", M),
)
table(
    "payments",
    ref("order_id", "orders"),
    ref("purchase_id", "purchases"),
    col("method"),
    col("amount", M),
    unique("name"),
)
table("expenses", col("category"), col("amount", M), col("method"))
table(
    "ledger",
    ref("order_id", "orders"),
    col("account"),
    col("amount", M),
    ref("actor", "users", True),
)
table(
    "expected",
    ref("order_id", "orders"),
    unique("order_id"),
    unique("name"),
    col("gross", M),
    col("refund", M),
    col("commission", M),
    col("fees", M),
    col("deductions", M),
    col("amount", M),
)
table("settlements", col("reference"), col("amount", M), col("source"), unique("name"))
table(
    "allocations",
    ref("expected_id", "expected", True),
    ref("settlement_id", "settlements", True),
    col("amount", M),
    U("company_id", "settlement_id", "expected_id"),
)
table(
    "cases",
    col("priority"),
    ref("owner", "memberships"),
    col("recovered", M),
    col("loss", M),
    unique("name"),
)
table("recoveries", ref("case_id", "cases", True), col("amount", M))
table("reviews", unique("name"))
table("imports", col("fingerprint"), unique("fingerprint"), col("source"))
table(
    "files",
    col("entity"),
    col("record_id", I),
    col("mime"),
    col("content", sa.LargeBinary),
    col("storage_key"),
    unique("storage_key"),
)
table(
    "messages",
    ref("author", "users", True),
    col("thread"),
    col("question"),
    col("answer"),
)
table(
    "audit",
    ref("actor", "users"),
    col("entity"),
    col("record_id", I),
    col("request_id"),
    col("ip"),
)
table(
    "notifications",
    ref("member_id", "memberships", True),
    col("target"),
    col("code"),
    U("member_id", "code"),
)
table(
    "commands",
    col("key"),
    unique("key"),
    col("result", JSON),
    ref("actor", "users", True),
    col("fingerprint"),
)


@contextmanager
def transaction(write=True):
    with engine.begin() as c:
        if write and c.dialect.name == "sqlite":
            c.exec_driver_sql("BEGIN IMMEDIATE")
        yield c


def one(c, query):
    row = c.execute(query).mappings().first()
    return dict(row) if row else None


def insert(c, t, **data):
    return dict(c.execute(t.insert().values(**data).returning(*t.c)).mappings().one())


class Repo:
    def __init__(self, c, cid, user, role="Admin", mid=None, rid="", ip=""):
        self.c, self.cid, self.user, self.role, self.mid, self.rid, self.ip = (
            c,
            cid,
            user,
            role,
            mid,
            rid,
            ip,
        )
        self.company = one(c, select(companies).where(companies.c.id == cid))
        self.settings = self.company["settings"]
        self.day = today(self.settings.get("timezone", "Asia/Kolkata"))

    def q(self, k, **filters):
        t = tables[k]
        return select(t).where(
            t.c.company_id == self.cid, *[t.c[f] == v for f, v in filters.items()]
        )

    def all(self, k, **kw):
        return [dict(x) for x in self.c.execute(self.q(k, **kw)).mappings()]

    def find(self, k, **kw):
        return one(self.c, self.q(k, **kw))

    def get(self, k, i):
        x = self.find(k, id=integer(i))
        check(x, "Record not found", 404)
        return x

    def add(self, k, **data):
        if "date" in tables[k].c:
            data.setdefault("date", self.day)
        return insert(self.c, tables[k], company_id=self.cid, **data)

    def edit(self, k, i, **data):
        t = tables[k]
        return dict(
            self.c.execute(
                t.update()
                .where(t.c.company_id == self.cid, t.c.id == i)
                .values(**data)
                .returning(*t.c)
            )
            .mappings()
            .one()
        )

    def audit(self, action, k="", i=0, **fields):
        return self.add(
            "audit",
            name=action,
            entity=k,
            record_id=i,
            actor=self.user,
            request_id=self.rid,
            ip=self.ip,
            details=clean(fields),
        )

    def roster(self):
        return [
            dict(x)
            for x in self.c.execute(
                select(
                    members.c.id,
                    users.c.name,
                    users.c.email,
                    members.c.role,
                    users.c.active,
                )
                .join(users)
                .where(members.c.company_id == self.cid)
            ).mappings()
        ]


table(
    "exports",
    ref("member_id", "memberships", True),
    col("role"),
    col("fmt"),
    col("start"),
    col("end"),
    C("content", sa.LargeBinary),
    C("tries", I, default=0),
    C("next_at", sa.DateTime, default=now),
)
table("heartbeats", C("process", S, unique=True), tenant=False, record=False)
