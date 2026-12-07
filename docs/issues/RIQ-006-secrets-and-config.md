# RIQ-006 — Keep local credentials out of source control

**Priority:** High  
**Area:** Security / configuration  
**Status:** Mitigated in v1 package; verify and rotate if exposed

## Evidence

The supplied source archive contains a local `.env` file. The original `.gitignore` already lists `.env`, but the file was present in the archive.

## Risk

If a real database URL/password is committed or shared, an unauthorized person may access the database.

## v1 handling

- The real `.env` file is excluded from the v1 package.
- `.env.example` contains a placeholder connection string only.
- `.gitignore` explicitly excludes `.env` and `.env.*`, while allowing `.env.example`.

## Required action

If the original `.env` was ever pushed to a remote repository or shared publicly, rotate the database password/credentials. Removing the file in a later commit does not erase it from Git history.

## Acceptance criteria

No real credentials appear in repository files, history, logs, or screenshots.
