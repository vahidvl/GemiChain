# Hosted Relay (paid tier design)

## Why
The free path needs a Tailscale account, sign-in, and one-time Funnel
approval, and can fail on restricted networks. The paid tier removes
all three: install → pick folder → paste URL. It is also the
monetization: we sell convenience and reliability, never the
open-source app itself.

## Shape
- User gets a stable subdomain, e.g. `you-7f3a.relay.example.com`, on
  port 443. The desktop app opens an outbound TLS connection to the
  relay (works behind NAT and on 443-only networks; no inbound ports).
- Gemini connects to `https://you-7f3a.relay.example.com/mcp/<key>`;
  the relay forwards the MCP stream to the user's app, which forwards
  to the local GemLatch gateway on loopback.
- MCP traffic is text/code — light. One modest VPS should serve
  hundreds of mostly-idle users; scale horizontally by subdomain shard.

## Privacy — the hard requirement
Forwarding plaintext MCP means the relay *could* read user code. That
is unacceptable as a silent default. Design targets, in order:
1. **End-to-end encryption** between Gemini-facing endpoint and the
   desktop app is impossible if Gemini must speak plain HTTPS MCP to
   the subdomain — so the subdomain endpoint is where TLS terminates.
   Therefore: terminate TLS in a minimal, auditable forwarder, keep
   **zero payload logging**, no disk writes of bodies, memory-only
   streaming, and publish the forwarder source.
2. Per-user isolation: subdomain + key both required; rate limits;
   instant key/subdomain revocation from the app.
3. Transparency page stating exactly what transits the server, what is
   logged (connection metadata only, short retention), and the free
   Tailscale path as the zero-trust alternative for sensitive code.

If we cannot meet the transparency bar, we do not launch the relay.

## Business sketch
- Market check (2026-12-22): Tailscale Funnel and Cloudflare Tunnel are
  free; ngrok Hobbyist is $10/mo and even its free tier has a static
  domain. So the relay sells *zero accounts, zero login, works on
  blocked networks, safe defaults, support* — not "a tunnel".
  Fair band: **$3-5/mo or $29-39/yr**.
- Free: open-source app + user's own Tailscale, forever.
- Paid: relay subdomain, no-account setup, restricted-network support,
  multi-device, team seats, priority support.
- Price anchored against ngrok/Tailscale paid tiers; validate demand
  (waitlist + free-tier adoption) before building billing.
