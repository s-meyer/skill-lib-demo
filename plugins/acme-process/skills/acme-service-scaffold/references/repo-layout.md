# Acme service — canonical repo layout

This is both the required layout and the platform-review checklist. A service
that matches this passes review.

```
<service-name>/
├── service.yaml            # platform manifest (REQUIRED, see SKILL.md step 3)
├── src/
│   └── <service_name>/
│       ├── __init__.py
│       ├── main.py         # entrypoint; wires health + readiness + routes
│       ├── health.py       # /healthz and /readyz handlers
│       ├── config.py       # env-only config loader, fails fast
│       └── logging.py      # JSON-to-stdout structured logger
├── tests/
│   └── test_health.py      # at minimum, asserts /healthz and /readyz
├── Dockerfile              # multi-stage; runs as non-root
├── .github/
│   └── workflows/
│       └── ci.yaml         # lint + test + build; required for the deploy gate
└── README.md               # what the service does + runbook link
```

## Required-file checklist

- [ ] `service.yaml` present with `name`, `owner`, `tier`, `oncall`, `runtime`
- [ ] `src/<service_name>/main.py` mounts `/healthz` and `/readyz`
- [ ] `/healthz` does NOT check dependencies; `/readyz` DOES
- [ ] Logging emits one JSON object per line to stdout, including `acme_request_id`
- [ ] Config read exclusively from environment variables, validated at startup
- [ ] `Dockerfile` runs as a non-root user
- [ ] `.github/workflows/ci.yaml` runs lint + tests on every PR
- [ ] `tests/` contains at least the health-endpoint test

## Why these are required (not style)

- Platform autoscaling and traffic routing depend on `/healthz` vs `/readyz`
  having distinct semantics.
- On-call routing and tier-based alerting are driven entirely by `service.yaml`.
- The log pipeline only ingests stdout JSON; anything else is invisible during
  incidents.
