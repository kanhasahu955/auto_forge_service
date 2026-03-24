#!/usr/bin/env python3
"""Export SQL schema (DDL) from SQLAlchemy models. Run: uv run python scripts/export_sql_schema.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy.schema import CreateTable

from app.core.config import get_config
from app.core.database import get_engine
from app.models.organization import OrgMembership, Organization
from app.models.user import User

OUTPUT = Path(__file__).resolve().parent.parent / "schema" / "schema.sql"


def main():
    engine = get_engine()
    dialect = engine.dialect
    tables = [User.__table__, Organization.__table__, OrgMembership.__table__]

    statements = []
    for table in tables:
        stmt = str(CreateTable(table).compile(dialect=dialect))
        statements.append(stmt + ";\n")

    db_name = get_config().database_url.split("/")[-1].split("?")[0]
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        "-- Auto Forge Auth Service — MySQL schema (auto-generated)\n"
        f"-- Database: {db_name}\n\n"
        + "\n".join(statements),
        encoding="utf-8",
    )
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
