#!/usr/bin/env bash
set -eu
mkdir -p "${VLE_WORKSPACE_DIR:-/workspace}"
printf '%s\n' '{"landmarks":["right_knee","right_hand","right_foot","pelvis"]}' > "${VLE_WORKSPACE_DIR:-/workspace}/answer.json"
