NOTE:
This file is deprecated.
Refer to specs/analytics-dashboard-api-contract.md as the single source of truth.

# Analytics Dashboard Backend Specification

## 1. Overview

This document defines the REST API specifications for a standalone Analytics Dashboard backend built using FastAPI.

The service provides aggregated analytics metrics for chatbot query activity across tenants and users.

---

## 2. Supported Metrics

1. Total queries per tenant
2. Total queries per user
3. Maximum and minimum queries per user
4. Failed queries (where response was not generated)
5. Confidence distribution:
   - High (>90%)
   - Medium (70–90%)
   - Low (<70%)

All metrics must support filtering by:
- tenant_id
- date range (start_date, end_date)

---

## 3. API Endpoints

Base URL: http://localhost:8000/api/v1/analytics

### 3.1 Total Queries per Tenant

GET `/total-queries`

Query Params:
- tenant_id (optional)
- start_date (optional)
- end_date (optional)

Response:
{
    "tenant_id": "uuid",
    "tenant_name": "Tenant A",
    "total_queries": 1234
}

---

### 3.2 Queries per User

GET `/queries-per-user`

Response:
{
  "tenant_id": "uuid",
  "tenant_name": "Tenant A",
  "users": [
    {
      "user_id": "uuid",
      "user_name": "John Doe",
      "query_count": 120
    }
  ],
  "max_queries_user": {
    "user_id": "uuid",
    "user_name": "Alice",
    "query_count": 240
  },
  "min_queries_user": {
    "user_id": "uuid",
    "user_name": "Bob",
    "query_count": 10
  }
}

---

### 3.3 Failed Queries

GET `/failed-queries`

Response:
{
    "tenant_id": "uuid",
    "failed_queries": 45
}

---

### 3.4 Confidence Distribution

GET `/confidence-distribution`

Response:
{
    "high_confidence": 65,
    "medium_confidence": 25,
    "low_confidence": 10
}

---

### 3.5 Tenant List

GET /tenants

Response:
{
  "tenants": [
    {
      "tenant_id": "uuid",
      "tenant_name": "Tenant A"
    }
  ]
}

---

### 3.6 Query Trend Over Time

GET /trend

Query Params:
- tenant_id (required)
- start_date (optional)
- end_date (optional)
- user_id (optional)

Response:
{
  "tenant_id": "uuid",
  "trend": [
    {
      "date": "2026-02-10",
      "query_count": 120
    }
  ]
}

---

### 3.7 Drilldown Query Records

GET /queries

Query Params:
- tenant_id (required)
- user_id (optional)
- confidence_level (optional: high | medium | low)
- failed_only (optional: true/false)
- start_date (optional)
- end_date (optional)
- page (optional)
- page_size (optional)

Response:
{
  "total_records": 200,
  "records": [
    {
      "query_id": "uuid",
      "tenant_id": "uuid",
      "user_id": "uuid",
      "user_name": "John Doe",
      "question": "Sample question",
      "response": "Sample answer",
      "confidence_score": 0.92,
      "is_failed": false,
      "created_at": "2026-02-10T10:00:00Z"
    }
  ]
}

---

## 4. Data Model

### Tenant
- id (UUID)
- name (string)

### User
- id (UUID)
- tenant_id (UUID)
- name (string)

### Query
- id (UUID)
- tenant_id (UUID)
- user_id (UUID)
- question (text)
- response (text)
- confidence_score (float)
- is_failed (boolean)
- created_at (timestamp)

---

## 5. Non-Functional Requirements

- Must support PostgreSQL
- Must support Docker deployment
- Swagger documentation enabled
- API response time < 500ms for aggregated queries
- Secure endpoints with basic authentication (extendable)
