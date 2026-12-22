"""GemLatch OneClick — Windows GUI (tkinter, stdlib only).

Flow: pick a folder -> click "Set up" -> sign in to Tailscale when asked
-> approve Funnel once -> paste the clipboard URL into Gemini Developer
Mode. Everything else (verified GemLatch download, Tailscale install,
hardened config, gateway + Funnel start, URL build) is automatic.

The full MCP URL is only ever placed on the clipboard; the UI shows it
masked. Nothing secret is logged.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import threading
import urllib.request
import webbrowser
import zipfile
from pathlib import Path

try:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
except ImportError:  # headless test environments
    tk = None  # type: ignore

from .core import (
    GEMINI_DEVMODE_URL, GEMLATCH_RELEASES_API, build_mcp_url, funnel_args,
    gateway_args, hardened_allowlist, mask_url, parse_funnel_host,
    parse_sha256sums, verify_sha256,
)

APP_DIR = Path.home() / ".gemlatch-oneclick"
RUNTIME = APP_DIR / "runtime"


def _run(args: list[str], timeout: int = 120) -> subprocess.CompletedProcess:
    return subprocess.run(args, capture_output=True, text=True,
                          timeout=timeout, check=False)


def tailscale_present() -> bool:
    return shutil.which("tailscale") is not None


def tailscale_logged_in() -> bool:
    if not tailscale_present():
        return False
    out = _run(["tailscale", "status", "--json"], timeout=30)
    try:
        return json.loads(out.stdout).get("BackendState") == "Running"
    except (ValueError, AttributeError):
        return False


def install_tailscale(log) -> None:
    log("Installing Tailscale via winget…")
    _run(["winget", "install", "--id", "Tailscale.Tailscale", "-e",
          "--accept-source-agreements", "--accept-package-agreements"],
         timeout=600)


def download_gemlatch(log) -> Path:
    """Download the official Windows release and verify its SHA256
    against the release's own SHA256SUMS.txt before extracting."""
    APP_DIR.mkdir(parents=True, exist_ok=True)
    exe = APP_DIR / "gemlatch.exe"
    req = urllib.request.Request(
        GEMLATCH_RELEASES_API, headers={"User-Agent": "gemlatch-oneclick"})
    with urllib.request.urlopen(req, timeout=60) as r:
        release = json.load(r)
    assets = {a["name"]: a["browser_download_url"]
              for a in release.get("assets", [])}
    zip_name = next((n for n in assets
                     if "windows" in n.lower() and n.endswith(".zip")), None)
    sums_name = next((n for n in assets if "SHA256SUMS" in n), None)
    if not zip_name or not sums_name:
        raise RuntimeError("Official release assets not found; "
                           "download manually from GitHub Releases.")
    log(f"Downloading {zip_name} from the official GemLatch release…")
    with urllib.request.urlopen(assets[zip_name], timeout=300) as r:
        blob = r.read()
    with urllib.request.urlopen(assets[sums_name], timeout=60) as r:
        sums = parse_sha256sums(r.read().decode())
    if zip_name not in sums or not verify_sha256(blob, sums[zip_name]):
        raise RuntimeError("SHA256 verification FAILED — refusing to run "
                           "an unverified binary.")
    log("SHA256 verified ✓")
    zip_path = APP_DIR / zip_name
    zip_path.write_bytes(blob)
    with zipfile.ZipFile(zip_path) as z:
        for member in z.namelist():
            if Path(member).name == "gemlatch.exe":
                exe.write_bytes(z.read(member))
                break
    if not exe.exists():
        raise RuntimeError("gemlatch.exe not found inside the release zip.")
    return exe


def setup(workspace: Path, log, ask_login, ask_funnel, done) -> None:
    """Run the pipeline on a worker thread. ask_* callbacks block until
    the user confirms the manual consent step in the UI."""
    try:
        RUNTIME.mkdir(parents=True, exist_ok=True)
        exe = download_gemlatch(log)
        if not tailscale_present():
            install_tailscale(log)
        if not tailscale_logged_in():
            log("Tailscale needs your sign-in (browser will open).")
            subprocess.Popen(["tailscale", "login"])
            ask_login()
        allowlist = APP_DIR / "allowlist.toml"
        allowlist.write_text(hardened_allowlist(), encoding="utf-8")
        key_file = RUNTIME / "secret.key"
        log("Starting GemLatch gateway on 127.0.0.1:3006 (safe mode)…")
        subprocess.Popen(
            gateway_args(exe, workspace, allowlist, key_file),
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        log("Opening Tailscale Funnel (stable HTTPS URL)…")
        out = _run(funnel_args(), timeout=120)
        host = parse_funnel_host(out.stdout + out.stderr)
        if host is None:
            ask_funnel()  # first time: user approves Funnel in browser
            out = _run(["tailscale", "funnel", "status"], timeout=60)
            host = parse_funnel_host(out.stdout + out.stderr)
        if host is None:
            raise RuntimeError("Funnel did not come up. Run "
                               "`tailscale funnel status` to inspect.")
        key = key_file.read_text(encoding="utf-8").strip()
        url = build_mcp_url(host, key)
        done(url)  # UI: clipboard + masked display + open Gemini
    except Exception as exc:  # surface, never swallow
        log(f"✗ {exc}")
        done(None)


def main() -> int:
    if tk is None:
        print("tkinter unavailable", file=sys.stderr)
        return 1
    root = tk.Tk()
    root.title("GemLatch OneClick")
    root.geometry("560x460")
    ws_var = tk.StringVar(value=str(Path.home() / "GemLatchWorkspace"))
    status = tk.StringVar(value="Pick the folder Gemini may work in, "
                                "then click Set up.")
    log_box = tk.Text(root, height=12, state="disabled")

    def log(msg: str) -> None:
        root.after(0, lambda: (log_box.configure(state="normal"),
                               log_box.insert("end", msg + "\n"),
                               log_box.configure(state="disabled"),
                               log_box.see("end")))

    def ask(title: str, body: str):
        ev = threading.Event()
        root.after(0, lambda: (messagebox.showinfo(title, body), ev.set()))
        ev.wait()

    def done(url: str | None) -> None:
        def ui() -> None:
            if url:
                root.clipboard_clear()
                root.clipboard_append(url)
                status.set(f"Ready ✓  {mask_url(url)}\n"
                           "Full URL copied — paste it into Gemini "
                           "Developer Mode (Streamable HTTP) and save.")
                webbrowser.open(GEMINI_DEVMODE_URL)
            else:
                status.set("Setup did not finish — see log above.")
        root.after(0, ui)

    ttk.Label(root, text="Workspace folder").pack(anchor="w", padx=12, pady=(12, 0))
    row = ttk.Frame(root); row.pack(fill="x", padx=12)
    ttk.Entry(row, textvariable=ws_var).pack(side="left", fill="x", expand=True)
    ttk.Button(row, text="Browse…", command=lambda: ws_var.set(
        filedialog.askdirectory() or ws_var.get())).pack(side="left", padx=6)
    ttk.Button(root, text="Set up — connect Gemini to this folder",
               command=lambda: threading.Thread(
                   target=setup,
                   args=(Path(ws_var.get()), log,
                         lambda: ask("Sign in to Tailscale",
                                     "Finish sign-in in the browser, "
                                     "then click OK."),
                         lambda: ask("Approve Funnel",
                                     "Approve Funnel in the browser "
                                     "page Tailscale opened, then OK."),
                         done),
                   daemon=True).start()).pack(pady=12)
    ttk.Label(root, textvariable=status, wraplength=520).pack(padx=12)
    log_box.pack(fill="both", expand=True, padx=12, pady=12)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
