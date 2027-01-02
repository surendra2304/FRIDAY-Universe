# Freefall Linux preview companion (v0.3.0)

This companion does **not** expose the desktop, a Freefall task, an arbitrary command, or a provider key to cloud FRIDAY. It adds a read-only `laptop_freefall_status` capability to the existing authenticated laptop tunnel. A connected Dot desktop is not a FRIDAY laptop tunnel.

## Verified upstream boundaries

- Official release: https://github.com/walidboulanouar/freefall/releases/tag/v0.3.0 (Linux x86_64 preview). The official `SHA256SUMS` AppImage entry is `40750bd353c954faa61611cdf4afc6e819dec972d1028a6199eb9b20e6834327`. Install at `~/.local/bin/freefall` as the normal desktop user only after checking this digest.
- Tagged [client documentation](https://github.com/walidboulanouar/freefall/blob/v0.3.0/clients/README.md): Wayland screen capture needs the ScreenCast portal and PipeWire; private mode is one selected app window, bound by the owner's portal choice. Background uses AT-SPI and requires a working stop shortcut; Linux headless client refuses Drive.
- Tagged [MCP source](https://github.com/walidboulanouar/freefall/blob/v0.3.0/src/freefall/mcp/__init__.py): stdio is supported by the Python CLI, HTTP binds only to loopback with a bearer token. With no attached app, MCP may fall back to a local Session. Detached `observe`, `act`, and `run_task` can start capture, so this bridge **never invokes them**. The AppImage's launcher exposes brain/client, not a persistent Linux MCP-controlled UI session.
- Tagged [client command implementation](https://github.com/walidboulanouar/freefall/blob/v0.3.0/clients/core/src/session.rs) explicitly refuses real `open` on Windows/Linux clients; dry-run only plans it. FRIDAY native typed app/URL/search actions remain separate. Do not claim Freefall opened anything based on a dry-run acknowledgement.
- A stock Linux no-text run checks connectivity and exits without a frame; it does not stay attached waiting for cloud instructions. The macOS voice overlay is not established on this Linux preview.

## Probe contract

On Linux, the companion checks the pinned AppImage as a normal-user, executable regular file and hashes it with bounded streaming. It checks only the default private directory/socket `~/.freefall/control-8765.sock`, refuses symlinks, foreign uid and insecure directory permissions, and checks same-user socket peer credentials. It sends the single fixed `{"op":"tasks"}` metadata request directly to the official control socket that MCP uses. Unlike MCP, it never falls back to capture. It does not send any task text, task id, screenshot, provider detail, or raw error across the cloud tunnel. Response fields:

- `installed_verified`: exact pinned local binary observed, not a guarantee of runtime readiness.
- `session_attached`: the default same-user control socket reports one existing app session. No socket/reply, multiple sessions or malformed receipt are unavailable or ambiguous, not inferred healthy.
- `private_session_verified` and `action_execution_verified`: always false. The status probe is not consent, mode attestation, or authority to act.
- `control_port`: 8765, the only default local endpoint checked.

## Next acceptance steps

First test the release's isolated fake demo with an empty profile, a loopback-only brain, `fake:demo` planner and `local` decider; the client uses `--fake --mode dry-run --text hi` and a temporary localhost brain URL. This is **not** real screen/control. A user-initiated first real test can choose an already-open harmless app such as KCalc; show the provider disclosure, require user selection of only that app in the Wayland portal, and start in dry-run. A later Background test is scoped to that app and needs local AT-SPI/stop-monitor proof. Never automatically accept a portal dialog, set `--yes`, start a remote brain, or enable Drive on this preview.

Where supported, the tagged ChatGPT-plan provider uses an installed trusted Codex CLI with `FREEFALL_CODEX_BIN` and `FREEFALL_PROVIDER=chatgpt:`; verify `codex login status` only, without reading or copying credentials. Real model requests can consume the user's ChatGPT plan; disclosure must name that recipient. A valid CLI login does not establish that the provider or portal works until the user's test succeeds.

Before any durable FRIDAY/Freefall action integration: design an explicit single-device narrow owner challenge with short expiry and replay protection, local allowlist of action kinds and target app, one-session capture/stop/consent proof, and exact per-action ack/readback. Keep Freefall local; no exposed port, broad control key, remote shell, or automatic screenshot transfer. The read-only capability is a prerequisite, not a completed action adapter. Existing FRIDAY laptop pairing must separately be established with owner review.


## Scoped laptop client review (not yet a live pairing)

The client defaults to one locally approved scoped session. Start it manually with a stable device ID and the owner-issued single-session `fdt1.` token at the hidden prompt (or a deliberately supplied `FRIDAY_DEVICE_TOKEN` environment variable), for example:

```sh
python3 scripts/laptop_bridge_client.py --laptop-id my-laptop
# Optional local scope, selected deliberately:
python3 scripts/laptop_bridge_client.py --laptop-id my-laptop --allow-browser --allow-app kcalc
```

Without flags, the only local capability is `freefall_status`. Browser scope checks strict public HTTP(S) targets and all local DNS addresses before navigation; web redirects and DNS changes after validation still need truthful effect evidence. App scope accepts only exact user-selected IDs in a fixed native GUI catalog, resolves trusted executable locations locally and adds no launch arguments. No files, screenshots, pointer/keyboard, shell, system control, or arbitrary remote paths. The initial catalog contains `kcalc`, `firefox`, `chrome`, `dolphin`, `kate`, `libreoffice`; absence is reported rather than guessing.

Scoped transport is pinned to the existing FRIDAY HTTPS/WSS origin and the separate /friday/api/laptop/scoped/connect/{device_id} path. The one-use token is sent only in the dedicated X-Friday-Device-Token header. No shared control key, query token, fallback, auto-reconnect or persistent service. Hello and server welcome negotiate the intersection of local and server capabilities/app IDs; the client refuses mismatched device/protocol, unknown scope, expired session, malformed/duplicate request ID and extra args. A server welcome is not a local approval; the local selection and server action authorization are independent. Session lifespan is at most 30 minutes, disconnect requires fresh pairing. Results are correlated acknowledgements, not independent proof of page rendering/app window effect.

The scoped server route and device pairing authority are separate work and **must be reviewed and integrated before this client is paired**. Do not try the scoped URL against production until the server route is installed and owner authorization can be verified. Legacy broad client behavior is retained only behind the explicit `--legacy-broad-control` flag for existing integrations; never use this option as a workaround for a failed scoped pairing. Do not store a broad key or enable shell/capture to make initial pairing work. Existing legacy installations need deliberate migration before a new client is shipped.
