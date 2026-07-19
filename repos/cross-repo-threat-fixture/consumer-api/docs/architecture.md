# Architecture Notes

This fixture models a small Python FastAPI checkout service that composes two
internal services it does not own.

## Actors

- Storefront client: submits checkout requests over HTTP.
- Session subject: the account the submitted session token resolves to.
- Operator: runs the service and supplies the two upstream base URLs.

## Components

- FastAPI app: exposes `POST /checkout` and `GET /health`.
- Checkout handler: validates the request body against a typed model, then
  fans out to both upstream services in sequence.
- Auth client: calls `POST /internal/auth/verify` on `auth-service` to resolve
  the session token into a subject.
- Payment client: calls `POST /internal/payments/charge` on `payment-service`
  with the resolved subject and the order amount.
- Upstream configuration: `AUTH_SERVICE_URL` and `PAYMENT_SERVICE_URL` are read
  from the environment at import time.

## Trust Boundaries

- Storefront client to checkout API.
- Checkout API to `auth-service` over the internal network.
- Checkout API to `payment-service` over the internal network.
- Container runtime to application process and its environment.

## Declared Dependencies

`auth-service` and `payment-service` are declared in `docs/related-repos.yaml`
with the interface each is reached through. Neither repository is part of this
scan target; each publishes its own threat model export.
