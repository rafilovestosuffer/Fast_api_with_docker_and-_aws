"""
API key authentication dependency.
Pass the key via the X-API-Key request header.
Set API_KEY in your .env file.
"""

from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader
from core.config import get_settings

settings = get_settings()

api_key_header = APIKeyHeader(name=settings.API_KEY_HEADER, auto_error=False)


async def verify_api_key(key: str = Security(api_key_header)) -> str:
    if key != settings.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key. Pass it via the X-API-Key header.",
        )
    return key
