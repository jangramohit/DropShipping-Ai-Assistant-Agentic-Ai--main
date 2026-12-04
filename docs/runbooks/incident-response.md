---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend
  - frontend
---

# Local incident and recovery procedure

Operational owner/contact is unknown. There is no on-call system. The following procedure is source-informed guidance; no backup restore or credential rotation was performed in bootstrap.

If the API becomes unintentionally reachable by others, stop the owned process first and preserve logs privately. Rebind to loopback before restarting. All API data/mutations lack authentication. Record scope/timing and affected record types without copying private contents into the repository.

If a key may be exposed, revoke/rotate it in the provider account, update only server configuration, restart the API and validate using an explicitly authorized request. Removing text from source or adding ignore rules does not revoke it or remove Git history. Use a redacting scan to assess the tracked frontend dotenv and historical credential note. Do not rewrite history or remove tracked files without a separate reviewed change.

If storage appears corrupt or missing:

1. Stop all owned processes using the database; confirm the configured DATABASE_PATH without dumping records.
2. Preserve the database and any `-wal`/`-shm` companions together in a private location; do not copy only a live main file, delete journal files or run repair SQL against the sole original.
3. Work on a disposable copy. With no process writing to it, open using Python sqlite3 and run `PRAGMA integrity_check`; require `ok` before attempting normal startup. Opening a copy may recover WAL state, so retain the untouched original set.
4. Start exactly one compatible API against the copy, in explicit demo mode/empty provider key for synthetic diagnosis. Startup mutates RUNNING queue states and can resume processing; do not use sensitive production records for a demo exercise or export them.
5. For actual restoration, choose a known good consistent backup and validate compatible code/document shapes before swapping paths while services are stopped. Retain current data until recovery is confirmed. Backup location, cadence and retention are not established.

Provider outage: saved records remain readable; failed jobs can be manually retried once service recovers. Do not secretly substitute demo results for failed live inference. Queue outage: follow [troubleshooting](troubleshooting.md); restarting may repeat inference and no external purchase reconciliation is implemented. Commerce is simulated, so there is no real supplier-payment recovery procedure to execute.
