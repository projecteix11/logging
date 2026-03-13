from typing import Any

import httpx
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

from app.core.config import get_settings

bearer = HTTPBearer()

# Populated once at startup via init_jwks()
_jwks: dict[str, Any] = {}


async def init_jwks() -> None:
    """Fetch and cache JWKS keys at startup (called from lifespan)."""
    settings = get_settings()
    url = f"{settings.SUPABASE_URL}/auth/v1/.well-known/jwks.json"
    async with httpx.AsyncClient() as client:
        response = await client.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

    for key in data.get("keys", []):
        kid = key.get("kid")
        if kid:
            _jwks[kid] = jwt.algorithms.ECAlgorithm.from_jwk(key)


async def verify_supabase_jwt(token=Depends(bearer)) -> dict:
    try:
        header = jwt.get_unverified_header(token.credentials)
        kid = header.get("kid")
        public_key = _jwks.get(kid)
        if public_key is None:
            raise HTTPException(status_code=401, detail="Unknown token key")

        payload = jwt.decode(
            token.credentials,
            public_key,
            algorithms=["ES256"],
            audience="authenticated",
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
