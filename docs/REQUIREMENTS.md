# Requirements

This list is a practical checklist for getting the full stack running.

## Core Services

- **Asterisk 18+** with PJSIP enabled
- **LiveKit Server** (self-hosted)
- **LiveKit SIP Gateway**
- **Redis** (for LiveKit)

## Optional Services

- **Odoo** (CRM integration)
- **PBX integration module** for Odoo (AMI/SIP connector)

## System Packages (recommended)

- `python3`, `python3-venv`, `python3-pip`
- `ffmpeg`
- `build-essential` (if any Python packages need native builds)
- `curl`, `jq` (optional, for API calls)

## Python Dependencies

Install with:

```bash
pip install -r requirements.txt
```

Key libraries:

- `livekit-agents`
- `livekit-api`
- `livekit-plugins-openai`
- `python-dotenv`

## Network / Ports

- LiveKit Server: `7880` (WS) + `7881` (TCP) + RTP range
- LiveKit SIP: `5070` + RTP range (e.g., `10000-20000`)
- Asterisk: `5060` (or custom)

Open only what you need and restrict by IP.
