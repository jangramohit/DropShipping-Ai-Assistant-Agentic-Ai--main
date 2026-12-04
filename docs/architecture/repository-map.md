---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend
  - frontend
  - docs
  - scripts/context
---

# Repository map

| Area | Responsibility / entry points |
|---|---|
| [backend/main.py](../../backend/main.py) | Compatibility uvicorn entry point |
| [backend/app/main.py](../../backend/app/main.py) | App factory, lifespan/worker, most HTTP routes and transactional coordination |
| [backend/app](../../backend/app) | Flat feature modules: discovery, selling, voice, launch, performance; store/domain/catalog/engine/provider/trends shared or legacy support |
| [backend/tests](../../backend/tests) | Six pytest files covering domain and API behavior with temporary SQLite and mocked providers |
| [frontend/src/index.js](../../frontend/src/index.js) | React root in StrictMode |
| [frontend/src/App.js](../../frontend/src/App.js) | Landing/workspace routing, navigation and CSS layering |
| [frontend/src](../../frontend/src) | Feature components, presentation helpers, CSS; PerformanceTracker remains in source but is not mounted |
| [frontend/e2e](../../frontend/e2e) | Five Playwright journeys, external services required |
| [frontend/public](../../frontend/public) | HTML shell and public assets |
| [docs/index.md](../index.md) | Canonical context router; existing research/plan/status retained as historical sources |
| [scripts/context](../../scripts/context) | Static references, link/metadata/plan validation, drift checks and tooling regression tests |
| [output](../../output), [outputs](../../outputs) | Pre-existing presentation/output artifacts; not required at runtime and not audited for product truth |

The Git/GitHub activity generators `1.py` and `backdated_activity.py` were removed on 2026-12-04. Their generated `.github/backdated-activity` records were already absent from the working tree. Neither script was part of application startup.

On 2026-12-04, the user authorized starting fresh Git history. The complete old `.git` directory (including legitimate and generated commits, contribution branches, index, reflogs and remote configuration) was moved outside the project to `../.dropflow-git-backups/20261204-104941-8zx9dx1e/git-data`; the adjacent `RESTORE.txt` explains recovery. A new repository was initialized on `main` with no commits or remotes. Existing working files were preserved, with metadata checked before and after initialization. The next step is to review and commit the current files, then publish to a new GitHub repository. The old history is retained only in the external backup and is not part of the new repository.

The initial snapshot was subsequently prepared on 2026-12-04 for the user-selected public repository `jangramohit/DropShipping-Ai-Assistant-Agentic-Ai--main`. It includes application source, tests, context documentation and existing PDF/presentation artifacts. The missing Copilot adapter was restored and `.DS_Store` files were excluded; dotenv credentials, local databases, dependencies and build output remain ignored. Baseline validation passed: 58 backend tests using an isolated temporary database and mocked providers (two warnings), the frontend production build, context validation and documentation drift. A common credential-pattern scan found no matches in the candidate files; it is not an exhaustive secret audit. Browser journeys and live inference were not run. No application behavior was changed for this snapshot.

Local ignored assets: backend virtual environment, backend/data runtime database, frontend/node_modules, frontend/build and test-results. No checked-in generated application code, monorepo workspace configuration, infrastructure folder or schema migration directory was found. Ownership is unknown. Most current backend/feature/test files were untracked at audit time; a future deliberate commit must include application work as well as these docs for a fresh checkout to reproduce the observed state.
