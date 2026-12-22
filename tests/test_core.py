import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from oneclick.core import (  # noqa: E402
    MANUAL_STEPS, SetupState, Step, build_mcp_url, funnel_args,
    gateway_args, hardened_allowlist, mask_url, parse_funnel_host,
    parse_sha256sums, verify_sha256,
)

KEY = "Ab3dEf6hIjKlMnOpQrStUvWxYz0123456789-_abcd"  # fake, 43 chars


def test_allowlist_is_safe_by_default():
    toml = hardened_allowlist()
    assert "allow_shell_exec = false" in toml
    assert "enable_delegate = false" in toml
    assert "block_sensitive_files = true" in toml
    assert '".env*"' in toml and '"**/*.key"' in toml


def test_allowlist_narrowed_globs():
    toml = hardened_allowlist(["src/**", "docs/**"])
    assert 'allowed_write_globs = ["src/**", "docs/**"]' in toml


def test_sha256_verify():
    data = b"gemlatch-release-bytes"
    good = hashlib.sha256(data).hexdigest()
    assert verify_sha256(data, good)
    assert verify_sha256(data, good.upper())
    assert not verify_sha256(data, "0" * 64)
    assert not verify_sha256(data, "not-a-hash")


def test_parse_sha256sums():
    text = f"{'a' * 64}  gemlatch-windows.zip\n{'b' * 64} *SHA256SUMS.txt\njunk\n"
    sums = parse_sha256sums(text)
    assert sums["gemlatch-windows.zip"] == "a" * 64
    assert sums["SHA256SUMS.txt"] == "b" * 64


def test_parse_funnel_host():
    out = "https://desktop-m1qb4vc.tail8785f4.ts.net (Funnel on)\n|-- / proxy http://127.0.0.1:3006"
    assert parse_funnel_host(out) == "desktop-m1qb4vc.tail8785f4.ts.net"
    assert parse_funnel_host("Funnel is off") is None


def test_build_and_mask_url():
    url = build_mcp_url("desktop-x.tail1.ts.net", KEY)
    assert url == f"https://desktop-x.tail1.ts.net/mcp/{KEY}"
    masked = mask_url(url)
    assert KEY not in masked
    assert masked.startswith("https://desktop-x.tail1.ts.net/mcp/Ab")
    assert masked.endswith(KEY[-2:])


def test_build_url_rejects_bad_key():
    for bad in ["", "has space", "a/b"]:
        try:
            build_mcp_url("h.ts.net", bad)
            raise AssertionError(f"accepted bad key {bad!r}")
        except ValueError:
            pass


def test_gateway_binds_loopback_only():
    args = gateway_args(Path("gemlatch.exe"), Path("C:/ws"),
                        Path("allowlist.toml"), Path("secret.key"))
    assert args[args.index("--host") + 1] == "127.0.0.1"
    assert "--enable-delegate" not in args


def test_funnel_args():
    assert funnel_args() == ["tailscale", "funnel", "--bg", "--yes",
                             "--https=443", "http://127.0.0.1:3006"]


def test_state_machine_and_manual_steps():
    state = SetupState(workspace=Path("C:/ws"))
    assert state.next_step() is Step.CHECK_PREREQS
    for step in Step:
        state.mark(step)
    assert state.complete
    # The three consent steps must stay manual by design.
    assert MANUAL_STEPS == {Step.TAILSCALE_LOGIN, Step.ENABLE_FUNNEL,
                            Step.OPEN_GEMINI}
    # State must never carry the secret.
    assert KEY not in repr(state)
