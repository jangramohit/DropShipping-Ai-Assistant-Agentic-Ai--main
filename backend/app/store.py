"""Small SQLite document store with transactional business constraints."""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

def now():
    return datetime.now(timezone.utc).isoformat()

def encode(data):
    return json.dumps(data, sort_keys=True, separators=(',', ':'))

class Store:
    def __init__(self, path):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript('''
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS voices(id TEXT PRIMARY KEY, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS launches(id TEXT PRIMARY KEY, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS measurements(id TEXT PRIMARY KEY, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS campaigns(id TEXT PRIMARY KEY, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS reports(id TEXT PRIMARY KEY, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS orders(id TEXT PRIMARY KEY, run_id TEXT UNIQUE NOT NULL, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS requests(key TEXT PRIMARY KEY, fingerprint TEXT NOT NULL, run_id TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS events(key TEXT PRIMARY KEY, fingerprint TEXT NOT NULL);
            ''')
    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=15)
        db.row_factory = sqlite3.Row
        try:
            db.execute('BEGIN IMMEDIATE')
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    @staticmethod
    def get(db, table, key):
        row = db.execute(f'SELECT body FROM {table} WHERE id=?', (key,)).fetchone()
        return json.loads(row['body']) if row else None

    @staticmethod
    def put(db, table, value):
        if table == 'orders':
            db.execute('UPDATE orders SET body=? WHERE id=?', (encode(value), value['id']))
            return
        db.execute(f'INSERT INTO {table}(id,body) VALUES(?,?) ON CONFLICT(id) DO UPDATE SET body=excluded.body',
                   (value['id'], encode(value)))

    def all(self, table):
        with self.connect() as db:
            return [json.loads(r['body']) for r in db.execute(f'SELECT body FROM {table} ORDER BY rowid DESC')]


def event(run, title, detail, kind='success'):
    run['events'].append(dict(seq=len(run['events']) + 1, title=title, detail=detail, kind=kind, at=now()))
