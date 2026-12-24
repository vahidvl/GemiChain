# GemiChain — User Guide

## Install
Download `GemiChain-0.1.0.exe` from Releases, verify it against
`SHA256SUMS.txt`, and run it. Windows SmartScreen may warn because the
build is unsigned: **More info → Run anyway**.

## First connection
1. Pick the folder Gemini may work in.
2. Click **Connect Gemini**.
3. Sign in to Tailscale when the browser opens (free account), and approve
   Funnel the first time.
4. Choose your browser and profile in the picker; Gemini Developer Mode
   opens and your private link is already on the clipboard.
5. Paste the link as a *Streamable HTTP* Custom App and save.

Your link stays the same across restarts — paste it once.

## Everyday use
- Mention `@YourApp` in a Gemini chat and ask it to read or edit files in
  your folder. Writes go through Gemini's Allow/Deny card.
- The tray icon shows status; right-click for Open, Copy link, Restart,
  Stop, Run at startup, and Quit.
- Closing the window tucks GemiChain into the tray.

## Troubleshooting
- **Stuck on Connect Tailscale:** Tailscale must be running and signed in.
  If its icon is missing near the clock, open it from the Start menu —
  especially after a PC restart.
- **Funnel error:** approve Funnel in the browser page GemiChain opens,
  then click Connect again.
- **Link stopped working:** click Restart in GemiChain; the link does not
  change.
- **Treat the link like a password:** never share it or show it in
  screenshots.
