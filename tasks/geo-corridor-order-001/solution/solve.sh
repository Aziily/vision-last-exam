#!/usr/bin/env bash
set -eu
mkdir -p "${VLE_WORKSPACE_DIR:-/workspace}"
printf '%s\n' '{"order":["B","D","A","E","C","F"]}' > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json"
