# API Architecture — Modular Microservices

**Principles**: Modular • Scalable • OOP • Secure • Single-route • Isolated & Reusable

## Layout

```
app/
├── core/                    # Shared infrastructure
│   ├── security.py          # JWT create/verify
│   ├── exceptions.py        # AppError, NotFound, Unauthorized, etc.
│   └── dependencies.py      # get_current_user, get_current_user_optional
├── modules/                 # Domain modules (isolated)
│   ├── base.py              # BaseModule abstract class
│   ├── health/
│   │   ├── routes.py        # Single route per action
│   │   ├── service.py       # Business logic
│   │   └── schema.py        # Pydantic models
│   └── users/
│       ├── routes.py
│       ├── service.py
│       ├── repository.py    # Data access (swappable)
│       └── schema.py
├── graphql/                 # Strawberry schema
└── main.py                  # App factory, module registration
```

## Module Pattern

Each module is **isolated** and **reusable**:

| Layer        | Responsibility              | Example                |
|-------------|-----------------------------|------------------------|
| `routes.py` | Single route per action     | `POST /users/register` |
| `service.py`| Business logic (OOP)        | `UserService.create_user()` |
| `repository.py` | Data access (abstract)   | `UserRepository`, `InMemoryUserRepository` |
| `schema.py` | Request/response validation | `UserCreate`, `UserResponse` |

## Security

- **JWT**: `create_access_token`, `verify_token` in `core/security.py`
- **Dependencies**: `get_current_user` (required), `get_current_user_optional`
- **Config**: `API_JWT_SECRET`, `API_JWT_EXPIRE_MINUTES`
- **Password**: bcrypt hashing in `repository`

## Adding a New Module

1. Create `app/modules/<name>/` with `routes.py`, `service.py`, `schema.py`
2. Add router to `app/modules/__init__.py` in `ROUTERS`
3. Routes are auto-mounted under `{api_prefix}/<module_prefix>`

## Single Routes

- `GET /api/v1/health`
- `POST /api/v1/users/register`
- `POST /api/v1/users/login`
- `GET /api/v1/users/me` (auth required)
- `GET /api/v1/users/{id}`
