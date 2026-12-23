# GemiChain UI — approved design (Vahid, 2026-12-22)

Reference mockups approved as-is: `files/ui-mockups/` in the goal workspace
(start / setting-up / connected). Build must match them as closely as
possible — same layout, copy, colors, spacing.

## Hard requirements
- **Fixed window size** across all three screens; no resizing/jumping
  between states (mockups differed in size — the app must not).
- **Motion**: smooth, polished transitions — screen cross-fade/slide,
  checklist check draw-in, progress bar easing, button hover/press,
  success check pop. 60fps, no jank.
- **System tray**: icon lives in the tray (bottom), rich tooltip
  (status, folder, link state), tray menu (Open, Copy link, Restart,
  Stop, Quit).
- **Toast notifications**: small slide-in notices for events
  (connected, link copied, gateway stopped, error) — informative,
  never nagging; respect a mute/quiet setting.
- **Subtle sounds**: tiny soft cues for success / notice / error,
  mutable, off-switch remembered.
- **Run at startup**: ask once (not repeatedly), register per OS
  (Windows Run key, Linux autostart .desktop, macOS LaunchAgent),
  removable from settings/tray.
- Guided, one big button, browser opened automatically for the two
  consent steps, link auto-copied, Gemini auto-opened.

## Technology
Rust + Tauri 2 (decided with Vahid, 2026-12-22, replacing the Python/Qt
prototype): HTML/CSS UI for pixel-faithful layout and motion, native
tray/autostart/clipboard/notifications, small fast binary on
Windows/Linux/macOS. Pure logic in `crates/onelatch-core` (unit-tested),
pipeline in `src-tauri/src/pipeline.rs`, UI in `ui/index.html`.
Window: fixed 480x720, non-resizable. The Python code under `src/`
remains as the reference prototype until the Rust build is verified.
