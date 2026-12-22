#!/usr/bin/env bash
set -euo pipefail

# Read-only context inspection. This script never moves the cursor, changes
# windows, writes system state, or deletes files.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ "${1:-}" != "" && "${1:-}" != "--dry-run" ]]; then
  echo "Usage: $0 [--dry-run]" >&2
  exit 2
fi
export PYTHONPATH="$ROOT_DIR/app${PYTHONPATH:+:$PYTHONPATH}"

python3 - <<'PY'
import json
from lyra_core.platform import CursorUnavailable, create_cursor_adapter, cursor_capability

capability = cursor_capability()
result = {
    "session": capability.session.value,
    "cursor_available": capability.available,
    "reason": capability.reason,
    "read_only": True,
}

if capability.available:
    try:
        adapter = create_cursor_adapter("auto")
        try:
            position = adapter.position()
            result["cursor"] = {"x": position.x, "y": position.y}
        finally:
            adapter.close()
    except CursorUnavailable as exc:
        result["cursor_available"] = False
        result["reason"] = str(exc)

print(json.dumps(result, indent=2, sort_keys=True))
PY
