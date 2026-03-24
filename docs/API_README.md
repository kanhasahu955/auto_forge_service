# API Reference Documentation

## Excel format (one workbook, one sheet per service)

### Generate `API_REFERENCE.xlsx`

**Option 1 – Shell script (no make required):**
```bash
cd backend
bash docs/scripts/generate_api_excel.sh
```

**Option 2 – Make:**
```bash
cd backend
make api-docs-excel
```

**Option 3 – Direct Python:**
```bash
cd backend
pip install openpyxl   # or: python3 -m pip install openpyxl
python docs/scripts/generate_api_reference_excel.py   # or: python3 ...
```

Creates `docs/API_REFERENCE.xlsx` with:

- **Auth** sheet | **Organization** sheet (one per service)
- **Two sections per sheet**: REST API (green theme) and GraphQL (purple theme)
- **Color-coded columns**:
  - **Tag** — Gray
  - **Request Method** — GET (green), POST (blue), PATCH (orange), DELETE (red)
  - **Status** — 200 (light green), errors (amber)
  - **REST rows** — Light green background
  - **GraphQL rows** — Light purple background

### Columns

| Column | Description |
|--------|-------------|
| Tag | Health, Auth, Organizations, etc. |
| Operation | Short description |
| Request Method | GET, POST, PATCH, DELETE |
| Request Type | Content-Type (e.g. application/json) |
| Request URL | Full path |
| Headers | Authorization, Content-Type, etc. |
| Request Body | JSON body |
| Request Params | Query parameters |
| Request Form Type | application/json, multipart/form-data |
| Upload Type | N/A or File |
| Status | 200, 4xx, 5xx |
| Response Body | Success JSON |
| Response Error | Error JSON |

### Option B: Per-service CSVs (no dependencies)

| File | Import as sheet |
|------|-----------------|
| `API_REFERENCE_Auth.csv` | Auth |
| `API_REFERENCE_Organization.csv` | Organization |

**Excel:** Data → From Text/CSV → select file → Load.
