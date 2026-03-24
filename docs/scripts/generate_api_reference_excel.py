#!/usr/bin/env python3
"""
Generate API_REFERENCE.xlsx:
- One sheet per service (Auth, Organization)
- Two sections per sheet: REST API and GraphQL
- Color-coded, formatted, manageable columns
"""

import csv
from pathlib import Path

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    print("Install openpyxl: pip install openpyxl")
    raise SystemExit(1)

DOCS_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = DOCS_DIR / "API_REFERENCE_COMPLETE.csv"
OUT_PATH = DOCS_DIR / "API_REFERENCE.xlsx"

# Column order: Tag, Operation, Request Method, Request Type, Request URL, Headers,
# Request Body, Request Params, Request Form Type, Upload Type, Status, Response Body, Response Error
COLUMNS = [
    "Tag",
    "Operation",
    "Request Method",
    "Request Type",
    "Request URL",
    "Headers",
    "Request Body",
    "Request Params",
    "Request Form Type",
    "Upload Type",
    "Status",
    "Response Body",
    "Response Error",
]

# Section colors
REST_HEADER_FILL = PatternFill(start_color="2E7D32", end_color="2E7D32", fill_type="solid")  # Green
REST_HEADER_FONT = Font(bold=True, color="FFFFFF", size=12)
REST_ROW_FILL = PatternFill(start_color="E8F5E9", end_color="E8F5E9", fill_type="solid")  # Light green

GRAPHQL_HEADER_FILL = PatternFill(start_color="6A1B9A", end_color="6A1B9A", fill_type="solid")  # Purple
GRAPHQL_HEADER_FONT = Font(bold=True, color="FFFFFF", size=12)
GRAPHQL_ROW_FILL = PatternFill(start_color="F3E5F5", end_color="F3E5F5", fill_type="solid")  # Light purple

COL_HEADER_FILL = PatternFill(start_color="37474F", end_color="37474F", fill_type="solid")  # Dark gray
COL_HEADER_FONT = Font(bold=True, color="FFFFFF", size=10)

# Method colors
METHOD_COLORS = {
    "GET": PatternFill(start_color="1B5E20", end_color="1B5E20", fill_type="solid"),
    "POST": PatternFill(start_color="0D47A1", end_color="0D47A1", fill_type="solid"),
    "PATCH": PatternFill(start_color="E65100", end_color="E65100", fill_type="solid"),
    "PUT": PatternFill(start_color="F57C00", end_color="F57C00", fill_type="solid"),
    "DELETE": PatternFill(start_color="B71C1C", end_color="B71C1C", fill_type="solid"),
}

# Status colors
STATUS_SUCCESS_FILL = PatternFill(start_color="C8E6C9", end_color="C8E6C9", fill_type="solid")  # Light green
STATUS_ERROR_FILL = PatternFill(start_color="FFECB3", end_color="FFECB3", fill_type="solid")  # Amber
STATUS_CLIENT_FONT = Font(color="B8860B")

TAG_FILL = PatternFill(start_color="B0BEC5", end_color="B0BEC5", fill_type="solid")  # Gray
TAG_FONT = Font(bold=True)

THIN = Side(style="thin")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

AUTH_TAG_ORDER = ["Health", "Auth", "Admin"]
ORG_TAG_ORDER = ["Health", "Organizations", "Activities", "Organization Flow"]


def load_csv_rows():
    rows = []
    with open(CSV_PATH, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            svc = (r.get("Service") or "").strip()
            tag = (r.get("Tag") or "").strip()
            if not svc or not tag:
                continue
            rows.append(dict(r))
    return rows


def group_by_service_and_type(rows):
    by_service = {}
    for r in rows:
        svc = r["Service"]
        api_type = r.get("API Type", "REST")
        if svc not in by_service:
            by_service[svc] = {"REST": [], "GraphQL": []}
        bucket = "GraphQL" if api_type == "GraphQL" else "REST"
        by_service[svc][bucket].append(r)
    return by_service


def row_to_cols(r):
    method = r.get("Request Method", "")
    status = r.get("Response Error Codes", "")
    if not status:
        status = "200"
    return [
        r.get("Tag", ""),
        r.get("Operation", ""),
        method,
        r.get("Request Content-Type", "") or "application/json",
        r.get("Request URL", ""),
        r.get("Request Headers", ""),
        r.get("Request Body", ""),
        r.get("Request Query Params", ""),
        r.get("Request Content-Type", "") or "application/json",
        "N/A",  # Upload Type - not used for these APIs
        status,
        r.get("Response 200 Body", ""),
        r.get("Response Error Body", ""),
    ]


def write_section(ws, start_row, section_name, section_fill, section_font, rows, row_fill):
    """Write a section (REST or GraphQL) with header and data rows."""
    # Section header
    ws.merge_cells(start_row=start_row, start_column=1, end_row=start_row, end_column=len(COLUMNS))
    cell = ws.cell(row=start_row, column=1, value=f"  {section_name}")
    cell.fill = section_fill
    cell.font = section_font
    cell.alignment = Alignment(horizontal="left", vertical="center")
    for c in range(1, len(COLUMNS) + 1):
        ws.cell(row=start_row, column=c).border = BORDER
    start_row += 1

    # Column headers
    for col, h in enumerate(COLUMNS, start=1):
        cell = ws.cell(row=start_row, column=col, value=h)
        cell.fill = COL_HEADER_FILL
        cell.font = COL_HEADER_FONT
        cell.border = BORDER
        cell.alignment = Alignment(horizontal="center", wrap_text=True, vertical="center")
    start_row += 1

    # Data rows
    for r in rows:
        data = row_to_cols(r)
        for col, val in enumerate(data, start=1):
            cell = ws.cell(row=start_row, column=col, value=val)
            cell.border = BORDER
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            cell.fill = row_fill

            # Tag column - gray
            if col == 1:
                cell.fill = TAG_FILL
                cell.font = TAG_FONT

            # Request Method - color by method
            if col == 3 and val:
                m = val.upper()
                if m in METHOD_COLORS:
                    cell.fill = METHOD_COLORS[m]
                    cell.font = Font(bold=True, color="FFFFFF")

            # Status - green for 200, amber for errors
            if col == 11 and val:
                if "200" in str(val) and "4" not in str(val) and "5" not in str(val):
                    cell.fill = STATUS_SUCCESS_FILL
                elif val != "200":
                    cell.fill = STATUS_ERROR_FILL

        start_row += 1

    return start_row


def write_sheet(ws, service_name, by_type):
    rest_rows = by_type.get("REST", [])
    graphql_rows = by_type.get("GraphQL", [])

    # Sort REST by tag order
    tag_order = AUTH_TAG_ORDER if service_name == "Auth" else ORG_TAG_ORDER
    rest_sorted = []
    for tag in tag_order:
        rest_sorted.extend([r for r in rest_rows if r.get("Tag") == tag])
    rest_sorted.extend([r for r in rest_rows if r.get("Tag") not in tag_order])

    # Sort GraphQL: queries first, then mutations
    gq_queries = [r for r in graphql_rows if "mutation" not in (r.get("Operation") or "").lower()]
    gq_mutations = [r for r in graphql_rows if "mutation" in (r.get("Operation") or "").lower()]
    graphql_sorted = gq_queries + gq_mutations

    row = 1

    # REST API section
    row = write_section(ws, row, "REST API", REST_HEADER_FILL, REST_HEADER_FONT, rest_sorted, REST_ROW_FILL)
    row += 2  # spacer

    # GraphQL section
    write_section(ws, row, "GraphQL", GRAPHQL_HEADER_FILL, GRAPHQL_HEADER_FONT, graphql_sorted, GRAPHQL_ROW_FILL)

    # Column widths
    widths = [10, 18, 8, 16, 42, 35, 45, 22, 18, 10, 12, 50, 35]
    for col, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(col)].width = min(60, max(8, w))

    ws.freeze_panes = ws["A2"]


def main():
    rows = load_csv_rows()
    by_service = group_by_service_and_type(rows)

    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    for service_name in ["Auth", "Organization"]:
        if service_name not in by_service:
            continue
        ws = wb.create_sheet(title=service_name[:31])
        write_sheet(ws, service_name, by_service[service_name])

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT_PATH)
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
