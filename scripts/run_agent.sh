#!/usr/bin/env bash
set -euo pipefail

python3 "$(dirname "$0")/../agents/realtime_agent.py" dev
