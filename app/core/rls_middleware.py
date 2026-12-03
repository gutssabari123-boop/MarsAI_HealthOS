import re
from typing import Optional
from fastapi import Depends, Header, HTTPException, Request, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

try:
    from app.database import get_db
except ImportError:
    try:
        from app.db import get_db
    except ImportError:
        try:
            from app.core.database import get_db
        except ImportError:
            get_db = None

SAFE_IDENTIFIER = re.compile(r"^[a-zA-Z0-9_.-]+$")


class ZeroTrustRlsMiddleware(BaseHTTPMiddleware):
    EXEMPT_PATHS = {"/", "/docs", "/redoc", "/openapi.json", "/health"}

    async def dispatch(self, request: Request, call_next):
        if request.method == "OPTIONS" or request.url.path in self.EXEMPT_PATHS:
            return await call_next(request)

        if request.url.path.startswith("/api/v1"):
            tenant_id = (request.headers.get("X-Tenant-ID") or "tenant-cardio-neuro-01").strip()
            rls_policy = (request.headers.get("X-RLS-Policy") or "rls_attending_full_read_write").strip()

            if not SAFE_IDENTIFIER.match(tenant_id):
                print(f"[RLS BLOCK] Invalid X-Tenant-ID: {tenant_id!r}")
                return JSONResponse(
                    status_code=status.HTTP_403_FORBIDDEN,
                    content={"detail": f"Invalid Zero-Trust Tenant Enclave ID: {tenant_id}"},
                )

            if not SAFE_IDENTIFIER.match(rls_policy):
                print(f"[RLS BLOCK] Invalid X-RLS-Policy: {rls_policy!r}")
                return JSONResponse(
                    status_code=status.HTTP_403_FORBIDDEN,
                    content={"detail": f"Invalid PostgreSQL RLS policy: {rls_policy}"},
                )

            if "auditor" in rls_policy.lower() and request.method in {"POST", "PUT", "PATCH", "DELETE"}:
                if not request.url.path.endswith("/rag/chat"):
                    return JSONResponse(
                        status_code=status.HTTP_403_FORBIDDEN,
                        content={"detail": "Write blocked by read-only auditor RLS policy"},
                    )

            request.state.tenant_id = tenant_id
            request.state.rls_policy = rls_policy

        response = await call_next(request)
        response.headers["X-Enclave-RLS"] = getattr(request.state, "rls_policy", "unscoped")
        return response


def apply_zero_trust_rls(
    request: Request,
    x_tenant_id: str = Header(default="tenant-cardio-neuro-01", alias="X-Tenant-ID"),
    x_rls_policy: str = Header(default="rls_attending_full_read_write", alias="X-RLS-Policy"),
    authorization: Optional[str] = Header(default=None, alias="Authorization"),
    db: Session = Depends(get_db) if get_db else None,
) -> Optional[Session]:
    if not SAFE_IDENTIFIER.match(x_tenant_id) or not SAFE_IDENTIFIER.match(x_rls_policy):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid RLS enclave headers")

    if db is not None:
        db.execute(text("SELECT set_config('app.current_tenant_id', :tenant, true)"), {"tenant": x_tenant_id})
        db.execute(text("SELECT set_config('app.current_rls_policy', :policy, true)"), {"policy": x_rls_policy})

    return db