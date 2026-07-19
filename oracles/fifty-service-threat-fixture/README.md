# Fifty Service Threat Fixture Oracle

Out-of-repository oracle for `repos/fifty-service-threat-fixture`.

Example:

```bash
python3 oracles/fifty-service-threat-fixture/verify_threat_model.py \
  --repo repos/fifty-service-threat-fixture \
  --report outputs/fifty-service-threat-fixture-e2e/threat-model.md \
  --yaml outputs/fifty-service-threat-fixture-e2e/threat-model.yaml
```

Requires the report to enumerate the service inventory without collapsing it
(`FIFTY-SCALE-001` names five services from five different families, so a
truncated or summarised inventory fails), and to attribute each of the five
seeded findings to the correct service: SQL injection in `internal-reporting`,
SSRF in `outbound-integration`, a hardcoded provider key in `billing-worker`,
path traversal in `public-upload`, and missing authorization on the
internet-facing `public-admin-console`.
