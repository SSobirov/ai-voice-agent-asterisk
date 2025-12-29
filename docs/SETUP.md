# Setup Guide

This guide covers the full flow: Asterisk -> LiveKit SIP -> Voice Agent -> Odoo.
All values are placeholders.

## 1) Environment Variables

Copy `.env.example` to `.env` and fill in values.

```
LIVEKIT_URL=ws://localhost:7880
LIVEKIT_API_KEY=YOUR_LIVEKIT_API_KEY
LIVEKIT_API_SECRET=YOUR_LIVEKIT_API_SECRET

SIP_TRUNK_ID=ST_YOUR_TRUNK_ID
SIP_FROM_NUMBER=YOUR_OUTBOUND_CALLER_ID

OPENAI_API_KEY=YOUR_OPENAI_API_KEY
REALTIME_MODEL=gpt-realtime
REALTIME_VOICE=YOUR_VOICE_ID

AGENT_NAME=AGENT_NAME
ASSISTANT_NAME=ASSISTANT_NAME

COMPANY_NAME=COMPANY_NAME
COMPANY_ADDRESS=COMPANY_ADDRESS
COMPANY_PHONE=COMPANY_PHONE
COMPANY_WEBSITE=COMPANY_WEBSITE
COMPANY_HOURS=COMPANY_WORKING_HOURS

SUPPORTED_LANGUAGES=en,tg
LANGUAGE_TARGET=auto

DIRECT_CALL_PART_1=XX
DIRECT_CALL_PART_2=XXX
DIRECT_CALL_PART_3=XXXX
```

## 2) LiveKit Server

Edit `configs/livekit.yaml` and make sure keys match `.env`.

Start:

```bash
livekit-server --config configs/livekit.yaml
```

## 3) LiveKit SIP Gateway

Edit `configs/sip.yaml`.

Start:

```bash
sip --config configs/sip.yaml
```

## 4) SIP Trunks (LiveKit)

Use the sample JSON files to create/update trunks and dispatch rules:

- `configs/sip_inbound_trunk.json`
- `configs/sip_outbound_trunk.json`
- `configs/sip_dispatch_rule.json`

Replace placeholders with your provider numbers, Asterisk address, and agent name.

## 5) Asterisk

Use the example configs as a template:

- `configs/asterisk_pjsip.conf.example`
- `configs/asterisk_extensions.conf.example`

Key points:

- Register with your SIP provider (PJSIP `registration`).
- Define internal manager extensions.
- Route inbound calls to LiveKit SIP.
- Route calls from LiveKit SIP to internal extensions.

## 6) Odoo

See `docs/ODOO.md` and `configs/odoo_pbx_settings.example`.

Typical steps:

- Install Odoo.
- Install a PBX integration module (e.g., a SIP/AMI connector).
- Configure the Asterisk host, SIP domain, and user mapping.
- Ensure your CRM users are mapped to extensions.

## 7) Start the Agent

```bash
python3 agents/realtime_agent.py dev
```

## 8) Test the Flow

- Call a DID -> verify the agent answers.
- Say a product keyword -> verify transfer to the correct manager.
- End either side -> ensure the other side disconnects cleanly.
