# GraphQL — .graphql Files

SDL and reference files for the Organization Service GraphQL API.

---

## Files

| File | Description |
|------|-------------|
| **schema.graphql** | Schema definition (SDL). Regenerate: `uv run python scripts/export_schema.py` |
| **examples.graphql** | Example queries and mutations for Playground |

---

## Endpoint

**POST** `http://localhost:8007/api/v1/organizations/graphql`  
**GET** (Playground) `http://localhost:8007/api/v1/organizations/graphql`

---

## Python Implementation

Resolvers, types, and router live in `app/graphql_config/`:

- `types.py` — Strawberry types and inputs
- `queries.py` — Query resolvers
- `mutations.py` — Mutation resolvers
- `schema.py` — Schema composition
- `router.py` — FastAPI GraphQL router
- `context.py` — DB session context
