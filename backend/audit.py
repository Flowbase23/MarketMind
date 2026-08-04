import json, re, sqlite3
from datetime import datetime, timezone
from typing import Protocol
class AuditRepository(Protocol):
    def append(self, event: dict) -> None: ...
    def list(self) -> list[dict]: ...
def redact(value):
    if isinstance(value, dict): return {k: ('[REDACTED]' if re.search(r'(secret|token|key|authorization|payload)', k, re.I) else redact(v)) for k,v in value.items()}
    if isinstance(value, list): return [redact(v) for v in value]
    return value
class SQLiteAuditRepository:
    def __init__(self, path=None):
        import os
        path = path or os.getenv('AUDIT_DB_PATH','audit.db')
        self.db=sqlite3.connect(path, check_same_thread=False); self.db.execute('CREATE TABLE IF NOT EXISTS audit_events (id INTEGER PRIMARY KEY, timestamp TEXT NOT NULL, event TEXT NOT NULL)'); self.db.commit()
    def append(self,event): self.db.execute('INSERT INTO audit_events(timestamp,event) VALUES (?,?)',(datetime.now(timezone.utc).isoformat(),json.dumps(redact(event)))); self.db.commit()
    def list(self): return [json.loads(x[0]) for x in self.db.execute('SELECT event FROM audit_events ORDER BY id')]
class MemoryAuditRepository:
    def __init__(self): self.events=[]
    def append(self,event): self.events.append(redact(event))
    def list(self): return list(self.events)
