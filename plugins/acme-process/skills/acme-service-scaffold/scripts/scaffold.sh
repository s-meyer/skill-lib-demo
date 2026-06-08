#!/usr/bin/env bash
# Scaffold the canonical Acme service layout.
# Usage: scaffold.sh <service-name>   e.g. scaffold.sh billing-invoicer
set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "usage: scaffold.sh <service-name>" >&2
  exit 2
fi

name="$1"
# kebab-case service name -> snake_case python package
pkg="${name//-/_}"

mkdir -p "$name/src/$pkg" "$name/tests" "$name/.github/workflows"

cat > "$name/service.yaml" <<YAML
name: $name
owner: CHANGE_ME           # must match a real team slug
tier: 3                    # 1 = customer-facing critical, 3 = internal
oncall: CHANGE_ME-oncall
runtime: python-3.12
YAML

cat > "$name/src/$pkg/health.py" <<'PY'
def healthz() -> tuple[dict, int]:
    # liveness: process is up. Do NOT check dependencies here.
    return {"status": "ok"}, 200


def readyz(deps_ok: bool) -> tuple[dict, int]:
    # readiness: only ok when dependencies (DB, queues) are reachable.
    return ({"status": "ready"}, 200) if deps_ok else ({"status": "unready"}, 503)
PY

cat > "$name/src/$pkg/config.py" <<'PY'
import os


def load_config() -> dict:
    required = ["ACME_SERVICE_TOKEN", "DATABASE_URL"]
    missing = [k for k in required if k not in os.environ]
    if missing:  # fail fast; never start half-configured
        raise SystemExit(f"missing required env vars: {', '.join(missing)}")
    return {k: os.environ[k] for k in required}
PY

touch "$name/src/$pkg/__init__.py" "$name/src/$pkg/main.py" \
      "$name/src/$pkg/logging.py" "$name/tests/test_health.py" \
      "$name/Dockerfile" "$name/README.md" "$name/.github/workflows/ci.yaml"

echo "Scaffolded '$name'. Next: fill service.yaml (owner/tier/oncall),"
echo "wire /healthz + /readyz in main.py, then verify against references/repo-layout.md."
