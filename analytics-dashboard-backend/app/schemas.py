from pydantic import BaseModel
from typing import List

class TenantOut(BaseModel):
    tenant_id: str
    tenant_name: str
    total_queries: int

class Summary(BaseModel):
    total_queries: int
    failed_queries: int
    success_rate_pct: float
    active_users: int
    max_queries_per_user: int
    min_queries_per_user: int
