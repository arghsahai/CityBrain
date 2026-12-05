"""Bounded local prototype storage. No patient records or credentials."""
from contextlib import contextmanager
import json
import os
import sqlite3
import threading
from pathlib import Path


class Store:
    def __init__(self, path=':memory:'):
        if path != ':memory:':
            target = Path(path).expanduser()
            target.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
            # Refuse symlinks and constrain new/existing database permissions.
            fd = os.open(target,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
            os.close(fd)
            os.chmod(target,0o600)
            path = str(target)
        self.lock = threading.RLock()
        self.db = sqlite3.connect(path,check_same_thread=False)
        self.db.execute('PRAGMA secure_delete=ON')
        self.db.execute('CREATE TABLE IF NOT EXISTS records (kind TEXT, id TEXT, updated REAL, body TEXT, PRIMARY KEY(kind,id))')
        self.db.commit()

    def bind_routing(self,identity):
        """Serialize first binding; incompatible/legacy data is preserved, never guessed."""
        encoded=json.dumps(identity,sort_keys=True,separators=(',',':'),allow_nan=False)
        def validate(rows):
            if len(rows)!=1 or rows[0][0]!=1:raise ValueError('ROUTING_STORE_IDENTITY_INVALID')
            try:stored=json.loads(rows[0][1])
            except (ValueError,TypeError):raise ValueError('ROUTING_STORE_IDENTITY_INVALID') from None
            if stored!=identity:raise ValueError('ROUTING_STORE_NETWORK_MISMATCH')
        with self.lock:
            if self.db.in_transaction:
                # Mission engines reuse a bound store inside the authoritative
                # transaction. Validate only; never commit or bind here.
                if not self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='routing_context'").fetchone():raise ValueError('ROUTING_BIND_REQUIRES_IDLE_STORE')
                validate(self.db.execute('SELECT id,body FROM routing_context').fetchall());return
            self.db.execute('BEGIN IMMEDIATE')
            try:
                self.db.execute('CREATE TABLE IF NOT EXISTS routing_context (id INTEGER PRIMARY KEY CHECK(id=1), body TEXT NOT NULL)')
                rows=self.db.execute('SELECT id,body FROM routing_context').fetchall()
                if rows:validate(rows)
                else:
                    if self.db.execute('SELECT 1 FROM records LIMIT 1').fetchone():raise ValueError('ROUTING_STORE_UNBOUND_DATA_REQUIRES_REVIEW')
                    self.db.execute('INSERT INTO routing_context VALUES (1,?)',(encoded,))
                self.db.commit()
            except BaseException:
                self.db.rollback();raise

    def rows(self,kind):
        with self.lock:
            return [json.loads(r[0]) for r in self.db.execute('SELECT body FROM records WHERE kind=? ORDER BY updated DESC,id',(kind,))]

    def get(self,kind,key):
        with self.lock:
            row = self.db.execute('SELECT body FROM records WHERE kind=? AND id=?',(kind,key)).fetchone()
            return json.loads(row[0]) if row else None

    @contextmanager
    def write(self):
        # RELEASE commits a standalone write, but never an enclosing mission
        # BEGIN IMMEDIATE. The savepoint also isolates a failed nested write.
        with self.lock:
            self.db.execute('SAVEPOINT citybrain_store_write')
            try:
                yield
            except BaseException:
                self.db.execute('ROLLBACK TO citybrain_store_write')
                self.db.execute('RELEASE citybrain_store_write')
                raise
            else:
                self.db.execute('RELEASE citybrain_store_write')

    def put(self,kind,key,value,now,limit=1000):
        with self.write():
            self.db.execute('INSERT OR REPLACE INTO records VALUES (?,?,?,?)',(kind,key,now,json.dumps(value,allow_nan=False)))
            self.db.execute('DELETE FROM records WHERE kind=? AND id NOT IN (SELECT id FROM records WHERE kind=? ORDER BY updated DESC,rowid DESC LIMIT ?)',(kind,kind,limit))

    def prune(self,now):
        with self.write():
            self.db.execute('DELETE FROM records WHERE updated < ?',(now-86400,))

    def delete(self,kind,key):
        with self.write():
            self.db.execute('DELETE FROM records WHERE kind=? AND id=?',(kind,key))

    def close(self):
        self.db.close()
