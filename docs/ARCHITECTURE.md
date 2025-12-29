# Architecture

This document explains the end-to-end call flow for a voice AI call center using Asterisk + LiveKit + LiveKit SIP + a Python agent.

## Components

- **SIP Provider** - inbound/outbound PSTN connectivity.
- **Asterisk** - call routing, internal extensions, CRM bridge.
- **LiveKit Server** - rooms, participants, media.
- **LiveKit SIP Gateway** - SIP <-> LiveKit bridge.
- **Voice Agent (Python)** - STT, LLM, TTS or Realtime speech.
- **CRM/ERP (optional)** - customer records, managers, call history.

## Inbound Call Flow

1. Caller dials a DID from the provider.
2. Provider delivers the call to Asterisk.
3. Asterisk sends a SIP INVITE to LiveKit SIP (inbound trunk).
4. LiveKit SIP creates a Room and adds the SIP participant.
5. Python agent joins the Room and begins the dialog.
6. When intent is clear, the agent initiates a transfer:
   - LiveKit SIP creates a new SIP participant via the outbound trunk.
   - Asterisk routes the call to the target extension/queue.
7. When the call ends, the agent closes the session or the room.

## Outbound Call Flow (optional)

1. CRM/operator creates an outbound call in Asterisk.
2. Asterisk can route the call to LiveKit SIP if AI agent assistance is required.
3. LiveKit SIP creates a Room and attaches the agent.

## Caller ID Handling

LiveKit SIP can expose the caller number as participant attributes such as:

- `sip.phoneNumber`
- `sip.phoneNumberE164`
- `sip.from`

The agent can reuse this value as `sip_number` when creating a transfer.

## Language Policy

- Detect or set the response language per caller turn.
- Do not mix languages in the same response.
- The sample supports **English** and **Tajik**; update as needed.

## Session Closure

Two common strategies:

- Close the room immediately after a successful transfer.
- Keep the agent in the room (muted) to close the call cleanly when one side hangs up.

Choose based on your contact-center workflow.
