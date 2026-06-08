---
name: acme-api-conventions
description: >-
  How to correctly call Acme's internal Platform API: authentication, required
  headers, the standard error envelope, pagination, and safe retries. Use this
  whenever writing or reviewing code that talks to any *.acme.internal endpoint,
  the Acme Platform SDK, or anything referencing ACME_SERVICE_TOKEN — even if the
  user does not explicitly mention "conventions". Following this prevents the most
  common integration bugs (unhandled error envelopes, double-charging on retries).
---

# Acme Platform API conventions

Follow these conventions for every call to the Acme Platform API. They are not
optional style preferences — the gateway rejects or silently degrades requests
that ignore them.

## 1. Base URL and versioning

- All services are reached through the gateway at `https://api.acme.internal`.
- Pin the API version with the `Acme-Api-Version` header (date-based, e.g.
  `2026-04-01`). Never rely on the unversioned default — it floats.

## 2. Authentication

- Authenticate with a **service token**, never a personal token, for anything
  that runs unattended (CI, cron, backend services).
- Send it as `Authorization: Bearer <token>`.
- Read the token from the `ACME_SERVICE_TOKEN` environment variable. Do **not**
  hardcode it or read it from a checked-in file.

## 3. Required headers on every request

| Header               | Value / purpose                                              |
| -------------------- | ------------------------------------------------------------ |
| `Authorization`      | `Bearer ${ACME_SERVICE_TOKEN}`                               |
| `Acme-Api-Version`   | Date-based version you tested against (e.g. `2026-04-01`)    |
| `Acme-Request-Id`    | A fresh UUIDv4 per logical request, for tracing             |
| `Idempotency-Key`    | Required on all `POST`/`PATCH`. See section 5.              |

## 4. The error envelope

Acme never returns a bare error string. Every non-2xx response has this shape:

```json
{
  "error": {
    "code": "rate_limited",
    "message": "Human readable summary",
    "retryable": true,
    "details": {}
  }
}
```

Always branch on `error.code` (stable, machine-readable), never on
`error.message` (may change). Treat the response as retryable **only** when
`error.retryable` is `true`. For the full list of codes and what each means, read
`references/error-codes.md`.

## 5. Idempotency and retries

Mutating calls can be safely retried only if you send a stable `Idempotency-Key`:

- Generate one UUIDv4 per *logical operation* and reuse it across retries of that
  same operation. Do **not** generate a new key on each retry — that defeats the
  purpose and can double-charge.
- Retry only on `error.retryable === true` or network errors.
- Use exponential backoff with jitter, capped at 5 attempts.

## 6. Pagination

List endpoints are cursor-based, not page/offset:

- Read `data` for the items and `next_cursor` for the continuation token.
- Keep requesting with `?cursor=<next_cursor>` until `next_cursor` is `null`.
- Never assume a fixed page size; respect whatever the server returns.

## Reference implementation

A complete, conventions-compliant client is in `examples/python_client.py`. When
generating client code, mirror its structure (header construction, error-envelope
handling, retry loop, cursor pagination) rather than inventing a new pattern.
