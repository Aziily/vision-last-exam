#!/usr/bin/env bash
set -eu
base="$(cd "$(dirname "$0")" && pwd)"
"${VLE_PYTHON:-python3}" "$base/derive.py" >"${VLE_WORKSPACE_DIR:-/workspace}/answer.json"
