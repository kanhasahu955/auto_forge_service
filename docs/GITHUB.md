# Git & GitHub (aligned with `frontends`)

This repo uses the same **conventional commits** workflow as the Nuxt monorepo in `frontends`.

## Commit format

```
<type>: <description in lowercase>
```

**Types:** `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`, `ci`

**Examples:**

- `feat: add invitation endpoint for organization service`
- `fix: handle missing jwt in auth middleware`
- `chore: bump uv lock for auth_service`

Commit messages are validated by **commitlint** via **Husky** on `git commit`.

## Interactive commits (optional)

Same as frontends:

```bash
npm install
npm run commit
```

## First push to GitHub

1. Create a new empty repository on GitHub (e.g. `auto_forge_backend`).
2. From this `backend` folder:

```bash
git init
git branch -m main
git add -A
git commit -m "chore: initial backend monorepo"
git remote add origin git@github.com:<you>/<repo>.git
git push -u origin main
```

## Install hooks after clone

```bash
npm install
```

`npm install` runs `prepare` → Husky so `commit-msg` hooks are active.
# troubleshooting
