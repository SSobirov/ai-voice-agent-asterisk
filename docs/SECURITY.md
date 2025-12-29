# Security

## Secrets

- Never commit real keys or passwords.
- Keep secrets in `.env` or a secret manager.
- Use separate keys for dev and prod.

## Network

- Close unused ports.
- Restrict access to LiveKit Server and SIP Gateway by IP.
- Use TLS for SIP and media where possible.

## Logs and PII

- Avoid logging sensitive data.
- Limit access to call recordings and logs.
- Follow local regulations on call recording and consent.

## Updates

- Keep LiveKit, Asterisk, and dependencies updated.
- Monitor security advisories.
