#!/usr/bin/env bash
set -euo pipefail

# Start LiveKit server
livekit-server --config "$(dirname "$0")/../configs/livekit.yaml"

# Start LiveKit SIP gateway
sip --config "$(dirname "$0")/../configs/sip.yaml"
