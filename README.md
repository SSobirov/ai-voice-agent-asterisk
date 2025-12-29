# AI Call Center (Sample)

This folder is a clean, GitHub-ready reference for a voice AI call center built with Asterisk + LiveKit + LiveKit SIP + a Python agent. All real secrets, numbers, and names are replaced with placeholders.

## Key Features

- Inbound calls via Asterisk -> LiveKit SIP -> LiveKit Room.
- Realtime voice agent (STT/LLM/TTS through a Realtime model).
- Language routing: **English** and **Tajik** (no mixing).
- Automatic transfer to a human manager based on intent.
- Graceful hang-up logic when one side disconnects.
- Caller ID passthrough (if your provider and trunk allow it).

## Architecture

```
PSTN / SIP Provider
        |
     Asterisk
        |
   LiveKit SIP
        |
    LiveKit Room
        |
  Python Voice Agent
        |
  (transfer back via SIP)
        |
    Asterisk -> CRM/Odoo
```

## Requirements

### System

- Linux host (Ubuntu 20.04+ recommended)
- Python 3.10+
- Asterisk 18+ (PJSIP)
- Redis (for LiveKit)
- LiveKit Server
- LiveKit SIP Gateway
- Odoo (if you want CRM integration)

### Python

Install Python dependencies:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Additional Tools

- `ffmpeg` (recommended)
- `curl` or `jq` (optional, for API calls)

See `docs/REQUIREMENTS.md` for the full list and notes.

## Repository Layout

```
AI Call Center/
  README.md
  LICENSE
  .env.example
  .gitignore
  requirements.txt
  configs/
    livekit.yaml
    sip.yaml
    asterisk_pjsip.conf.example
    asterisk_extensions.conf.example
    odoo_pbx_settings.example
    sip_inbound_trunk.json
    sip_inbound_trunk_update.json
    sip_outbound_trunk.json
    sip_dispatch_rule.json
  agents/
    realtime_agent.py
  scripts/
    run_services.sh
    run_agent.sh
  docs/
    ARCHITECTURE.md
    REQUIREMENTS.md
    SETUP.md
    ODOO.md
    TROUBLESHOOTING.md
    SECURITY.md
```

## Quick Start

1) Copy `.env.example` -> `.env` and fill in values.
2) Start services (usually in separate terminals):

```bash
bash scripts/run_services.sh
```

3) Start the agent:

```bash
bash scripts/run_agent.sh
```

## Detailed Setup

- End-to-end setup: `docs/SETUP.md`
- Architecture notes: `docs/ARCHITECTURE.md`
- Odoo integration: `docs/ODOO.md`

## Agent Behavior

See `agents/realtime_agent.py`:

- Greets the caller and lists product categories.
- Asks what the caller needs.
- Calls `transfer_to_manager` when interest is clear.
- Falls back to the administrator or final message if no manager answers.
- Language is chosen per turn and must stay consistent (English or Tajik).

## Security Notes

- This sample includes **no** real keys, numbers, or passwords.
- Keep secrets in `.env` and never commit them.

## License

MIT (see `LICENSE`).
