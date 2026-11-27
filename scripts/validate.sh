#!/usr/bin/env bash
# Local gate: the same checks CI runs, without AWS access.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

terraform fmt -check -recursive
terraform init -backend=false -input=false >/dev/null
terraform validate

python3 -I -m unittest discover -s tests -v
for svc in services/*/; do
  (cd "$svc" && python3 -I -m unittest discover -s tests)
done
for f in scripts/*.sh; do bash -n "$f"; done
echo "validate: ok"
