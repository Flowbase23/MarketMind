"""Small bearer-token RBAC provider. Production should replace this with an OIDC gateway."""
import os, json
from dataclasses import dataclass
from fastapi import Header, HTTPException

@dataclass(frozen=True)
class Actor: name: str; role: str
class Auth:
    def __init__(self, raw=None):
        raw = os.getenv('MARKETMIND_AUTH_TOKENS') if raw is None else raw
        try: self.tokens = json.loads(raw) if raw else {}
        except json.JSONDecodeError: self.tokens = {}
    def require(self, authorization: str|None, allowed: set[str]):
        if not self.tokens: raise HTTPException(503, 'authentication is not configured; request denied')
        if not authorization or not authorization.startswith('Bearer '): raise HTTPException(401, 'bearer token required')
        token=authorization[7:]; role=self.tokens.get(token)
        if role not in {'read-only','operator','admin'}: raise HTTPException(401, 'invalid credentials')
        if role not in allowed and not (role=='admin' and 'operator' in allowed): raise HTTPException(403, 'insufficient role')
        return Actor(token[:8], role)

def actor(auth: str|None, allowed: set[str], provider: Auth): return provider.require(auth, allowed)
