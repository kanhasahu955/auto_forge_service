"""Formatted SQLAlchemy/database exception handling — user-friendly messages and fix hints.

Usage:
    - In exception middleware: add_exception_handler(SQLAlchemyError, database_exception_handler)
    - In lifespan/startup: info = format_database_error(exc); log with info.code, info.message, info.fix_hints
    - Reusable across auth, question, assessment, and other services that use SQLAlchemy.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sqlalchemy.exc import (
    DBAPIError,
    IntegrityError,
    OperationalError,
    ProgrammingError,
    StatementError,
)


@dataclass
class DatabaseErrorInfo:
    """Structured database error response."""

    code: str
    message: str
    fix_hints: list[str]
    raw_error: str | None = None
    http_status: int = 500


def _extract_mysql_error_code(exc: BaseException) -> int | None:
    """Extract MySQL error code from SQLAlchemy/DBAPI exception."""
    # SQLAlchemy wraps: exc.orig is the DB-API exception
    source = getattr(exc, "orig", exc)
    args = getattr(source, "args", ())
    if args and isinstance(args[0], int):
        return args[0]
    return None


def _extract_raw_message(exc: BaseException) -> str:
    """Get the raw error message string."""
    source = getattr(exc, "orig", exc)
    return str(source)


def format_database_error(exc: Exception) -> DatabaseErrorInfo:
    """
    Format SQLAlchemy/DBAPI database errors into user-friendly messages with fix hints.

    Handles: connection failures, access denied, unknown database, FK constraints,
    unique constraints, table schema mismatches, and generic errors.
    """
    # Unwrap StatementError to get the underlying DBAPI error
    if isinstance(exc, StatementError) and exc.orig is not None:
        return format_database_error(exc.orig)

    raw = _extract_raw_message(exc)
    code = _extract_mysql_error_code(exc)

    if isinstance(exc, OperationalError):
        return _format_operational_error(exc, raw, code)
    if isinstance(exc, IntegrityError):
        return _format_integrity_error(exc, raw, code)
    if isinstance(exc, ProgrammingError):
        return _format_programming_error(exc, raw, code)
    if isinstance(exc, DBAPIError):
        return _format_dbapi_error(exc, raw, code)

    # Handle raw DB-API exceptions (e.g. pymysql.err.OperationalError from StatementError.orig)
    exc_name = type(exc).__name__
    if "OperationalError" in exc_name:
        return _format_operational_error(exc, raw, code)
    if "IntegrityError" in exc_name:
        return _format_integrity_error(exc, raw, code)
    if "ProgrammingError" in exc_name:
        return _format_programming_error(exc, raw, code)

    return DatabaseErrorInfo(
        code="DATABASE_ERROR",
        message="An unexpected database error occurred.",
        fix_hints=["Check application logs for details.", "Verify database is running and accessible."],
        raw_error=raw,
    )


def _format_operational_error(exc: OperationalError, raw: str, code: int | None) -> DatabaseErrorInfo:
    """Format OperationalError (connection, server, etc.)."""
    raw_lower = raw.lower()

    # MySQL 2003 / 2006: Connection refused
    if code in (2003, 2006) or "can't connect" in raw_lower or "connection refused" in raw_lower:
        return DatabaseErrorInfo(
            code="DATABASE_CONNECTION_REFUSED",
            message="Cannot connect to the database server.",
            fix_hints=[
                "Ensure MySQL is running: mysql.server start or docker start <mysql-container>",
                "Check DATABASE_URL / API_DATABASE_URL in .env — host and port (default 3306)",
                "If using Docker, use host.docker.internal or the container name for host",
            ],
            raw_error=raw,
            http_status=503,
        )

    # MySQL 1045: Access denied
    if code == 1045 or "access denied" in raw_lower:
        return DatabaseErrorInfo(
            code="DATABASE_ACCESS_DENIED",
            message="Database access denied — invalid username or password.",
            fix_hints=[
                "Check DATABASE_URL in .env: mysql+aiomysql://user:password@host:port/dbname",
                "Verify MySQL user has privileges: GRANT ALL ON database.* TO 'user'@'host'",
                "Ensure password has no special characters that need URL encoding",
            ],
            raw_error=raw,
            http_status=503,
        )

    # MySQL 1049: Unknown database
    if code == 1049 or "unknown database" in raw_lower:
        return DatabaseErrorInfo(
            code="DATABASE_NOT_FOUND",
            message="The database does not exist.",
            fix_hints=[
                "Create the database: CREATE DATABASE auto_forge CHARACTER SET utf8mb4;",
                "Check DATABASE_URL — the database name in the URL must exist",
            ],
            raw_error=raw,
            http_status=503,
        )

    # MySQL 3780: FK column type incompatibility
    if code == 3780 or "incompatible" in raw_lower and "foreign key" in raw_lower:
        return DatabaseErrorInfo(
            code="DATABASE_SCHEMA_MISMATCH",
            message="Foreign key column types are incompatible between tables.",
            fix_hints=[
                "This usually happens when services share a DB with different schemas (e.g. auth uses CHAR(36) for org id, another uses BIGINT).",
                "Align model definitions: ensure organization_id and organizations.id use the same type (CHAR(36) for UUID, or BIGINT for int).",
                "If tables already exist with wrong types, drop and recreate: DROP TABLE activities; (then restart service to run create_all).",
                "See docs: shared database schema alignment between auth and organization services.",
            ],
            raw_error=raw,
            http_status=500,
        )

    # MySQL 1050: Table already exists
    if code == 1050 or "already exists" in raw_lower and "table" in raw_lower:
        return DatabaseErrorInfo(
            code="DATABASE_TABLE_EXISTS",
            message="Table already exists (migration/schema conflict).",
            fix_hints=[
                "If upgrading schema, run migrations instead of create_all.",
                "Or drop the table and restart: DROP TABLE <table_name>; (data will be lost).",
            ],
            raw_error=raw,
            http_status=500,
        )

    # Generic OperationalError
    return DatabaseErrorInfo(
        code="DATABASE_OPERATIONAL_ERROR",
        message="A database operation failed.",
        fix_hints=[
            "Check that MySQL is running and the database exists.",
            "Verify .env DATABASE_URL is correct.",
            f"Technical detail: {raw[:200]}",
        ],
        raw_error=raw,
        http_status=503,
    )


def _format_integrity_error(exc: IntegrityError, raw: str, code: int | None) -> DatabaseErrorInfo:
    """Format IntegrityError (FK, unique, not null)."""
    raw_lower = raw.lower()

    # MySQL 1062: Duplicate entry
    if code == 1062 or "duplicate entry" in raw_lower or "unique constraint" in raw_lower:
        return DatabaseErrorInfo(
            code="DATABASE_DUPLICATE_ENTRY",
            message="A duplicate value was inserted (unique constraint violated).",
            fix_hints=[
                "Check that the value for the unique column (e.g. slug, email) does not already exist.",
                "Use a different value or update the existing row instead of inserting.",
            ],
            raw_error=raw,
            http_status=409,
        )

    # MySQL 1452, 1216: FK constraint — cannot add child
    if code in (1452, 1216) or "cannot add" in raw_lower or "foreign key constraint" in raw_lower:
        return DatabaseErrorInfo(
            code="DATABASE_FOREIGN_KEY_VIOLATION",
            message="Referenced record does not exist (foreign key constraint failed).",
            fix_hints=[
                "Ensure the referenced record exists first (e.g. create Organization before Activity).",
                "Check that organization_id, assessment_id, etc. point to valid existing rows.",
            ],
            raw_error=raw,
            http_status=400,
        )

    # MySQL 1217: Cannot delete parent (child exists)
    if code == 1217 or "cannot delete" in raw_lower:
        return DatabaseErrorInfo(
            code="DATABASE_FOREIGN_KEY_RESTRICT",
            message="Cannot delete: related records exist.",
            fix_hints=[
                "Delete or reassign child records first, then delete the parent.",
                "Or use CASCADE in the relationship if appropriate.",
            ],
            raw_error=raw,
            http_status=400,
        )

    # Generic IntegrityError
    return DatabaseErrorInfo(
        code="DATABASE_INTEGRITY_ERROR",
        message="Data integrity constraint violated.",
        fix_hints=[
            "Check that required fields are provided and references are valid.",
            f"Technical detail: {raw[:200]}",
        ],
        raw_error=raw,
        http_status=400,
    )


def _format_programming_error(exc: ProgrammingError, raw: str, code: int | None) -> DatabaseErrorInfo:
    """Format ProgrammingError (syntax, wrong args)."""
    return DatabaseErrorInfo(
        code="DATABASE_PROGRAMMING_ERROR",
        message="Database query or statement error.",
        fix_hints=[
            "This may indicate a bug in the application or migration.",
            "Check the query/statement being executed.",
            f"Technical detail: {raw[:300]}",
        ],
        raw_error=raw,
        http_status=500,
    )


def _format_dbapi_error(exc: DBAPIError, raw: str, code: int | None) -> DatabaseErrorInfo:
    """Format generic DBAPIError."""
    return DatabaseErrorInfo(
        code="DATABASE_ERROR",
        message="A database error occurred.",
        fix_hints=[
            "Verify database is running and accessible.",
            "Check .env for correct DATABASE_URL.",
            f"Technical detail: {raw[:200]}",
        ],
        raw_error=raw,
    )


def build_error_response(info: DatabaseErrorInfo, trace_id: str | None = None) -> dict[str, Any]:
    """Build JSON-serializable error response for API."""
    return {
        "success": False,
        "message": info.message,
        "code": info.code,
        "fix_hints": info.fix_hints,
        "trace_id": trace_id,
        "detail": info.raw_error if info.raw_error else None,
    }
