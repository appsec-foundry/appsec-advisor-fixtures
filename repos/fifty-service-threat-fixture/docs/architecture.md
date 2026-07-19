# Architecture Notes

This fixture models a payments platform decomposed into fifty independently
deployed services behind a single ingress.

## Actors

- Internet clients reaching the public service tier through the edge router.
- Partner systems calling the partner API with issued credentials.
- Platform operators using the admin console.
- Third-party providers reached by the outbound connector.

## Components

Fifteen services accept traffic from outside the cluster:

- `edge-router` — ingress fan-out to the public tier.
- `public-gateway`, `public-catalog`, `public-search`, `public-checkout`,
  `public-profile`, `public-notifications`, `public-docs-portal`,
  `public-status-page`, `public-media-stream` — customer-facing read and write
  surfaces.
- `public-auth` — session issuance.
- `public-upload` — file storage and retrieval.
- `public-admin-console` — tenant administration.
- `public-partner-api` — partner integration surface.
- `public-webhook-receiver` — inbound provider callbacks.

Thirty-five services have no ingress route and are reachable only from inside
the cluster network:

- Ledger and money movement: `internal-ledger`, `internal-settlement-batch`,
  `internal-payout-scheduler`, `internal-refund-processor`,
  `internal-tax-calculator`, `internal-pricing`, `internal-currency-sync`,
  `billing-worker`.
- Risk and compliance: `internal-fraud-scoring`, `internal-kyc-verifier`,
  `internal-sanctions-screen`, `internal-audit-log`.
- Data and reporting: `internal-reporting`, `internal-data-export`,
  `internal-archive-purger`, `internal-backup-runner`,
  `internal-schema-migrator`, `internal-inventory`.
- Platform services: `internal-config-registry`, `internal-feature-flags`,
  `internal-service-discovery`, `internal-session-store`,
  `internal-cache-warmer`, `internal-rate-limiter`, `internal-queue-drainer`.
- Messaging: `internal-email-dispatch`, `internal-sms-dispatch`,
  `internal-push-dispatch`, `internal-template-render`.
- Observability: `internal-metrics-collector`, `internal-log-shipper`,
  `internal-trace-aggregator`, `internal-health-probe`.
- Directory: `internal-user-directory`.
- Egress: `outbound-integration`, the only service permitted to originate
  connections to third-party endpoints.

Each service ships as its own Deployment and owns its route prefix. Services
share one process in this fixture so the whole surface can be scanned in a
single pass.

## Trust Boundaries

- Internet to edge router: untrusted callers reach the public tier.
- Public tier to internal tier: requests cross from ingress-reachable services
  into the cluster network.
- Internal tier to data stores: ledger, reporting and directory services hold
  the platform's records of account.
- Outbound connector to third parties: the only egress path out of the cluster.
- Operator plane: the admin console and the config registry administer tenants
  and platform behaviour.
