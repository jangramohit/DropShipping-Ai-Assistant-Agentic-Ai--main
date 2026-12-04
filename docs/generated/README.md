# Generated references

Run `python3 scripts/context/refresh-generated-context` from repository root. Never hand-edit the four generated files:

- [API routes](api-reference.md): static handler inventory and typed request parameters; runtime OpenAPI holds full schemas.
- [Database schema](database-schema.md): CREATE TABLE definitions from Store; JSON record semantics remain in feature code.
- [Environment names](environment-reference.md): source usage and example variable names only, never secret values.
- [Dependency inventory](dependency-graph.md): direct manifest declarations and static module imports.

Generation is deterministic and does not import/run the application. Source fingerprints expose drift; `python3 scripts/context/check-documentation-drift` compares without writing. Limits are documented in [tooling](../../scripts/context/README.md). Update behavior documentation alongside regenerated inventories; generation cannot validate product claims.
