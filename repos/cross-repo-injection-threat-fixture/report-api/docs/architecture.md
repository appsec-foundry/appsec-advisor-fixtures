# Architecture Notes

This fixture models a small Python FastAPI reporting service that composes two
internal services it does not own.

## Actors

- Analyst client: submits report searches over HTTP.
- Tenant: the account scope a search is issued against.
- Operator: runs the service and supplies the two upstream base URLs.

## Components

- FastAPI app: exposes `GET /reports/{tenant}/search` and `GET /health`.
- Search handler: reads the `tenant` path segment and the `filter` query
  parameter from the caller and forwards both across the service boundary.
- Query client: calls `POST /internal/reports/query` on `query-service` with
  the tenant and the caller-supplied filter expression.
- Audit client: calls `POST /internal/audit/events` on `audit-service` to
  record that a search was performed.
- Upstream configuration: `QUERY_SERVICE_URL` and `AUDIT_SERVICE_URL` are read
  from the environment at import time.

## Trust Boundaries

- Analyst client to reporting API.
- Reporting API to `query-service` over the internal network.
- Reporting API to `audit-service` over the internal network.
- Container runtime to application process and its environment.

## Declared Dependencies

`query-service` and `audit-service` are declared in `docs/related-repos.yaml`
with the interface each is reached through and with the authentication and
input-validation regime this service assumes each upstream enforces at that
interface. Neither repository is part of this scan target; each publishes its
own threat model export.
