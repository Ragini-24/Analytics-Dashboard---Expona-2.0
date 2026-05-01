# Analytics Dashboard REST API Contract

**Version:** 1.0  
**Schema Version:** 1.0  
**Service:** Analytics Service  
**Architecture:** Tenant-Driven  
**Scope:** Dashboard Rendering + Drilldown (Counts Only)  

---

## 1. Overview

This document defines the REST API contracts required to support the Analytics Dashboard.  
The dashboard is tenant-driven and scoped by tenant_id and time window filters.

All APIs return a standardized metadata envelope and deterministic response payloads.

---

## 2. API 1 – Tenant List API

**Endpoint:**  
GET /api/v1/tenants

**Purpose:**  
Populate tenant dropdown and provide ranked tenants for default dashboard view.

**Query Parameters**

- start_date (optional) – Default: last 7 days  
- end_date (optional)  
- limit (optional) – Default: 5  
- sort (optional) – Default: queries_desc  

**Response Payload (Sample)**

```json
{
  "metadata": {
    "request_id": "REQ-001",
    "timestamp": "2026-02-17T12:00:00Z",
    "schema_version": "1.0",
    "status": {
      "code": 0,
      "key": "SUCCESS",
      "message": "Request successful"
    }
  },
  "window": {
    "start_date": "2026-02-10",
    "end_date": "2026-02-17"
  },
  "limit": 5,
  "tenants": [
    {
      "tenant_id": "t_001",
      "tenant_name": "Tenant A",
      "total_queries": 1842
    }
  ]
}
```

---

## 3. API 2 – Dashboard Bundle API

**Endpoint:**
GET /api/v1/analytics/dashboard

**Purpose:**
Returns complete dashboard data including summary, confidence distribution, timeseries, and per-user stats.

**Required Query Parameters**

- tenant_id (required)
- start_date (required)
- end_date (required)
- compare_start_date (optional)
- compare_end_date (optional)
- page (optional)
- page_size (optional)

**Response Payload (Sample)**

```json
{
  "metadata": {
    "request_id": "REQ-002",
    "timestamp": "2026-02-17T12:00:00Z",
    "schema_version": "1.0",
    "status": {
      "code": 0,
      "key": "SUCCESS",
      "message": "Request successful"
    }
  },
  "data": {
    "tenant_id": "t_001",
    "window": {
      "start_date": "2026-02-10",
      "end_date": "2026-02-17"
    },
    "summary": {
      "total_queries": 3847,
      "failed_queries": 287,
      "success_rate_pct": 92.54,
      "active_users": 128,
      "max_queries_per_user": 538,
      "min_queries_per_user": 4
    },
    "confidence_distribution": {
      "high": {
        "count": 1420,
        "pct_of_answered": 39.9
      },
      "medium": {
        "count": 1180,
        "pct_of_answered": 33.1
      },
      "low": {
        "count": 960,
        "pct_of_answered": 27.0
      }
    },
    "query_timeseries": {
      "granularity": "day",
      "series": [
        {
          "date": "2026-02-10",
          "total_queries": 287,
          "failed_queries": 29
        }
      ]
    },
    "user_query_stats": {
      "pagination": {
        "page": 1,
        "page_size": 50,
        "total_records": 128
      },
      "users": [
        {
          "user_id": "u_001",
          "display_name": "Henry Moore",
          "total_queries": 538,
          "failed_queries": 24,
          "success_rate_pct": 96.0
        }
      ]
    }
  }
}
```

---

## 4. API 3 – User Drilldown API

**Endpoint:**
GET /api/v1/analytics/users/{user_id}/drilldown

**Purpose:**
Returns confidence breakdown for selected user (counts only).

**Required Query Parameters**

- tenant_id (required)
- start_date (required)
- end_date (required)

**Response Payload (Sample)**

```json
{
  "metadata": {
    "request_id": "REQ-003",
    "timestamp": "2026-02-17T12:00:00Z",
    "schema_version": "1.0",
    "status": {
      "code": 0,
      "key": "SUCCESS",
      "message": "Request successful"
    }
  },
  "data": {
    "tenant_id": "t_001",
    "user_id": "u_001",
    "total_queries": 538,
    "success_rate_pct": 96.0,
    "breakdown": [
      {
        "label": "High Confidence (>90%)",
        "count": 349
      },
      {
        "label": "Medium Confidence (70-90%)",
        "count": 115
      },
      {
        "label": "Low Confidence (<70%)",
        "count": 50
      },
      {
        "label": "Failed Queries",
        "count": 24
      }
    ],
    "view_details_supported": false
  }
}
```

---

## 5. Standard Error Response Structure
```json
{
  "metadata": {
    "status": {
      "code": 400,
      "key": "BAD_REQUEST",
      "message": "Invalid request parameters"
    }
  }
}
```

---

## 6. Versioning Policy

- All APIs are versioned under /api/v1
- Schema Version increments for backward-compatible changes
- Breaking changes require new API version (v2)