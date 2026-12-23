"""Bounded spreadsheet ingestion and report rendering."""

import csv
import hashlib
import io
import os
import re
import zipfile
from datetime import datetime
from decimal import Decimal

from fastapi import HTTPException
from fastapi.responses import Response
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfgen.canvas import Canvas
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from .db import check, money, tables, when
from .insights import anomalies, forecast, subset, summarize
from .recon import reconcile
from .records import command, guard, permit, save

TEMPLATES = {
    "customers": (
        "name email phone city company",
        "Meera Rao|meera@example.org|9000000000|Pune|Orbit",
    ),
    "suppliers": (
        "name contact email phone",
        "Apex Supply|Nia|nia@example.org|9000000001",
    ),
    "products": (
        "name sku category cost price tax stock reorder",
        "Desk lamp|DL-201|Lighting|450|750|18|30|5",
    ),
    "movements": ("product_id qty reason name", "1|2|Stock in|Delivery"),
    "orders": (
        "name customer_id product_id qty method discount shipping",
        "SO-102|1|1|2|UPI|0|0",
    ),
    "expenses": (
        "name amount date category method",
        "Office rent|25000|2026-02-01|Rent|Bank Transfer",
    ),
    "payments": ("name order_id amount method status", "TX-28|1|200|UPI|Received"),
    "expected": (
        "name gross date commission fees refund deductions invoice method customer payment transaction",
        "EXT-200|1000|2026-02-01|20|10|0|0|XINV-200|UPI|Meera Rao|PAY-3|",
    ),
    "refunds": ("name refund", "EXT-200|100"),
    "commissions": ("name commission", "EXT-200|25"),
}
for k in ["bank", "gateway", "courier", "marketplace"]:
    TEMPLATES[k] = (
        "name reference amount date transaction invoice customer commission fees refund deductions delivery tax payment payment_date",
        k
        + "-101|EXT-200|920|2026-02-02|"
        + k
        + "-TX|XINV-200|Meera Rao|20|10|0|0|0|0|PAY-3|2026-02-01",
    )


def target(k):
    return (
        "settlements"
        if k in ("bank", "gateway", "courier", "marketplace")
        else "expected"
        if k in ("refunds", "commissions")
        else k
    )


def safe(v):
    if isinstance(v, (int, float, Decimal)) and not isinstance(v, bool):
        return v
    s = str(v if v is not None else "").replace("\x00", "")
    s = re.sub(r"[\x00-\x08\x0b-\x0c\x0e-\x1f]", "", s)
    return (
        "'" + s
        if s.lstrip().startswith(("=", "+", "-", "@"))
        or s.startswith(("\t", "\r", "\n"))
        else s
    )


def read_file(name, raw):
    check(
        0 < len(raw) <= int(os.getenv("MAX_UPLOAD_SIZE", "5242880")),
        "File must be 1 byte to 5 MB",
    )
    try:
        if name.lower().endswith(".csv"):
            stream = csv.reader(io.StringIO(raw.decode("utf-8-sig")))
        else:
            check(name.lower().endswith(".xlsx"), "Use CSV or XLSX")
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                check(
                    sum(f.file_size for f in z.infolist()) <= 25_000_000,
                    "Workbook expands beyond limit",
                )
            book = load_workbook(
                io.BytesIO(raw), read_only=True, data_only=True, keep_links=False
            )
            check(
                book.active.max_column
                and book.active.max_column <= 60
                and book.active.max_row <= 5001,
                "Maximum 5,000 records and 60 columns",
            )
            stream = book.active.values
        data = []
        for row in stream:
            check(
                len(data) <= 5000 and len(row) <= 60,
                "Maximum 5,000 records and 60 columns",
            )
            data.append(
                [
                    v.date().isoformat()
                    if isinstance(v, datetime)
                    else str(v if v is not None else "").strip()
                    for v in row
                ]
            )
        header = data.pop(0)
        check(
            header and all(header) and len(set(header)) == len(header) and data,
            "Provide unique headings and at least one row",
        )
        return header, data
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(422, "Unable to read this CSV or Excel file")


def import_rows(r, k, name, raw, mapping, confirm):
    check(k in TEMPLATES, "Unknown template")
    dest = target(k)
    permit(r, dest, True)
    check(r.role != "Employee", "Import permission required", 403)
    header, rows = read_file(name, raw)
    keys = TEMPLATES[k][0].split()
    fp = hashlib.sha256(raw).hexdigest()
    duplicate = bool(r.find("imports", fingerprint=fp))
    if confirm:
        check(not duplicate, "File already imported", 409)
    err = []
    count = 0
    # Run the real commands inside a preview savepoint. Bad rows roll back independently.
    batch = r.c.begin_nested()
    for n, row in enumerate(rows, 2):
        try:
            with r.c.begin_nested():
                check(len(row) == len(header), "Column count mismatch")
                source = dict(zip(header, row))
                d = {
                    f: source.get(mapping.get(f, f), "")
                    for f in keys
                    if source.get(mapping.get(f, f), "") != ""
                }
                for f in ["date", "payment_date"]:
                    if d.get(f):
                        for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"]:
                            try:
                                d[f] = datetime.strptime(d[f], fmt).date().isoformat()
                                break
                            except ValueError:
                                pass
                        when(d[f])
                for f in [
                    "gross",
                    "amount",
                    "price",
                    "cost",
                    "commission",
                    "refund",
                    "fees",
                    "deductions",
                    "tax",
                    "shipping",
                    "discount",
                ]:
                    if f in d:
                        d[f] = str(money(d[f].removeprefix("₹").replace(",", "")))
                if k in ["refunds", "commissions"]:
                    e = r.find("expected", name=d["name"])
                    check(e and k[:-1] in d, "Check expected reference and amount")
                    command(r, "expected", e["id"], "terms", d)
                else:
                    if k == "orders":
                        d["items"] = [{"product_id": d["product_id"], "qty": d["qty"]}]
                    if dest == "settlements":
                        d["source"] = k
                    if k == "expected":
                        check("gross" in d, "Gross required")
                    save(r, dest, d)
            count += 1
        except (HTTPException, KeyError, IntegrityError, ValueError, TypeError) as ex:
            err.append(
                dict(
                    row=n,
                    error=ex.detail
                    if isinstance(ex, HTTPException)
                    else "Duplicate reference"
                    if isinstance(ex, IntegrityError)
                    else "Check field " + str(ex)[:60],
                    values=" | ".join(row)[:500],
                )
            )
    if confirm and count:
        batch.commit()
        x = r.add(
            "imports",
            name=name[:128],
            source=k,
            fingerprint=fp,
            details=dict(success=count, failed=len(err), errors=err),
        )
        r.audit("Import", "imports", x["id"], success=count, failed=len(err))
    else:
        batch.rollback()
    return dict(
        columns=header,
        fields=keys,
        preview=rows[:5],
        success=count,
        failed=len(err),
        errors=err,
        duplicate=duplicate,
        confirmed=bool(confirm and count),
    )


reports = {
    "sales": "items",
    "revenue": "ledger",
    "profit-loss": "ledger",
    "expenses": "expenses",
    "customers": "customers",
    "inventory": "products",
    "purchases": "purchases",
    "orders": "orders",
    "payments": "payments",
    "outstanding": "invoices",
    "tax": "ledger",
    "reconciliation": "cases",
    "anomalies": "reviews",
    "forecast": "movements",
    "tasks": "tasks",
    "audit": "audit",
    "suppliers": "suppliers",
    "invoices": "invoices",
    "payables": "purchases",
    "settlements": "settlements",
    "movements": "movements",
    "leads": "leads",
    "ledger": "ledger",
}


def report_data(r, k, a, b):
    check(k in reports, "Unknown report", 404)
    entity = reports[k]
    permit(r, "orders" if entity == "items" else entity)
    check(r.role != "Employee", "Report access required", 403)
    if k == "reconciliation":
        return subset(reconcile(r), a, b)
    if k == "anomalies":
        return subset(anomalies(r), a, b)
    if k == "forecast":
        return forecast(r)
    rows = r.all(entity)
    if k not in ["inventory", "outstanding", "payables"]:
        rows = subset(rows, a, b)
    if k == "outstanding":
        rows = [x for x in rows if x["balance"] > 0]
    if k == "payables":
        return [
            dict(
                name=x["name"],
                supplier=x["details"]["supplier"],
                due=x["due"],
                payable=x["received"] - x["paid"],
            )
            for x in rows
            if x["received"] > x["paid"]
        ]
    if k in ["profit-loss", "revenue"]:
        s = summarize(rows)
        return [
            dict(metric=f, amount=v)
            for f, v in s.items()
            if k == "profit-loss"
            or f
            in [
                "revenue",
                "gross_sales",
                "discounts",
                "returns",
                "shipping",
                "net_sales",
            ]
        ]
    if k == "tax":
        modes = {o["id"]: o["details"]["tax_mode"] for o in r.all("orders")}
        result = []
        for x in rows:
            if x["account"] != "Tax":
                continue
            t = x["amount"]
            central = money(t / 2, True) if modes[x["order_id"]] != "IGST" else 0
            result.append(
                dict(
                    name=x["name"],
                    date=x["date"],
                    tax=t,
                    cgst=central,
                    sgst=t - central if modes[x["order_id"]] != "IGST" else 0,
                    igst=t if modes[x["order_id"]] == "IGST" else 0,
                )
            )
        return result
    return [
        {
            **{
                f: v
                for f, v in x.items()
                if f not in ("company_id", "created_at", "updated_at", "details")
            },
            **x["details"],
        }
        for x in rows
    ]


def download(name, fmt, rows, subtitle="", logo=None):
    check(fmt in ["csv", "xlsx", "pdf"], "Unknown format")
    columns = list(
        dict.fromkeys(
            k
            for row in rows
            for k in row
            if k not in ("case", "scores", "prediction", "history")
        )
    ) or ["No records"]
    data = [[safe(row.get(k, "")) for k in columns] for row in rows]
    out = io.BytesIO()
    if fmt == "csv":
        s = io.StringIO()
        csv.writer(s).writerows([columns, *data])
        out.write(s.getvalue().encode("utf-8-sig"))
        mime = "text/csv"
    elif fmt == "xlsx":
        book = Workbook()
        sheet = book.active
        sheet.title = "Records"
        sheet.append(columns)
        for row in data:
            sheet.append(row)
        sheet.auto_filter.ref = sheet.dimensions
        sheet.freeze_panes = "A2"
        for c in sheet[1]:
            c.fill = PatternFill("solid", fgColor="4338CA")
            c.font = Font(color="FFFFFF", bold=True)
            sheet.column_dimensions[c.column_letter].width = 22
        if subtitle:
            summary = book.create_sheet("Summary")
            summary.append([safe(subtitle)])
            summary.append(["Rows", len(rows)])
            summary.column_dimensions["A"].width = 95
        book.save(out)
        mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    else:
        doc = Canvas(out, pagesize=landscape(A4))

        def page():
            doc.setFillColorRGB(0.2, 0.17, 0.58)
            doc.setFont("Helvetica-Bold", 17)
            doc.drawString(36, 550, name.replace("-", " ").title())
            if logo:
                doc.drawImage(
                    ImageReader(io.BytesIO(logo)),
                    740,
                    531,
                    width=58,
                    height=46,
                    preserveAspectRatio=True,
                    mask="auto",
                )
            doc.setFont("Helvetica", 9)
            doc.drawString(36, 528, subtitle[:145])
            doc.drawString(
                36,
                22,
                f"BusinessFlow Pro    /    {len(rows)} records    /    Page {doc.getPageNumber()}",
            )
            doc.setFillColorRGB(0.10, 0.14, 0.23)
            doc.setFont("Helvetica", 9)
            return 505

        y = page()
        for n, row in enumerate(data or [["No records"]], 1):
            line = (
                str(n)
                + "    "
                + "    |    ".join(
                    f"{key}: {str(val)[:400]}"
                    for key, val in zip(columns, row)
                    if val != ""
                )
            )
            for s in simpleSplit(line, "Helvetica", 9, 765):
                if y < 45:
                    doc.showPage()
                    y = page()
                doc.drawString(36, y, s)
                y -= 12
            y -= 9
        doc.save()
        mime = "application/pdf"
    return Response(
        out.getvalue(),
        media_type=mime,
        headers={"Content-Disposition": f'attachment; filename="{name}.{fmt}"'},
    )


def document(r, k, i):
    x = guard(r, k, i)
    oid = x["order_id"] if k == "invoices" else i
    o = guard(r, "orders", oid)
    cust = r.get("customers", o["customer_id"])
    inv = r.find("invoices", order_id=oid)
    lines = [
        {
            "product": t["name"],
            "units": t["qty"],
            "price": t["price"],
            "discount": t["discount"],
            "GST %": t["tax_rate"],
            "tax": t["tax"],
            "total": t["amount"],
            "returned": t["returned"],
        }
        for t in r.all("items", order_id=oid)
    ]
    data = [
        {
            "customer": cust["name"],
            "billing": cust["details"].get("billing"),
            "invoice": inv["name"],
            "issued": inv["date"],
            "due": inv["due"],
            "order": o["name"],
            "state": o["status"],
        },
        *lines,
        {
            "subtotal": o["subtotal"],
            "shipping": o["shipping"],
            "GST": o["tax"],
            "scheme": o["details"]["tax_mode"],
            "discount": o["discount"],
            "order total": o["amount"],
            "credits": o["returned"],
            "revised total": inv["amount"],
        },
    ]
    if r.role != "Employee":
        data.append(
            {
                "paid": o["paid"],
                "refunded": o["refunded"],
                "balance": inv["balance"],
                "invoice status": inv["status"],
            }
        )
    return download(
        k + "-" + str(i),
        "pdf",
        data,
        " · ".join(
            [
                r.company["name"],
                r.settings.get("currency", "INR"),
                r.settings.get("address", ""),
                r.settings.get("gstin", ""),
            ]
        ),
        logo_for(r),
    )


def logo_for(r):
    t = tables["files"]
    return r.c.scalar(
        select(t.c.content)
        .where(t.c.company_id == r.cid, t.c.entity == "company")
        .order_by(t.c.id.desc())
        .limit(1)
    )
