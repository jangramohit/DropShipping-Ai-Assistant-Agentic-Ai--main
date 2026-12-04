---
status: generated
owner: unknown
---

# SQLite schema inventory

Generated; do not edit manually. Refresh from repository root with `python3 scripts/context/refresh-generated-context`.

Source fingerprint: `6cf65396cdddff79e148479fda897900e57703264fb368601a9a656ffa28e071`. No application imports, local dotenv values, runtime databases or network calls are used.

Source: [backend/app/store.py](../../backend/app/store.py). Document body fields are application JSON, not SQL columns. No migration ledger is declared here.

## voices

```sql
CREATE TABLE voices(id TEXT PRIMARY KEY, body TEXT NOT NULL);
```

## launches

```sql
CREATE TABLE launches(id TEXT PRIMARY KEY, body TEXT NOT NULL);
```

## measurements

```sql
CREATE TABLE measurements(id TEXT PRIMARY KEY, body TEXT NOT NULL);
```

## campaigns

```sql
CREATE TABLE campaigns(id TEXT PRIMARY KEY, body TEXT NOT NULL);
```

## reports

```sql
CREATE TABLE reports(id TEXT PRIMARY KEY, body TEXT NOT NULL);
```

## runs

```sql
CREATE TABLE runs(id TEXT PRIMARY KEY, body TEXT NOT NULL);
```

## orders

```sql
CREATE TABLE orders(id TEXT PRIMARY KEY, run_id TEXT UNIQUE NOT NULL, body TEXT NOT NULL);
```

## requests

```sql
CREATE TABLE requests(key TEXT PRIMARY KEY, fingerprint TEXT NOT NULL, run_id TEXT NOT NULL);
```

## events

```sql
CREATE TABLE events(key TEXT PRIMARY KEY, fingerprint TEXT NOT NULL);
```

