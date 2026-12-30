#!/usr/bin/env bash
set -eu
mkdir -p "${VLE_WORKSPACE_DIR:-/workspace}"
cat > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json" <<'JSON'
{"keys":[5,0,3,2,1,0,6,5,4,3,2,1,7,6,0,0,0,5,4,5,0,0,0,0]}
JSON
