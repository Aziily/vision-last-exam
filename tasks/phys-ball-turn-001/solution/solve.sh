#!/usr/bin/env bash
set -eu
mkdir -p "${VLE_WORKSPACE_DIR:-/workspace}"
printf '%s\n' '{"frames":[45,61,25,55]}' > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json"
