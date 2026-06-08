# Acme Platform API — error codes

Branch on `error.code`. This table is the source of truth for which codes are
retryable and how callers should react.

| `error.code`         | HTTP | retryable | What it means / how to react                                  |
| -------------------- | ---- | --------- | ------------------------------------------------------------- |
| `unauthorized`       | 401  | no        | Token missing/expired. Refresh credentials; do not retry.     |
| `forbidden`          | 403  | no        | Token valid but lacks scope. Request access; do not retry.    |
| `not_found`          | 404  | no        | Resource does not exist. Surface to caller.                   |
| `validation_failed`  | 422  | no        | Bad input. Read `details` for per-field errors; fix and resend. |
| `idempotency_reused` | 409  | no        | Same key, different payload. Use a new key for a new op.      |
| `rate_limited`       | 429  | yes       | Back off using `Retry-After` if present, else exp. backoff.   |
| `upstream_timeout`   | 504  | yes       | Transient. Retry with backoff.                                |
| `internal`           | 500  | yes       | Transient. Retry with backoff, then alert if persistent.      |

## Notes

- `details` is free-form per code. For `validation_failed` it is
  `{ "field_name": ["reason", ...] }`.
- A `429` may include a `Retry-After` header (seconds). Prefer it over your own
  backoff interval when present.
- Never retry a non-retryable code — it will never succeed and wastes quota.
