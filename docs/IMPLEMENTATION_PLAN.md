# Implementation Plan

Goal: a public, open-source Windows app that takes a user from download to
"Gemini Web is coding in my local folder" in **three clicks and one
sign-in**, built on [GemLatch](https://github.com/DicSeek/gemlatch)
(GPL-3.0-only) + Tailscale Funnel. Free tier first; a hosted-relay paid
tier only after demand is proven.

## What "one click" can and cannot automate

Automated by the app:

- Download GemLatch from the official GitHub release + **SHA256 verify**
  against the release's `SHA256SUMS.txt` (refuse to run on mismatch).
- Install Tailscale via `winget` if missing.
- Write a hardened `allowlist.toml` (shell off, delegate off, redaction on,
  writes confined to the chosen workspace, secret files forbidden).
- Start the gateway bound to `127.0.0.1:3006`; GemLatch generates its own
  256-bit key.
- Enable Tailscale Funnel (`--https=443`) → stable `*.ts.net` URL.
- Build the MCP URL, put it **on the clipboard only** (masked in UI,
  never logged), open Gemini Developer Mode.

Manual by design (user consent, cannot/should not be automated):

1. Tailscale sign-in.
2. First-time Funnel enablement approval.
3. Pasting the URL into Gemini Developer Mode and saving the Custom App.

## Architecture

- **Core** (`src/oneclick/core.py`): pure-stdlib, platform-independent
  state machine + config/URL/hash logic. Unit-tested anywhere.
- **App** (`src/oneclick/app.py`): tkinter GUI + Windows process handling
  (winget, tailscale CLI, gateway subprocess). Stdlib only — no runtime
  dependencies to audit.
- **Packaging**: PyInstaller one-file `.exe` built by GitHub Actions on a
  Windows runner; release artifacts carry SHA256 sums. Expect a Windows
  SmartScreen warning until the binary earns reputation / is signed.
- **Gateway**: upstream GemLatch binary, downloaded at runtime from the
  official release — not bundled, not forked into the app. A fork of
  GemLatch is kept for study/upstream PRs; if we ever ship a modified
  gateway, its source ships too (GPL-3.0).

## MVP (v0.1) definition

In scope — a stranger on Windows can, unaided:

1. Download one `.exe`, run it (SmartScreen "Run anyway" documented).
2. Pick a workspace folder, click **Set up**.
3. Sign in to Tailscale, approve Funnel, paste URL into Gemini.
4. Ask Gemini to read a file in that folder and get a correct answer;
   a write request shows Gemini's Allow/Deny card.
5. Close/reopen the app: status shows gateway + Funnel state, one click
   to restart, one click to stop everything and close the Funnel.

Out of scope for v0.1: macOS/Linux, delegate/swarm mode, shell exec,
multi-workspace, auto-update, code signing, hosted relay, accounts.

Acceptance tests:

- Core unit tests green in CI (config safety, hash verify, URL masking,
  funnel parsing, state machine, manual-step invariants).
- Clean-VM walkthrough (Windows 11, no Tailscale/GemLatch preinstalled)
  timed end-to-end; target < 5 minutes including sign-in.
- Failure drills: hash mismatch refuses to run; Funnel off → clear
  recovery message; port 3006 busy → detected, explained, not killed
  silently; key/URL absent from logs and disk (grep the app dir).

## Action plan

### Short term (v0.1, ~1–2 weeks of daily iterations)

- [x] Core logic + unit tests (config, hashing, URL, state machine)
- [x] GUI skeleton with full setup pipeline
- [ ] GitHub repo public + fork of GemLatch for reference/upstream
- [ ] CI: tests on push; Windows PyInstaller build artifact
- [ ] Clean-VM end-to-end test; fix the top 3 friction points
- [ ] README with screenshots/GIF, troubleshooting (SmartScreen,
      English (US) UI requirement, region eligibility, Funnel approval)
- [ ] v0.1.0 release with SHA256 sums; announce where GemLatch users are

### Mid term (v0.2–v0.5, demand-driven)

- Status dashboard: gateway/Funnel health, restart/stop, key rotation,
  workspace switching with narrowed write globs per project.
- Doctor mode: one-click diagnosis (port, tunnel, key, Gemini-side
  checklist) with copyable, secret-free report.
- macOS + Linux builds; auto-update with signed checksums.
- Optional profiles: read-only, docs-only, full-workspace; delegate mode
  behind an explicit advanced toggle with its own warnings.
- Code signing to remove SmartScreen friction; winget package.
- Demand metrics that respect privacy: GitHub stars/downloads/issues
  only — no in-app telemetry.

### Long term (the complete, monetized version)

Free forever: everything above with the user's own Tailscale.

Paid tier — hosted relay (see [RELAY.md](RELAY.md)):

- Stable personal subdomain on port 443; **no Tailscale account, no
  sign-in, no Funnel approval** — install, pick folder, paste URL.
- Works on networks where Tailscale/cloudflared are blocked (443 only).
- End-to-end design so the relay cannot read user code (see RELAY.md);
  transparent statement of exactly what transits the server.
- Multi-device workspaces, team seats, priority support, managed
  updates, audit log of tool calls (metadata only, opt-in).
- Pricing validated against ngrok/Tailscale paid tiers before launch;
  free tier never crippled to force upgrades.

Also long term: own gateway implementation behind the same MCP protocol
if upstream direction diverges (protocol is standard; switching cost is
contained), and upstream contributions back to GemLatch.

## Risks & mitigations

- **Google changes Developer Mode eligibility/terms** → the app is a
  setup convenience for an official feature; no OAuth proxying, no quota
  circumvention. If Google closes it, the relay/gateway still serve
  other MCP clients.
- **GPL obligations** → app is GPL-3.0-only, source public, upstream
  copyright preserved, binary downloaded not redistributed.
- **SmartScreen / AV false positives** (PyInstaller) → reproducible CI
  builds, published hashes, code signing in mid term.
- **Tailscale Funnel limits/policy** → relay tier is the hedge; ngrok
  documented as fallback.
- **Secret leakage** → clipboard-only URL, masked UI, no logs, tests
  assert state never carries the key.
