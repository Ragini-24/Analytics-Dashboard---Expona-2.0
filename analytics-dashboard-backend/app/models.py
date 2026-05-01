from sqlalchemy import Column, String, Integer, Boolean, Float, DateTime, ForeignKey
from sqlalchemy.sql import func
from .database import Base

class Tenant(Base):
    __tablename__ = "tenants"
    id = Column(String, primary_key=True)
    name = Column(String)

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.id"))
    name = Column(String)

class Query(Base):
    __tablename__ = "queries"
    id = Column(String, primary_key=True)
    tenant_id = Column(String)
    user_id = Column(String)
    confidence_score = Column(Float)
    is_failed = Column(Boolean)
    created_at = Column(DateTime, server_default=func.now())
