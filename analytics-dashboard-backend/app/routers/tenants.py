from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import func
from jose import jwt, JWTError

from app.database import SessionLocal
from app.models import Tenant, Query

# -----------------------------------------------------------
# JWT CONFIG (same as analytics.py)
# -----------------------------------------------------------

SECRET_KEY = "demo_secret_key"
ALGORITHM = "HS256"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/analytics/login")

router = APIRouter(prefix="/api/v1/tenants")


# -----------------------------------------------------------
# JWT VALIDATION
# -----------------------------------------------------------

def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


# -----------------------------------------------------------
# TENANTS API (PROTECTED)
# -----------------------------------------------------------

@router.get("")
def get_tenants(user: str = Depends(get_current_user)):
    db = SessionLocal()

    results = (
        db.query(
            Tenant.id,
            Tenant.name,
            func.count(Query.id).label("total_queries")
        )
        .join(Query, Query.tenant_id == Tenant.id)
        .group_by(Tenant.id, Tenant.name)
        .all()
    )

    tenants = [
        {
            "tenant_id": r.id,
            "tenant_name": r.name,
            "total_queries": r.total_queries
        }
        for r in results
    ]

    db.close()

    return {
        "metadata": {
            "status": {
                "code": 0,
                "key": "SUCCESS",
                "message": "Request successful"
            }
        },
        "tenants": tenants
    }
