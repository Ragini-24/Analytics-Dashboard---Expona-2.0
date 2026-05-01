from app.database import SessionLocal
from app.models import Tenant, User, Query
import uuid
from datetime import datetime, timedelta
import random

db = SessionLocal()

tenant = Tenant(id="t1", name="Tenant A")
db.add(tenant)

users = []
for i in range(5):
    users.append(User(id=f"u{i}", tenant_id="t1", name=f"User {i}"))
db.add_all(users)

start_date = datetime(2026, 1, 19)
end_date = datetime(2026, 2, 18)
date_range = (end_date - start_date).days

for _ in range(200):
    random_days = random.randint(0, date_range)
    random_seconds = random.randint(0, 86400)
    created_at = start_date + timedelta(days=random_days, seconds=random_seconds)

    q = Query(
        id=str(uuid.uuid4()),
        tenant_id="t1",
        user_id=random.choice(users).id,
        confidence_score=random.uniform(0.3, 0.99),
        is_failed=random.choice([False, False, False, True]),
        created_at=created_at
    )
    db.add(q)

db.commit()
db.close()
print("Seed complete")