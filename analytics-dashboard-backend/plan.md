All backend implementation must strictly follow:
specs/analytics-dashboard-api-contract.md

# Analytics Dashboard Backend – Implementation Plan

## 1. Architecture Overview

- FastAPI application
- PostgreSQL database (Docker container)
- SQLAlchemy ORM
- Pydantic models
- Swagger (OpenAPI auto-generated)

---

## 2. Project Structure

app/
main.py
models.py
schemas.py
database.py
routers/
analytics.py

---

## 3. Data Strategy

- Indexed columns: tenant_id, user_id, created_at
- Aggregation queries optimized using GROUP BY
- Test dataset seeded during startup

---

## 4. API Design

- Versioned APIs (/api/v1/)
- Standard JSON response format
- Proper HTTP status codes

---

## 5. Documentation Strategy

- Swagger UI via FastAPI
- Export OpenAPI JSON
- Generate Postman collection from OpenAPI

---

## 6. Deployment Strategy

- Dockerized PostgreSQL
- Optional Dockerfile for FastAPI app
- Environment variables for DB config
