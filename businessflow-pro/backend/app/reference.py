"""Rebuild offline OpenAPI and relational reference from runtime metadata."""

from pathlib import Path
import json
from .main import app
from .db import meta
from sqlalchemy import UniqueConstraint
from sqlalchemy.schema import CreateTable, CreateIndex
from sqlalchemy.dialects.postgresql import dialect


def generate():
    path = Path(__file__).resolve().parents[2] / "docs"
    (path / "openapi.json").write_text(
        json.dumps(app.openapi(), indent=2), encoding="utf8"
    )
    groups = {
        "Identity and membership": "companies users memberships sessions tokens keys events outbox heartbeats",
        "People and collaboration": "employees departments customers leads tasks notes files notifications messages",
        "Stock and purchasing": "products bins movements suppliers purchases purchase_items receipts",
        "Sales and finance": "orders items history returns invoices payments expenses ledger",
        "Settlement review and controls": "expected settlements allocations cases recoveries reviews imports audit commands exports",
    }
    content = [
        "# Database schema",
        "The diagrams share entity names across domains. Mandatory and optional foreign keys are included. The dictionary below lists every physical column. PostgreSQL DDL in schema.sql is for review. Run Alembic for installation.",
    ]
    covered = set()
    for title, names in groups.items():
        content.extend(["## " + title, "```mermaid\nerDiagram"])
        lines = []
        for name in names.split():
            covered.add(name)
            t = meta.tables[name]
            lines.extend(["    " + name + " {", "        int id PK"])
            for fk in sorted(t.foreign_keys, key=lambda x: x.parent.name):
                lines.append("        int " + fk.parent.name + " FK")
            lines.append("    }")
            for fk in sorted(t.foreign_keys, key=lambda x: x.parent.name):
                lines.append(
                    "    "
                    + fk.column.table.name
                    + (" |o" if fk.parent.nullable else " ||")
                    + "--o{ "
                    + name
                    + ' : "'
                    + fk.parent.name
                    + '"'
                )
        content[-1] += "\n" + "\n".join(lines) + "\n```"
    assert covered == set(meta.tables)
    content.extend(
        [
            "## Dictionary",
            "Required fields have an asterisk. Dates are ISO business dates. Creation and update timestamps are UTC. Per-company reference uniqueness lives in the database. Application services verify tenant ownership before using foreign keys. Notes and files use an entity and record ID checked at the application boundary.",
            "| Table | Columns | Unique keys |\n| --- | --- | --- |",
        ]
    )
    sql = []
    for t in meta.sorted_tables:
        cols = ", ".join(
            "&#96;"
            + c.name
            + "&#96; "
            + str(c.type).replace(" ", "")
            + ("&#42;" if not c.nullable else "")
            for c in t.columns
        )
        constraints = ", ".join(
            " + ".join(c.name for c in con.columns)
            for con in t.constraints
            if isinstance(con, UniqueConstraint)
        )
        content[-1] += f"\n| {t.name} | {cols} | {constraints or 'Primary ID'} |"
        sql.append(str(CreateTable(t).compile(dialect=dialect())).strip() + ";")
        for idx in sorted(t.indexes, key=lambda x: x.name):
            sql.append(str(CreateIndex(idx).compile(dialect=dialect())) + ";")
    (path / "DATABASE_SCHEMA.md").write_text(
        "\n\n".join(content) + "\n", encoding="utf8"
    )
    (path / "schema.sql").write_text(
        "-- Reference DDL. Use Alembic for installation.\n" + "\n".join(sql) + "\n",
        encoding="utf8",
    )


if __name__ == "__main__":
    generate()
