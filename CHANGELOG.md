# Changelog

## v0.2.0 — 2026-12-24

- Chrome profile picker: profiles are preloaded at startup and listed in-app with thumbnail and account email; the chosen profile opens exactly, never the last-used one.
- Tailscale runs fully in the background for returning users — no window on your monitor. First-time users are taken straight to the sign-up page.
- Faster Connect: the verified GemLatch download is cached for 6 hours instead of re-downloading every time.
- A stale gateway holding port 3006 is cleared automatically.
- Security hardening: the private key is redacted from every log line, downloads are restricted to official GemLatch release URLs with a size cap, and a gateway that dies immediately no longer reports "connected".
- Added BUILD.md and build.ps1 for building from source on Windows.
- Docs: user guide and architecture overview.

## v0.1.0 — 2026-12-23
- First public release (Windows x64).
- Three-click setup: folder picker, verified GemLatch download, Tailscale
  sign-in/Funnel, stable private link copied to clipboard.
- Browser & profile picker opening Gemini Developer Mode.
- Premium three-screen UI, tray app, run-at-startup, subtle sounds.
- Security hardening: key redaction in logs, official-download allowlist,
  gateway liveness check.
