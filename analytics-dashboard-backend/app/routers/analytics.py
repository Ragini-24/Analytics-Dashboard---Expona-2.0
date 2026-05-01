from fastapi import APIRouter, Query as FastAPIQuery, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy import func
from jose import jwt, JWTError
from datetime import datetime, timedelta

from app.database import SessionLocal
from app.models import Query, User

# -----------------------------------------------------------
# JWT CONFIG
# -----------------------------------------------------------

SECRET_KEY = "demo_secret_key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/analytics/login")

router = APIRouter(prefix="/api/v1/analytics")


# -----------------------------------------------------------
# JWT HELPERS
# -----------------------------------------------------------

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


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
# LOGIN API
# -----------------------------------------------------------

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    username = form_data.username
    password = form_data.password
    if username == "admin" and password == "admin":
        token = create_access_token({"sub": username})
        return {"access_token": token, "token_type": "bearer"}
    raise HTTPException(status_code=401, detail="Invalid credentials")


# -----------------------------------------------------------
# DASHBOARD API (PROTECTED)
# -----------------------------------------------------------

@router.get("/dashboard")
def dashboard(
    tenant_id: str = FastAPIQuery(...),
    start_date: str = FastAPIQuery(None),
    end_date: str = FastAPIQuery(None),
    user: str = Depends(get_current_user)
):
    db = SessionLocal()

    q = db.query(Query).filter(Query.tenant_id == tenant_id)

    if start_date:
        q = q.filter(Query.created_at >= datetime.strptime(start_date, "%Y-%m-%d"))
    if end_date:
        q = q.filter(Query.created_at <= datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1))

    queries = q.all()

    total_queries = len(queries)
    failed_queries = sum(1 for x in queries if x.is_failed)
    success_rate_pct = round(((total_queries - failed_queries) / total_queries) * 100, 2) if total_queries else 0

    # Per-user stats
    user_map = {}
    for qr in queries:
        if qr.user_id not in user_map:
            user_map[qr.user_id] = {"total": 0, "failed": 0}
        user_map[qr.user_id]["total"] += 1
        if qr.is_failed:
            user_map[qr.user_id]["failed"] += 1

    active_users = len(user_map)
    counts = [v["total"] for v in user_map.values()] or [0]
    max_queries_per_user = max(counts)
    min_queries_per_user = min(counts)

    # Fetch user names
    user_ids = list(user_map.keys())
    users = db.query(User).filter(User.id.in_(user_ids)).all()
    user_name_map = {u.id: u.name for u in users}

    user_query_stats = []
    for uid, stats in user_map.items():
        t = stats["total"]
        f = stats["failed"]
        user_query_stats.append({
            "user_id": uid,
            "display_name": user_name_map.get(uid, uid),
            "total_queries": t,
            "failed_queries": f,
            "success_rate_pct": round(((t - f) / t) * 100, 2) if t else 0
        })

    # Confidence distribution
    answered = [qr for qr in queries if not qr.is_failed]
    total_answered = len(answered)
    high = sum(1 for x in answered if x.confidence_score > 0.9)
    medium = sum(1 for x in answered if 0.7 <= x.confidence_score <= 0.9)
    low = sum(1 for x in answered if x.confidence_score < 0.7)

    confidence_distribution = {
        "high": {
            "count": high,
            "pct_of_answered": round((high / total_answered) * 100, 2) if total_answered else 0
        },
        "medium": {
            "count": medium,
            "pct_of_answered": round((medium / total_answered) * 100, 2) if total_answered else 0
        },
        "low": {
            "count": low,
            "pct_of_answered": round((low / total_answered) * 100, 2) if total_answered else 0
        }
    }

    # Query timeseries (daily)
    from collections import defaultdict
    daily = defaultdict(lambda: {"total": 0, "failed": 0})
    for qr in queries:
        day = qr.created_at.strftime("%Y-%m-%d")
        daily[day]["total"] += 1
        if qr.is_failed:
            daily[day]["failed"] += 1

    series = [
        {"date": day, "total_queries": v["total"], "failed_queries": v["failed"]}
        for day, v in sorted(daily.items())
    ]

    db.close()

    return {
        "metadata": {
            "status": {"code": 0, "key": "SUCCESS", "message": "Request successful"}
        },
        "data": {
            "summary": {
                "total_queries": total_queries,
                "failed_queries": failed_queries,
                "success_rate_pct": success_rate_pct,
                "active_users": active_users,
                "max_queries_per_user": max_queries_per_user,
                "min_queries_per_user": min_queries_per_user
            },
            "confidence_distribution": confidence_distribution,
            "query_timeseries": {"series": series},
            "user_query_stats": {"users": user_query_stats}
        }
    }


# -----------------------------------------------------------
# USER DRILLDOWN API (PROTECTED)
# -----------------------------------------------------------

@router.get("/users/{user_id}/drilldown")
def user_drilldown(
    user_id: str,
    tenant_id: str = FastAPIQuery(...),
    user: str = Depends(get_current_user)
):
    db = SessionLocal()

    total = db.query(func.count(Query.id)) \
        .filter(Query.user_id == user_id, Query.tenant_id == tenant_id).scalar()

    high = db.query(func.count(Query.id)) \
        .filter(Query.user_id == user_id, Query.confidence_score > 0.9).scalar()

    medium = db.query(func.count(Query.id)) \
        .filter(Query.user_id == user_id, Query.confidence_score.between(0.7, 0.9)).scalar()

    low = db.query(func.count(Query.id)) \
        .filter(Query.user_id == user_id, Query.confidence_score < 0.7).scalar()

    failed = db.query(func.count(Query.id)) \
        .filter(Query.user_id == user_id, Query.is_failed == True).scalar()

    success_rate_pct = round(((total - failed) / total) * 100, 2) if total else 0

    db.close()

    return {
        "metadata": {
            "status": {"code": 0, "key": "SUCCESS", "message": "Request successful"}
        },
        "data": {
            "user_id": user_id,
            "total_queries": total,
            "success_rate_pct": success_rate_pct,
            "breakdown": [
                {"label": "High Confidence (>90%)", "count": high},
                {"label": "Medium Confidence (70-90%)", "count": medium},
                {"label": "Low Confidence (<70%)", "count": low},
                {"label": "Failed Queries", "count": failed}
            ]
        }
    }