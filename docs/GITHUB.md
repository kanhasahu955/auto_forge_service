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

## Troubleshooting

### Always work inside `backend/`

This folder is its **own** Git repo (like `frontends/`). Run all commands from here:

```bash
cd path/to/bakerywala_v2/backend
git status
```

Do **not** use a second Git repo in the parent folder (`bakerywala_v2/.git`) — it conflicts with `backend/.git` and breaks `git add` / commits.

### `git commit` fails on commitlint

1. Run `npm install` in `backend` so `node_modules/.bin/commitlint` exists.
2. Use a valid message: `feat: description` (type + lowercase description). Or run `npm run commit`.
3. To bypass hooks once (not recommended): `HUSKY=0 git commit -m "..."`.

### Push denied or no remote

```bash
git remote -v
git remote add origin git@github.com:<user>/<repo>.git
git push -u origin main
```

### `fatal: could not read Username for 'https://github.com': Device not configured`

HTTPS needs a username + **Personal Access Token** (GitHub no longer accepts account passwords for Git). In a terminal or IDE without a credential helper, Git cannot ask for them.

**Option A — SSH (recommended)** — add an [SSH key](https://docs.github.com/en/authentication/connecting-to-github-with-ssh) to GitHub, then:

```bash
cd backend
git remote set-url origin git@github.com:kanhasahu955/auto_forge_service.git
git push -u origin main
```

**Option B — HTTPS + token** — create a [fine-grained or classic PAT](https://github.com/settings/tokens), then push from a normal terminal; when prompted, username is your GitHub username, password is the token. Or:

```bash
git config --global credential.helper osxkeychain   # macOS: store token in Keychain after first successful auth
```

**Option C** — use [GitHub CLI](https://cli.github.com/): `gh auth login`, then `git push`.
