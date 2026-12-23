import hashlib
import hmac
import io
import json
import logging
import os
import re
import secrets
import time
from collections import defaultdict, deque
from decimal import Decimal
from zoneinfo import ZoneInfo

import sqlalchemy as sa
from fastapi import (
    FastAPI,
    File,
    Form,
    HTTPException,
    Query,
    Request,
    Response,
    UploadFile,
)
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import String as S
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from .auth import DB, address, api, current, digest, string
from .db import (
    Repo,
    check,
    clean,
    companies,
    engine,
    insert,
    integer,
    mail,
    money,
    now,
    prod,
    tables,
    transaction,
    uid,
    users,
    when,
)
from .exchange import (
    TEMPLATES,
    document,
    download,
    import_rows,
    logo_for,
    report_data,
    reports,
    target,
)
from .insights import anomalies, answer, forecast, overview, subset
from .recon import allocate, investigate, reconcile, totals
from .records import (
    command,
    fields,
    guard,
    operational,
    permit,
    public,
    readable,
    save,
    visible,
)
from .trade import choice

app = FastAPI(title="BusinessFlow Pro", version="1.0", docs_url="/docs")
prefix = "/api/v1"
log = logging.getLogger("uvicorn.error")
limits = defaultdict(deque)


@app.middleware("http")
async def middleware(req: Request, call_next):
    rid = uid()
    req.state.rid = rid
    path = req.url.path
    start = time.monotonic()
    if req.method not in ["GET", "HEAD"] and path != prefix + "/webhooks":
        if (
            req.headers.get("x-flow") != "1"
            or req.headers.get("sec-fetch-site") == "cross-site"
            or (prod and req.headers.get("origin") not in (None, os.getenv("APP_URL")))
        ):
            return JSONResponse({"detail": "Invalid request origin"}, 403)
        if (
            int(req.headers.get("content-length", "0"))
            > int(os.getenv("MAX_UPLOAD_SIZE", "5242880")) + 65536
        ):
            return JSONResponse({"detail": "File too large"}, 413)
    auth = path.startswith(prefix + "/auth/") and req.method == "POST"
    q = limits[req.client.host, auth]
    while q and start - q[0] > 60:
        q.popleft()
    if len(q) >= int(
        os.getenv("RATE_LIMIT_AUTH" if auth else "RATE_LIMIT", 20 if auth else 600)
    ):
        return JSONResponse({"detail": "Too many requests. Retry shortly."}, 429)
    q.append(start)
    try:
        response = await call_next(req)
    except Exception as e:
        log.error(json.dumps(dict(request=rid, error=type(e).__name__)))
        response = JSONResponse({"detail": "Operation failed. Reference " + rid}, 500)
    response.headers.update(
        {
            "X-Request-ID": rid,
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "Referrer-Policy": "no-referrer",
        }
    )
    log.info(
        json.dumps(
            dict(
                request=rid,
                status=response.status_code,
                ms=round((time.monotonic() - start) * 1000),
            )
        )
    )
    return response


@app.exception_handler(RequestValidationError)
async def invalid(req, e):
    return JSONResponse({"detail": "Check required fields or format"}, 422)


@app.exception_handler(IntegrityError)
async def duplicate(req, e):
    return JSONResponse({"detail": "Duplicate reference or invalid relationship"}, 409)


@app.exception_handler(sa.exc.DataError)
@app.exception_handler(KeyError)
@app.exception_handler(ValueError)
@app.exception_handler(TypeError)
async def bad(req, e):
    return JSONResponse(
        {
            "detail": "Check values and required fields"
            + (" · " + str(e)[:60] if isinstance(e, KeyError) else "")
        },
        422,
    )


@app.get("/health/live")
def live():
    return {"live": True}


@app.get("/health/ready")
def ready():
    try:
        with engine.connect() as c:
            c.execute(select(companies.c.id).limit(1))
    except Exception:
        return JSONResponse({"ready": False}, 503)
    return {"ready": True}


@api.get("/dashboard")
@api.get("/analytics")
def dashboard(start: str, end: str, interval: str = "auto", r=DB):
    return clean(overview(r, when(start), when(end), interval))


@api.get("/reconciliation")
def discrepancies(start: str = "", end: str = "", r=DB):
    permit(r, "cases")
    rows = subset(
        reconcile(r), when(start) if start else "0001", when(end) if end else "9999"
    )
    return clean(dict(totals=totals(rows), rows=rows))


@api.post("/reconciliation/allocate")
def match(d: dict, r=DB):
    permit(r, "cases", True)
    return allocate(r, d)


@api.post("/discrepancies")
def case(d: dict, req: Request, r=DB):
    permit(r, "cases", True)
    return run(r, req, "cases", d, lambda: investigate(r, d))


@api.get("/forecasting")
def demand(days: int = 30, product_id: int | None = None, r=DB):
    return forecast(r, days, product_id)


@api.get("/anomalies")
def unusual(r=DB):
    return clean(anomalies(r))


@api.post("/anomalies")
def review(d: dict, r=DB):
    permit(r, "reviews", True)
    key = string(d["key"])
    s = choice(
        d["status"],
        ["Under investigation", "Confirmed issue", "False positive", "Resolved"],
    )
    x = r.find("reviews", name=key)
    row = (
        r.edit("reviews", x["id"], status=s)
        if x
        else r.add("reviews", name=key, status=s)
    )
    r.audit("Anomaly review", "reviews", row["id"], key=key, status=s)
    return clean(row)


@api.get("/assistant")
def history(r=DB):
    return clean([x for x in r.all("messages", author=r.user) if x["status"] == r.role])


@api.post("/assistant")
def ask(d: dict, r=DB):
    thread = string(d["thread"])
    if d.get("clear"):
        t = tables["messages"]
        r.c.execute(
            t.delete().where(
                t.c.company_id == r.cid, t.c.author == r.user, t.c.thread == thread
            )
        )
        return {"ok": True}
    q = string(d["question"], 500)
    title, facts, note = answer(r, q)
    return clean(
        r.add(
            "messages",
            name=q[:50],
            thread=thread,
            author=r.user,
            status=r.role,
            question=q,
            answer=title,
            details=dict(rows=facts, note=note),
        )
    )


@api.post("/settings")
def settings(d: dict, r=DB):
    check(r.role == "Admin", "Admin only", 403)
    cfg = r.settings.copy()
    for f in ["email", "phone", "address", "gstin", "timezone", "currency"]:
        if f in d:
            cfg[f] = str(d[f]).strip()[:250]
    ZoneInfo(cfg["timezone"])
    check(re.fullmatch("[A-Z]{3}", cfg["currency"]), "Use a 3-letter currency")
    if cfg.get("email"):
        address(cfg["email"])
    if cfg["currency"] != r.settings["currency"]:
        check(
            not r.find("orders")
            and not r.find("ledger")
            and not r.find("expected")
            and not r.find("products"),
            "Currency is locked once trading starts",
        )
    for f, mx in [("days", 365), ("year_start", 12)]:
        cfg[f] = integer(d.get(f, cfg[f]), 0 if f == "days" else 1)
        check(cfg[f] <= mx, "Setting out of range")
    cfg["tolerance"] = str(money(d.get("tolerance", cfg["tolerance"])))
    name = string(d.get("name", r.company["name"]))
    r.c.execute(
        companies.update()
        .where(companies.c.id == r.cid)
        .values(name=name, settings=cfg)
    )
    r.audit("Company settings", "companies", r.cid, previous=r.settings, updated=cfg)
    return cfg


@api.get("/team")
def team(r=DB):
    check(r.role == "Admin", "Admin only", 403)
    return r.roster()


@api.get("/reports")
def catalog(r=DB):
    return [
        k
        for k, v in reports.items()
        if (v in readable[r.role] or k == "sales") and r.role != "Employee"
    ]


@api.post("/reports/queue")
def enqueue(d: dict, r=DB):
    k = choice(d["kind"], list(reports))
    check(r.role != "Employee", "Report access required", 403)
    permit(r, "orders" if k == "sales" else reports[k])
    row = r.add(
        "exports",
        name=k,
        status="Queued",
        member_id=r.mid,
        role=r.role,
        fmt=choice(d["fmt"], ["csv", "xlsx", "pdf"]),
        start=when(d["start"]),
        end=when(d["end"]),
    )
    return {"id": row["id"]}


@api.get("/reports/queue")
def export_list(r=DB):
    t = tables["exports"]
    q = (
        r.q("exports", member_id=r.mid, role=r.role)
        .with_only_columns(t.c.id, t.c.name, t.c.start, t.c.end, t.c.fmt, t.c.status)
        .order_by(t.c.id.desc())
        .limit(15)
    )
    return [dict(x) for x in r.c.execute(q).mappings()]


@api.get("/reports/download/{i}")
def export_file(i: int, r=DB):
    x = r.get("exports", i)
    check(
        x["member_id"] == r.mid and x["role"] == r.role and x["status"] == "Ready",
        "Download unavailable",
        404,
    )
    r.audit("Report downloaded", "exports", i)
    return Response(
        x["content"],
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": 'attachment; filename="'
            + x["name"]
            + "."
            + x["fmt"]
            + '"'
        },
    )


@api.get("/reports/{kind}.{fmt}")
def report(
    kind: str, fmt: str, start: str = "1900-01-01", end: str = "9999-12-31", r=DB
):
    rows = report_data(r, kind, when(start), when(end))
    summary = (
        r.company["name"]
        + " · "
        + start
        + " to "
        + end
        + " · Generated "
        + r.day
        + " · "
        + r.settings["currency"]
    )
    if kind in ("expenses", "orders", "purchases", "sales", "settlements"):
        summary += " · Row sum " + str(sum(x["amount"] for x in rows))
    response = download(kind, fmt, rows, summary, logo_for(r))
    r.audit("Report export", kind, format=fmt, rows=len(rows))
    return response


@api.get("/documents/{kind}/{i}")
def pdf(kind: str, i: int, r=DB):
    choice(kind, ["orders", "invoices"])
    return document(r, kind, i)


@api.post("/invoices/{i}/email")
def email_invoice(i: int, r=DB):
    x = guard(r, "invoices", i, True)
    cust = r.get("customers", r.get("orders", x["order_id"])["customer_id"])
    insert(
        r.c,
        mail,
        company_id=r.cid,
        recipient=address(cust["details"].get("email", "")),
        subject=x["name"],
        body="Invoice attached from " + r.company["name"],
        attachment=document(r, "invoices", i).body,
    )
    r.audit("Invoice queued", "invoices", i)
    return {"ok": True}


@api.get("/templates/{kind}.{fmt}")
def template(kind: str, fmt: str, r=DB):
    keys, sample = TEMPLATES[kind]
    permit(r, target(kind), True)
    return download(kind, fmt, [dict(zip(keys.split(), sample.split("|")))])


@api.post("/import/{kind}")
def ingest(
    kind: str,
    file: UploadFile = File(...),
    mapping: str = Form("{}"),
    confirm: bool = Form(False),
    r=DB,
):
    data = json.loads(mapping)
    check(isinstance(data, dict), "Invalid mapping")
    return import_rows(r, kind, file.filename, file.file.read(5242881), data, confirm)


@api.get("/imports/{i}/errors")
def errors(i: int, r=DB):
    return download("errors", "csv", guard(r, "imports", i)["details"]["errors"])


@api.post("/files/{entity}/{i}")
def upload(entity: str, i: int, file: UploadFile = File(...), r=DB):
    if entity == "company":
        check(i == r.cid and r.role == "Admin", "Admin only", 403)
    elif entity == "profile":
        check(i == r.user, "Access denied", 403)
    else:
        choice(
            entity, ["tasks", "expenses", "products", "cases", "customers", "purchases"]
        )
        guard(r, entity, i, True)
    data = file.file.read(5242881)
    check(
        len(data) <= int(os.getenv("MAX_UPLOAD_SIZE", "5242880")),
        "Maximum file size exceeded",
    )
    if data.startswith(b"%PDF-") and entity not in ["company", "profile", "products"]:
        mime = "application/pdf"
    else:
        from PIL import Image

        try:
            im = Image.open(io.BytesIO(data), formats=["PNG", "JPEG"])
            check(im.width * im.height <= 10000000, "Image too large")
            im.thumbnail((1000, 1000))
            out = io.BytesIO()
            im.convert("RGB").save(out, "JPEG")
            data = out.getvalue()
            mime = "image/jpeg"
        except Exception:
            raise HTTPException(422, "Use a small JPEG, PNG or allowed PDF")
    if entity == "profile":
        r.c.execute(users.update().where(users.c.id == i).values(photo=data))
    else:
        r.add(
            "files",
            entity=entity,
            record_id=i,
            storage_key=uid(),
            content=data,
            name=string(file.filename, 240),
            mime=mime,
        )
    r.audit("Attachment uploaded", entity, i)
    return {"ok": True}


@api.get("/avatar")
def avatar(r=DB):
    return Response(current(r)["photo"] or b"", media_type="image/jpeg")


@api.get("/files/{i}")
def attachment(i: int, r=DB):
    x = r.get("files", i)
    if x["entity"] != "company":
        guard(r, x["entity"], x["record_id"])
    return Response(
        x["content"],
        media_type=x["mime"],
        headers={"Content-Disposition": 'attachment; filename="document.pdf"'}
        if x["mime"] == "application/pdf"
        else {},
    )


@api.get("/integrations")
def integrations(r=DB):
    permit(r, "keys")
    failed = r.c.scalar(
        select(func.count())
        .select_from(mail)
        .where(mail.c.company_id == r.cid, mail.c.tries >= 6, mail.c.sent == False)
    )
    return dict(
        services={
            "SMTP": "Configured"
            if os.getenv("SMTP_HOST")
            else "Configuration Required",
            "Flow AI": os.getenv("AI_PROVIDER", "builtin"),
            "Signed webhook": "Configured"
            if os.getenv("WEBHOOK_SECRET")
            and str(r.cid) == os.getenv("WEBHOOK_COMPANY")
            else "Configuration Required",
            **{
                k: "File import only"
                for k in [
                    "Stripe",
                    "Razorpay",
                    "Shopify",
                    "WooCommerce",
                    "Google Sheets",
                    "Power BI",
                    "ERP",
                    "CRM",
                ]
            },
        },
        failed_mail=failed,
    )


@api.post("/integrations/keys")
def createkey(d: dict, r=DB):
    permit(r, "keys")
    if d.get("id"):
        x = r.get("keys", d["id"])
        r.edit("keys", x["id"], status="Revoked")
        r.audit("API key revoked", "keys", x["id"])
        return {"ok": True}
    raw = secrets.token_urlsafe(36)
    x = r.add(
        "keys",
        user_id=r.user,
        name=string(d["name"]),
        scope=choice(
            d["scope"],
            ["customers", "products", "orders", "invoices", "payments", "expenses"],
        ),
        expires=now() + __import__("datetime").timedelta(days=30),
        digest=digest(raw),
    )
    r.audit("API key created", "keys", x["id"])
    return {"key": raw}


@api.post("/webhooks")
async def webhook(req: Request):
    raw = await req.body()
    secret = os.getenv("WEBHOOK_SECRET")
    check(
        secret
        and os.getenv("WEBHOOK_COMPANY")
        and len(raw) <= 65536
        and hmac.compare_digest(
            hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest(),
            req.headers.get("x-signature", ""),
        ),
        "Signature rejected",
        403,
    )
    d = json.loads(raw)
    with transaction() as c:
        cid = int(os.environ["WEBHOOK_COMPANY"])
        c.execute(select(companies.c.id).where(companies.c.id == cid).with_for_update())
        r = Repo(c, cid, None)
        eid = string(d["id"])
        if not r.find("events", external_id=eid):
            r.add("events", name=string(d["type"]), external_id=eid, status="Received")
        return {"ok": True}


@api.get("/notifications")
def alerts(r=DB):
    from .worker import notify

    notify(r)
    return clean(
        sorted(r.all("notifications", member_id=r.mid), key=lambda x: -x["id"])[:150]
    )


@api.post("/notifications")
def mark(d: dict, r=DB):
    t = tables["notifications"]
    stmt = t.update().where(t.c.company_id == r.cid, t.c.member_id == r.mid)
    if d.get("id"):
        stmt = stmt.where(t.c.id == d["id"])
    r.c.execute(stmt.values(status="Read"))
    return {"ok": True}


@api.get("/{kind}")
def listing(
    kind: str,
    q: str = "",
    sort: str = "id",
    desc: bool = True,
    status: str = "",
    start: str = "",
    end: str = "",
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=250),
    r=DB,
):
    permit(r, kind)
    t = tables[kind]
    stmt = r.q(kind)
    if r.role == "Employee":
        if kind in ["customers", "tasks"]:
            stmt = stmt.where(t.c.owner == r.mid)
        if kind == "orders":
            stmt = stmt.where(t.c.details["creator"].as_integer() == r.mid)
    if kind == "imports" and r.role == "Manager":
        stmt = stmt.where(t.c.source.in_(operational))
    if q:
        cols = [
            t.c.name,
            *[
                t.c[k]
                for k in ["sku", "reference", "category", "source", "method", "account"]
                if k in t.c
            ],
        ]
        if kind not in ("keys", "imports") and r.role != "Employee":
            cols.append(sa.cast(t.c.details, S))
        stmt = stmt.where(
            sa.or_(*[v.icontains(q[:100], autoescape=True) for v in cols])
        )
    if status:
        stmt = stmt.where(t.c.status == status)
    elif kind in fields:
        stmt = stmt.where(t.c.status != "Archived")
    if start:
        stmt = stmt.where(t.c.date >= when(start))
    if end:
        stmt = stmt.where(t.c.date <= when(end))
    count = r.c.scalar(select(func.count()).select_from(stmt.subquery()))
    if sort in t.c and sort not in ["digest", "details", "fingerprint"]:
        column = t.c[sort]
    else:
        check(
            sort
            in (
                "company",
                "city",
                "phone",
                "customer",
                "supplier",
                "priority",
                "department",
                "designation",
                "contact",
                "description",
                "reference",
                "email",
                "success",
                "failed",
            ),
            "Unknown sort field",
        )
        column = t.c.details[sort].as_string()
    rows = r.c.execute(
        stmt.order_by(column.desc() if desc else column, t.c.id)
        .offset((page - 1) * limit)
        .limit(limit)
    ).mappings()
    return {"rows": [public(r, kind, x) for x in rows], "total": count}


@api.get("/{kind}/{i}")
def detail(kind: str, i: int, r=DB):
    x = guard(r, kind, i)
    result = {"record": public(r, kind, x)}
    rel = {
        "orders": ("order_id", ["items", "history", "returns", "invoices", "payments"]),
        "products": ("product_id", ["movements", "bins"]),
        "customers": ("customer_id", ["orders"]),
        "suppliers": ("supplier_id", ["purchases"]),
        "purchases": ("purchase_id", ["purchase_items", "receipts", "payments"]),
        "cases": ("case_id", ["recoveries"]),
    }
    if kind in rel:
        key, ks = rel[kind]
        for k in ks:
            if r.role == "Employee" and k not in ["orders", "items", "history"]:
                continue
            result[k] = [
                public(r, k, v) for v in r.all(k, **{key: i}) if visible(r, k, v)
            ]
    if kind == "customers" and r.role != "Employee":
        orders = result.get("orders", [])
        result["record"]["outstanding"] = sum(
            (
                money(o["amount"])
                - money(o["returned"])
                - money(o["paid"])
                + money(o["refunded"])
                for o in orders
                if o["status"] != "Cancelled"
                and money(o["amount"]) - money(o["returned"])
                > money(o["paid"]) - money(o["refunded"])
            ),
            Decimal(0),
        )
    result["notes"] = r.all("notes", record_id=i, entity=kind)
    t = tables["files"]
    result["files"] = [
        dict(y)
        for y in r.c.execute(
            r.q("files", record_id=i, entity=kind).with_only_columns(
                t.c.id, t.c.name, t.c.mime
            )
        ).mappings()
    ]
    return clean(result)


def run(r, req, k, d, fn):
    key = req.headers.get("Idempotency-Key")
    fp = digest(req.url.path + json.dumps(d, sort_keys=True))
    if key:
        check(len(key) <= 100, "Key too long")
        prev = r.find("commands", key=key)
        if prev:
            check(
                prev["actor"] == r.user
                and prev["fingerprint"] == fp
                and prev["name"] == r.role,
                "Request key already used",
                409,
            )
            return prev["result"]
    x = public(r, k, fn())
    if key:
        r.add("commands", name=r.role, key=key, result=x, actor=r.user, fingerprint=fp)
    return x


@api.post("/{kind}", status_code=201)
def create(kind: str, d: dict, req: Request, r=DB):
    def create_one():
        x = save(r, kind, d)
        r.audit("Created", kind, x["id"], name=x["name"])
        return x

    return run(r, req, kind, d, create_one)


@api.patch("/{kind}/{i}")
def edit(kind: str, i: int, d: dict, r=DB):
    prev = guard(r, kind, i, True)
    x = save(r, kind, d, i)
    r.audit("Updated", kind, i, previous=prev, updated=x)
    return public(r, kind, x)


@api.post("/{kind}/{i}/{act}")
def action(kind: str, i: int, act: str, d: dict, req: Request, r=DB):
    def execute():
        prev = guard(r, kind, i, True)
        x = command(r, kind, i, act, d)
        r.audit(act, kind, i, previous=prev, updated=x)
        return x

    return run(r, req, kind, d, execute)


app.include_router(api, prefix=prefix)
