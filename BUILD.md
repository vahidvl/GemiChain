# Build GemiChain yourself (Windows)

One-time setup:
1. Install Rust from https://rustup.rs (default options).
2. WebView2 is preinstalled on Windows 11.

Then in this folder, in PowerShell:
```powershell
.\build.ps1
```
The result lands in `build\GemiChain-local.exe`.
If PowerShell blocks the script, run once:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`
