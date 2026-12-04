# Context tools

Run with Python 3.10+ (verified in Python 3.13.5), using only the standard library. Paths resolve relative to these scripts, so execution does not require a specific working directory. Commands below assume repository root:

```sh
python3 scripts/context/refresh-generated-context
python3 scripts/context/validate-context
python3 scripts/context/check-documentation-drift
python3 scripts/context/validate-context --audit
python3 -m unittest discover -s scripts/context -p 'test_*.py'
```

Refresh writes only four files under docs/generated, deterministically. It parses Python AST for declared app/voice routes, SQLite initialization SQL, static environment reads and imports; reads frontend JS static imports/env accesses and dependency manifests; reads names only from backend/.env.example. It never imports the app, reads local dotenv values/runtime databases, runs code or makes network requests. Source fingerprints detect changes even when the visible inventory stays the same.

Validation checks required entry points, local Markdown links/heading anchors/reference links, path-shaped inline references, metadata path lists, a deliberately restricted frontmatter format, plan lifecycle/sections, duplicate ADR IDs, replacement metadata for deprecated docs, concise adapters and selected code boundaries. Exits nonzero on errors. Use simple inline links with whitespace-free URLs or angle brackets; frontmatter supports scalar `key: value` and two-space dash lists, not general YAML. Document headings are checked with a simple GitHub-style slug approximation.

Scope: root Markdown, docs tree, backend/frontend AGENTS, frontend README, these scripts' README and Copilot adapter. The generated Git activity files are excluded because they are not project guidance. External link availability, arbitrary Markdown/HTML constructs, non-path inline code, semantic accuracy, stale dates and ownership are human review responsibilities. Historical docs are checked for links but their prose/commands remain explicitly historical.

Boundary checks reject production backend imports of tests, relative browser imports outside frontend/src and provider credential identifiers in browser JS. They are not full Python/JS dependency resolution or secret scanning. Generated API docs are route inventories, not complete schemas. If routing/storage/import conventions change, update this generator and fixtures in the same task; runtime FastAPI OpenAPI remains the detailed schema source.

There was no CI pipeline to extend. A future CI job can run audit and unittest with Python only, without installing application dependencies or credentials. [Gardening protocol](../../docs/engineering/context-maintenance.md) describes the human review step.
