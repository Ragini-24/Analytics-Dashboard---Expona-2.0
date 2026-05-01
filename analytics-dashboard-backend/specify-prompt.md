# GitHub Speckit /specify Prompt

/specify

Create a feature specification for:

"FASTAPI REST API Endpoint in Python for Analytics Dashboard"

The specification must cover:

## Feature Overview
Explain the purpose of an analytics service that provides aggregated metrics for a chatbot system.

## Supported Metrics
- Total queries per tenant
- Total queries per user
- Maximum and minimum queries per user
- Failed queries (where answers could not be generated)
- Confidence distribution of answered questions:
  - High (>90%)
  - Medium (70–90%)
  - Low (<70%)

## Functional Requirements
- REST endpoints to fetch each metric
- Filtering by tenant_id
- Filtering by user_id
- Time range filtering (start_date, end_date)
- Pagination for large result sets

## Non-Functional Requirements
- Performance expectations
- Security considerations
- Authentication/authorization expectations
- Error handling standards

## API Contracts
For each endpoint provide:
- HTTP method
- Path
- Request parameters
- Response schema
- Error responses

## Data Model
Define tables or collections required to store:
- Queries
- Users
- Tenants
- Confidence scores
- Failure reasons

## Assumptions
List system assumptions and constraints.

Output must be written to:
specs/dashboard-specs.md

- Drilldown support from aggregated metrics to per-user and per-query level