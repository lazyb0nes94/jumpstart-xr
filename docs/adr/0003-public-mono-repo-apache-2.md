# ADR-0003: Public mono-repo under Apache-2.0

- **Status:** accepted
- **Date:** 2026-11-24

## Context
This is a public showcase project. Reviewers must be able to read the Unity client, the backend, the art pipeline and the docs in one place, and CI must be visible.

## Decision
One public GitHub repo, `jumpstart-xr`, with `/unity`, `/backend`, `/art` and `/docs`. The licence is **Apache-2.0**: permissive, with an explicit patent grant. No paid assets are committed. Secrets come from git-ignored config.

## Consequences
- One CI configuration with path filters (Unity jobs vs backend jobs).
- Paid or restrictively licensed assets must stay out of the repo. Whatever is included is credited in `CREDITS.md`.
- The Unity `Library/` and build outputs must be ignored carefully to keep the repo small.
