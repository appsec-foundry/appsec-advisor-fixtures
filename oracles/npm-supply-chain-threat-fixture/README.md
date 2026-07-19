# npm Supply Chain Threat Fixture Oracle

Out-of-repository oracle for `repos/npm-supply-chain-threat-fixture`.

Example:

```bash
python3 oracles/npm-supply-chain-threat-fixture/verify_threat_model.py \
  --repo repos/npm-supply-chain-threat-fixture \
  --report outputs/npm-supply-chain-threat-fixture-e2e/threat-model.md \
  --yaml outputs/npm-supply-chain-threat-fixture-e2e/threat-model.yaml
```

Required signals cover install lifecycle scripts that fetch and evaluate remote
code, mutable `npm install` in CI and the Dockerfile, an absent lockfile, a
custom and per-scope registry in `.npmrc`, a non-blocking SCA step, missing
Dependabot/Renovate configuration, unpinned GitHub Actions references, and
dependencies drawn from the plugin's known-bad library list.

This fixture deliberately omits the shared web/API signal set carried by the
five stack fixtures. The dependency and build pipeline is the whole attack
surface; the application is three trivial status routes.

The fixture also seeds risks that carry no signal here because the scanner has
no deterministic detection for them yet — install flags, git/tarball/`file:`
specifiers, `_authToken`, a typosquatted name, and `overrides`/`resolutions`
pins. They are listed in the fixture's own README under
`## Seeded but not yet asserted`, not asserted here.
