# Troubleshooting

## SIP INVITE failed: 404 Not Found

**Cause**

- Extension does not exist in Asterisk.
- Extension is not registered.
- Dialplan does not route to the correct context.

**Fix**

- Verify registration.
- Ensure extension values match those in `PRODUCT_MAP`.
- Check the dialplan context and rules.

## No audio / one-way audio

- Verify RTP port range and firewall rules.
- Confirm the RTP range in `sip.yaml` matches your network.

## Agent closes the room too early

- Review `RoomInputOptions.delete_room_on_close`.
- Ensure you only call `end_call` after final audio is played.

## Error: STT does not support streaming

```
RuntimeError: The STT ... does not support streaming
```

**Fix**

- Add VAD (voice activity detection) to `AgentTask/VoiceAgent`.
- Or use a streaming-capable STT engine.

## Error: trying to generate speech from text without a TTS model

**Fix**

- Use a Realtime model with speech output, or
- Add a TTS model plugin.

## Error: Connector is closed while deleting room

This usually happens during shutdown when the HTTP client is already closed.
If calls terminate correctly, it can be ignored.
