---
name: acme-service-scaffold
description: >-
  The standard process for creating a new Acme backend service so it passes
  platform review on the first try: required repo layout, health/readiness
  endpoints, structured logging, config loading, and the CI manifest. Use this
  whenever someone is starting a new service, microservice, or backend component
  at Acme, or asks how to "set up", "bootstrap", or "scaffold" one — even if they
  don't mention the platform checklist by name. Skipping these steps is the most
  common reason services get blocked at the platform-review gate.
---

# Creating a new Acme backend service

Follow this process in order. The goal is a service that satisfies the platform
review checklist without rework. Do not invent an alternative layout — platform
tooling (CI, deploy, on-call dashboards) depends on these exact paths.

## Step 0 — Decide name and owner

- Service name is kebab-case, prefixed by domain: `billing-invoicer`, not
  `InvoiceService`.
- Every service has exactly one owning team recorded in `service.yaml` (step 3).

## Step 1 — Scaffold the layout

Run the helper, which writes the required skeleton:

```bash
scripts/scaffold.sh <service-name>
```

This produces the canonical layout documented in `references/repo-layout.md`.
If you cannot run the script, create that layout by hand — read the reference
for the exact files and why each is required.

## Step 2 — Health and readiness endpoints

Every service MUST expose:

- `GET /healthz` — liveness. Returns `200` if the process is up. No dependency
  checks here (a slow DB must not kill the pod).
- `GET /readyz` — readiness. Returns `200` only when dependencies (DB, queues)
  are reachable. The platform load balancer routes traffic based on this.

## Step 3 — service.yaml (the platform manifest)

The platform registry reads `service.yaml` at the repo root. Minimum fields:

```yaml
name: billing-invoicer
owner: team-billing          # must match a real team slug
tier: 2                      # 1 = customer-facing critical, 3 = internal
oncall: billing-oncall
runtime: python-3.12
```

Missing or malformed `service.yaml` is an automatic review block.

## Step 4 — Structured logging

- Log JSON to stdout, one object per line. The platform ships stdout to the log
  pipeline; file logging is dropped.
- Always include `acme_request_id` (propagate the `Acme-Request-Id` header) so
  logs correlate with API traces. See the `acme-api-conventions` skill for how
  that header is set.

## Step 5 — Config

- Read all config from environment variables. No config files baked into the
  image.
- Fail fast on startup if a required variable is missing — do not start in a
  half-configured state.

## Step 6 — Verify against the checklist

Walk `references/repo-layout.md` and confirm every required file exists and every
endpoint responds. That reference doubles as the platform-review checklist, so a
service that satisfies it passes review.
