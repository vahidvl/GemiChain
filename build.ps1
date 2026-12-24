# GemiChain local build (Windows)
# Prereqs (one time): Rust via https://rustup.rs, and WebView2 (preinstalled on Win11).
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
cargo test -p onelatch-core
cargo build --release -p onelatch
New-Item -ItemType Directory -Force build | Out-Null
Copy-Item target\release\onelatch.exe build\GemiChain-local.exe -Force
Write-Host "Done: build\GemiChain-local.exe"
