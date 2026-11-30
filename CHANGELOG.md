# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

**This is `geriaune/gn-alarmoo`, a fork of [Csontikka/esphome-tailscale](https://github.com/Csontikka/esphome-tailscale).**
Entries from **v2.0.0 onward** are this fork's own changes, versioned independently
of upstream. Everything below `v2.0.0` (the `0.x` entries) is upstream
`esphome-tailscale`'s changelog, kept for reference/history since this project
vendors that code — those version numbers and issue/PR links refer to the
**upstream repository**, not this one.

## [Unreleased]

### Documentation
- **"How It Works" diagram redrawn** to show that on a v2 module Tailscale
  (WireGuard) runs on the ESP itself: the panel stream is encrypted on the chip
  before it goes out over Wi-Fi, crosses Wi-Fi, router and internet encrypted,
  and is only decrypted on the Home Assistant side. The v1 path is shown
  separately as unencrypted, LAN only.

### Changed
- `.vscode/` (local editor settings) is no longer tracked and is now in
  `.gitignore`.

## [2.3.3] — 2026-12-01

Documentation-only release. No firmware or config change: devices on 2.3.1 or
2.3.2 need no update.

### Documentation
- **README brought up to date with 2.3.x:** an ESPHome version table per
  release, the ESPHome 2026.11 TLS fix and the microlink sync (with
  `microlink/UPSTREAM`) under *About This Fork*, OTA encryption with the API key
  and `derp_tls_verify: false` in the secrets section, and a warning that upstream
  `oxan/esphome-stream-server` does not build on current ESPHome.

## [2.3.2] — 2026-12-01

CI-only release. No firmware or config change: devices on 2.3.1 need no update.

### CI
- `github/codeql-action` bumped from v4.37.3 to v4.39.5 (supersedes Dependabot PR #10).

## [2.3.1] — 2026-11-30

Fixes the build on ESPHome 2026.11, which failed for 2.3.0. Tested building and
connecting on ESPHome 2026.11.

### Fixed
- **Builds on ESPHome 2026.11 again.** ESPHome 2026.11 leaves the mbedTLS TLS
  stack, the `esp-tls` wrapper and the CA certificate bundle out of the build
  unless a component asks for them. The `tailscale` component did not ask, so
  microlink failed to compile (`implicit declaration of function
  'mbedtls_ssl_set_session'` in `ml_derp.c`). It now asks for TLS, the full CA
  bundle, SHA-384 and the optional TLS features, through ESPHome's own helpers.
  Without these, HTTPS `login_server` and the DERP relay could not work at all.
  On older ESPHome, which has no such helpers and keeps TLS on by default,
  nothing changes.
- **No more `Build flag '-I…microlink…' is ignored` warnings on ESPHome
  2026.11.** The microlink `-I` include flags are only passed on older ESPHome.
  On newer versions `add_idf_component()` already provides the include paths.

### CI
- The compile job no longer cancels the other configs when one fails.
- The microlink upstream check now tracks where `microlink/` is actually copied
  from (`Csontikka/esphome-tailscale`), recorded in `microlink/UPSTREAM`.

## [2.3.0] — 2026-11-30

Updates the vendored microlink to upstream v0.5.33, turns on DERP relay
certificate checks, and encrypts OTA uploads. **The `paradox-*.yaml` configs now
need ESPHome 2026.9.0 or newer**, and a device flashed with an OTA password needs
one migration install (see Security below). Tested with Headscale and Tailscale
on ESPHome 2026.9.0.

### Security
- **OTA uploads are encrypted in all `paradox-*.yaml` configs.** `ota:` now
  uses `encryption:`, which reuses the `api:` encryption key, in place of the
  placeholder `password:`. Firmware images are now encrypted and authenticated
  instead of being sent in plaintext behind a password, and about 3.5 KB of
  flash is freed. **Requires ESPHome 2026.9.0 or newer.** A device that already
  runs a password-protected firmware needs one migration install first: keep
  its old `password:` and uncomment `allow_plaintext_upload: true`, install,
  then remove both lines. The configs explain this in comments.
- **DERP relay TLS certificates are now verified by default.** New
  `derp_tls_verify:` option under `tailscale:` (default `true`), checked
  against the ESP-IDF public-CA bundle. Before, the DERP relay's certificate
  was never checked. Set `derp_tls_verify: false` only for a self-hosted relay
  with a private or self-signed CA. If verification fails, the boot log says so.
  The control-plane connection was already verified.

### Changed
- **Vendored microlink updated** to the copy shipped in upstream
  `Csontikka/esphome-tailscale` `3f53e67` (v0.5.33, 2026-11-29). The previous
  copy matched upstream `2527581` (v0.5.4, 2026-07-29). This pulls in the
  upstream microlink fixes from v0.5.5 to v0.5.33, including: single-core chips
  (ESP32-C3) no longer trip the task watchdog while connecting, the tunnel MTU
  is now 1280, WireGuard key and handshake lifetimes follow the protocol, an
  expired node key is replaced instead of being fatal, and DERP and DISCO are
  more reliable. `components/tailscale` stays on the 0.5.4-based code apart from the
  DERP certificate check and the node-key restart; the new microlink API is all
  additions.
- Our local `/key?v=88` fix is now upstream and was dropped. The two
  `__attribute__((unused))` warning silencers (`ml_h2.c`, `nacl_box.c`) were
  applied again.
- **`rgb_order: GRB` renamed to `channel_colors: GRB`** on the status LED
  (`esp32_rmt_led_strip`) in the v2 configs. ESPHome 2026.9 deprecates
  `rgb_order`, and it is removed in 2027.3.0. No change in behaviour.

### Fixed
- **An expired node key no longer needs a reboot.** When microlink replaces an
  expired node key while running, the component now stops the instance and
  starts a fresh one that registers with the new key.
- **No more `parse_esphome_version() is deprecated` warning.** The bundled
  `stream_server` component now reads ESPHome's version string itself, ahead of
  the function's removal in ESPHome 2027.2.0. It still requests UART RX
  loop-wakeups only on ESPHome 2025.12 to 2026.2. No change in behaviour.

## [2.2.1] — 2026-08-18

Documentation-only patch on top of v2.2.0. No functional change: the added line
is commented out in all three v1 configs.

### Documentation
- **`use_address` hint restored to the v1 configs**, with clearer wording on
  when to set it: `#  use_address: "192.168.0.x"  # set this AFTER you flash the
  ESP and connect to the WiFi network`. It had been dropped from
  `paradox-*-v1.yaml` when those configs moved to the ESP32-C3 in 2.2.0. On a v1
  module this is how you pin the module's LAN IP when mDNS discovery does not
  work on your network.

## [2.2.0] — 2026-08-18

Makes the ESP32-C3 the v1 module's shipped target instead of an option hidden
in comments. The v2 configs and the firmware itself are unchanged.

> ⚠️ **Upgrading from 2.1.x on an ESP32-S3 v1 module:** the v1 configs now carry
> C3 settings, so pulling this release and reflashing an S3 will not match your
> board. Replace the `esp32:` block with `board: esp32-s3-devkitc-1` and set
> `tx_pin: 19` / `rx_pin: 20` — see the pinout table in README.

### Changed
- **The v1 configs now target the ESP32-C3 directly** instead of shipping the
  S3 settings with the C3 alternatives commented out below them: `variant:
  esp32c3` with `flash_size: 4MB`, and `tx_pin: 6` / `rx_pin: 7` active. The
  `logger:` block falls back to ESPHome's defaults — routing logs to `UART0`
  only mattered for the S3 pinout, which put the panel on GPIO19/20.

### Documentation
- **README rewritten to match the C3-only v1 configs.** The board/pinout table
  now contrasts the two config sets as shipped (v1 → C3, v2 → S3) rather than
  describing lines to comment in and out, with a note on moving a v1 config to
  an S3. The `UART0` redirect note and the `logger:` snippet are marked v2-only.
- **XIAO ESP32-C3 pin labels noted** alongside the C3 UART pins: GPIO6 is
  silkscreened `D4` and GPIO7 is `D5` on that board, while `tx_pin`/`rx_pin`
  still take the GPIO number. Added to README and to the `uart:` comments in
  `paradox-*-v1.yaml`.

### Fixed
- **The upstream-check workflow can open issues again.** `check-upstream` called
  `github.rest.issues.create` with no `permissions:` block, so `GITHUB_TOKEN`
  fell back to the repository's read-only default and the step failed with
  "Resource not accessible by integration". Declared `contents: read` /
  `issues: write` at the job level, matching `codeql.yml`.

## [2.1.2] — 2026-08-17

Corrects the v1 configs to match the actual v1 hardware, which has no RGB
status LED, and documents that v1 also runs on an ESP32-C3.

### Fixed
- **The v1 configs no longer drive a status LED that does not exist.** The v1
  module's red LED is a plain power indicator wired to the supply, not to the
  ESP. Removed the `light:` (`esp32_rmt_led_strip` on `GPIO48`), the
  `update_light_state` script, its `interval:` and `wifi:` triggers, and the
  `on_boot:` light action from `paradox-*-v1.yaml`. `GPIO48` does not exist on
  an ESP32-C3 either, so this also unblocks C3 use.

### Documentation
- **v1 runs on an ESP32-C3 or ESP32-S3; VPN (v2) requires an S3** with ≥ 8MB
  flash and ≥ 8MB PSRAM. The v1 configs ship with the S3 settings active
  (`board: esp32-s3-devkitc-1`, `tx_pin: 19` / `rx_pin: 20`) and the confirmed
  C3 alternatives (`board: esp32-c3-devkitm-1`, `tx_pin: 6` / `rx_pin: 7`)
  directly below as comments; README carries the same table.
- **v1 status LED table replaced** with the single "powered" state, noting
  there is no visual connection status — use HA or the ESPHome logs. The
  "Light Integration to HA" section is marked v2-only.

## [2.1.1] — 2026-08-16

Fixes the ESPHome config validation that failed on every `paradox-*.yaml`,
including the new v1 files — the shipped `api:` placeholder key was not valid
base64, so `esphome config` rejected it. This affected the v2 configs too;
CI just never got far enough to report it before `2.1.0`.

### Fixed
- **`api: encryption: key:` now reads `!secret api_encryption_key`** in all six
  configs, instead of the `"xxxxxxxxxxxxxxxxxxxxx"` placeholder that ESPHome
  rejected with *"Invalid key format, please check it's using base64."* Using a
  secret also means no usable API key is published in this repo — add
  `api_encryption_key` to your ESPHome secrets with the key ESPHome generates
  for the device.
- **CI dummy secrets include a throwaway `api_encryption_key`** so the
  `validate` and `compile` jobs can resolve it. All six configs verified with
  `esphome config` on ESPHome 2026.7.4.
- **The workflow retriggers on changes to itself.** `.github/workflows/validate.yml`
  was missing from its own `paths:` filter, so CI fixes landed on `main`
  without ever running. Added, along with `workflow_dispatch:` for manual
  runs and `fail-fast: false` on the cheap `validate` matrix so one bad config
  no longer cancels the other five.
- **The "Validate package YAML" CI step now declares `external_components`**
  (and `psram:`) for the `tailscale` component. The vendored package only
  declares `tailscale` platforms — the component itself has to be pulled in by
  the user config — so the step had always failed with *"Platform not found:
  'binary_sensor.tailscale'"*. Unrelated to the configs themselves; it was
  simply never reached before.

## [2.1.0] — 2026-08-16

Adds first-class support for the **v1 hardware module** (Wi-Fi only, no VPN)
next to the existing v2 module configs. Nothing changes for v2 users — the
`paradox-*.yaml` files and the firmware itself are untouched.

### Added
- **`paradox-sp6000-v1.yaml`, `paradox-sp7000-v1.yaml`,
  `paradox-sp7000+-v1.yaml`** — copies of the matching v2 configs with the
  whole VPN layer removed: no `packages: tailscale:`, no `tailscale:` block,
  `external_components:` pulls `stream_server` only, and the
  `tailscale_state_mirror` template sensor is gone. The status-light script
  drops to two states (🟢 green = Wi-Fi connected, 🟡 yellow blinking = no
  Wi-Fi) since there is no VPN state to report.
- `psram:` is present but **commented out** in the v1 configs — it was only
  required for the VPN stack, and enabling it on a board without PSRAM fails
  at boot. Uncomment it if your v1 module has PSRAM.

### Changed
- **CI validates and compiles all six configs.** `validate.yml`'s `validate`
  and `compile` matrices now cover the three `-v1.yaml` files as well.

### Documentation
- **README documents the hardware module split.** New "Hardware module v1 vs
  v2" section up top (which config goes with which module), a separate LED
  state table for v1, and v2-only markers on the Tailscale, exit-node, VPN-IP
  and PAI host settings. The network-security warning now notes that the v1
  module has no VPN layer at all, so network isolation is the only protection.
- **Tested stack now lists the v1 module** alongside the v2 module under the
  `v2.x` stack.
- **The old "Working stack for v1/v2" headings are relabeled "release tags
  `v1.x`/`v2.x`"** to keep them distinct from the hardware module versions,
  which are unrelated.

## [2.0.2] — 2026-08-03

Promotes the `dev` branch to `main` as the official v2 release. Functionally
identical to `2.0.1`; the only change is repointing the package/component
refs from `dev` to `main` now that `main` carries this content.

### Changed
- **`paradox-sp6000.yaml`, `paradox-sp7000.yaml`, `paradox-sp7000+.yaml`
  now pull `packages:`/`external_components:` from `ref: main`** instead of
  `ref: dev`, matching this repo's release branch.

### Documentation
- **README now documents v1 vs v2 ESPHome compatibility.** v1 (`v1.x` tags)
  targets older ESPHome releases; v2 is tested against current ESPHome after
  a recent ESPHome release changed the `esphome::network` API and broke the
  `stream_server` component (fixed in `2.0.0`, see below). Added a "Working
  stack for v2" list (Headscale v0.29.3, Tailscale 2026-08-03, ESPHome
  Device Builder 2026.7.3) alongside the existing v1 stack, which is now
  labeled "Working stack for v1".

## [2.0.1] — 2026-08-03

### Changed
- **`login_server` now accepts `https://` URLs as well as `http://`** for
  self-hosted Headscale — previously only `http://` worked. Both forms are
  now shown (commented) in `paradox-*.yaml`.
- **Logger level defaults to `INFO`** (per upstream's own recommendation) to
  suppress the noisy Tailscale/microlink `DEBUG` messages on the serial
  console by default; set `level: DEBUG` back if you need the verbose
  output.

### Documentation
- **Logger `baud_rate: 115200` must not be changed** — documented in the
  YAML comment and the README: it's required for log output to reach a PC
  over the module's USB cable, and is independent of the panel's own UART
  speed (set separately under `uart:`, see the per-panel baud rate table).

## [2.0.0] — 2026-08-03

Fork-specific release. Builds on top of vendored upstream `esphome-tailscale`
(`0.5.4`) and `esphome-stream-server`, patched to keep working on current
ESPHome and to remove telemetry entirely.

### Removed
- **Anonymous telemetry removed entirely.** Upstream's device-side telemetry
  sender (`components/tailscale/telemetry.{h,cpp}`), its hooks in
  `tailscale.cpp`/`tailscale.h`, the `disable_telemetry` YAML option, and the
  now-unused `esp_http_client` include were all removed — the firmware no
  longer sends anything to anyone. The Cloudflare Worker collector backend
  (`telemetry/worker.js`, `telemetry/wrangler.toml`, admin dashboard doc) was
  also deleted from the repo. Applied identically to the vendored
  `vendor/esphome-tailscale` mirror. This was on by default upstream from
  `0.4.0` onward (see the `0.4.x` entries below); this fork ships with it
  gone rather than merely disabled.

### Fixed
- **Builds against current ESPHome again.** Vendored `stream_server`
  (originally `oxan/esphome-stream-server`) called
  `esphome::network::get_use_address()`, removed in ESPHome ≥ 2025.11.0 in
  favor of `get_use_address_to()`. Upstream `esphome-stream-server` does not
  build on current ESPHome as a result. Patched to use the current
  span-based `_to()` API (matching the pattern already used for
  `socket::getpeername_to()` in the same file), including the correct
  buffer size the new API actually requires. Verified building on ESPHome
  2026.5.3.
- **Headscale handshake version mismatch ("unsupported client version").**
  `fetch_server_pubkey()` in the vendored microlink requested `/key?v=88`
  while the Noise handshake itself declared protocol v131 — Headscale ≥ 0.24
  (minimum supported client cap version 113) rejected the pubkey fetch
  before the handshake could start. Both request paths now consistently use
  `ML_CTRL_PROTOCOL_VER` (`microlink/components/microlink/src/ml_coord.c`,
  `ml_h2.c`, `nacl_box.c`).
- **Component loading no longer double-fetches upstream.** The vendored
  `tailscale.yaml`/`tailscale-core.yaml` packages still carried their
  original `external_components:` block pointing at
  `Csontikka/esphome-tailscale.git@main`, so ESPHome fetched upstream on
  every build even though `paradox-*.yaml` already sources components from
  this repo. Removed the redundant block — component loading is now
  declared in exactly one place.

### Changed
- **`stream_server` and `microlink` fully vendored into this repo**
  (`vendor/esphome-stream-server`, `microlink/`) with `paradox-*.yaml`
  pointing `packages:`/`external_components:` at this repo's own `dev` ref
  instead of upstream, so an upstream break can't take down your build
  without you choosing to re-sync.
- **microlink updated** to a newer `CamM2325/microlink` snapshot.

### Documentation
- Added per-panel confirmed-working config files: `paradox-sp6000.yaml`,
  `paradox-sp7000.yaml`, `paradox-sp7000+.yaml`, each noting the panel
  firmware version it was verified against.
- README: documented the tested software/hardware stack (Headscale,
  Tailscale, ESPHome Device Builder, and hardware module versions), an
  "About This Fork" section summarizing the differences from upstream, and
  the "Exit Node" HA guidance for restricted-NAT/cellular setups.

---

<!-- Everything below this line is upstream Csontikka/esphome-tailscale history. -->

## [0.5.4] — 2026-07-29

### Fixed
- **The device now detects and recovers from a silently dead control-plane session** ([#32](https://github.com/Csontikka/esphome-tailscale/issues/32)). The control plane's front end can keep the HTTP/2 connection perfectly healthy (our keepalive PINGs keep being answered) while the server-side map session is already gone: the admin console shows the node *offline*, netmap updates stop, and new peers can't reach the device — while `VPN Connected` stays true and existing tunnels keep working, so nothing noticed. A new stream-liveness watchdog tracks actual map-stream traffic (real `MapResponse`s and the control plane's ~60 s keepalives, not transport chatter): after 5 minutes of stream silence the component logs `Control-plane map stream silent … reconnecting` and drives the normal reconnect path (~40 s full re-register). Verified live: a simulated dead map session behind a healthy TLS front end was detected at exactly 300 s and the device recovered by itself ~20 s after the control plane returned; `VPN Connect Count` increments on each such recovery, so automations can observe it.

## [0.5.3] — 2026-07-16

### Fixed
- **Builds again on ESPHome 2026.7.** 2026.7 reworked the ESP-IDF build generation and stopped routing component options through `platformio.ini` — the mechanism the component used to wire in the vendored `microlink` library (a generated `patch_cmake.py` registered via `extra_scripts`, plus `-I` include flags) silently no longer ran, so the build failed with `fatal error: microlink.h: No such file or directory` ([#28](https://github.com/Csontikka/esphome-tailscale/issues/28)). microlink (and its nested `wireguard_lwip`) are now registered through ESPHome's official `add_idf_component()` (local `path`), which works the same on 2026.6.x and 2026.7. Verified building clean on both.

## [0.5.2] — 2026-07-16

### Fixed
- **`max_peers` above 16 silently left peers unreachable over TCP.** The YAML option accepted 1–64 and sized microlink's peer table accordingly, but the WireGuard peer table underneath was hardcoded to 16 — peers 17+ got discovery (Tailscale `ping` answered!) but never a WireGuard session, so every TCP connection to/from them timed out; which 16 peers won was MapResponse arrival-order lottery, reshuffled per boot. The WireGuard table is now sized from the same `max_peers` value (each slot costs ~0.9 KB). Found investigating [#27](https://github.com/Csontikka/esphome-tailscale/issues/27); the probable cause of [#20](https://github.com/Csontikka/esphome-tailscale/issues/20). The `Peer limit FULL` warning now reflects the real ceiling too.
- **NVS-cached peers were not registered into WireGuard at boot.** The fast-boot peer cache pre-loads peers before the WireGuard interface exists (`wg_peer_index = -1`) and nothing re-registered them afterwards — until a full netmap happened to re-deliver a peer it stayed DISCO-visible but WireGuard-dead. A reconciliation pass now registers all cached peers right after the interface comes up.
- **Headscale ≥ 0.26: all inbound TCP was dropped (v0.5.0 regression).** On the streamed-netmap path the WireGuard interface was brought up before the VPN IP was known, leaving the netif on a temporary address forever — inbound packets to the real tailnet IP were silently discarded while outbound traffic, DISCO and the control plane all kept working. Registration is now signalled only after the initial netmap is read, and the netif address self-heals every 10 s if the control plane ever re-assigns the IP.

## [0.5.1] — 2026-07-06

### Fixed
- **Compile error with the `tailscale-core` package (or any config without a `switch:`).** `tailscale.h` referenced `switch_::Switch` in the `set_debug_log_switch` setter (and `setup()` read the debug-log switch) without the `#ifdef USE_SWITCH` guard, so builds that include no switch platform at all failed with `'switch_' has not been declared` ([#26](https://github.com/Csontikka/esphome-tailscale/issues/26)). Both sites are now guarded; entity-less builds compile again.

### Documentation
- **Troubleshooting:** added the `Found multiple SNTP configurations but id is inconsistent` entry — the package ships its own SNTP (`id: tailscale_time`); extend it with `id: !extend tailscale_time` instead of declaring a second SNTP block ([#26](https://github.com/Csontikka/esphome-tailscale/issues/26)).

## [0.5.0] — 2026-07-02

### Added
- **`login_server` now accepts `https://` URLs** — Headscale (or any Tailscale-compatible coordinator) behind TLS works, including reverse-proxy setups that force HTTPS with a 308 redirect ([#23](https://github.com/Csontikka/esphome-tailscale/issues/23)). The control-plane connection (`/key` fetch, Noise upgrade, register, long-poll) runs inside an `esp_tls` session validated against the ESP-IDF public-CA certificate bundle, so Let's Encrypt and other public-CA certs work out of the box; **self-signed / private-CA certs are not supported yet**. Based on [@jonny190](https://github.com/jonny190)'s work in [#18](https://github.com/Csontikka/esphome-tailscale/pull/18), re-ported onto the current vendored microlink line with fixes (deterministic `errno` mapping for the TLS read path, TLS-buffer peek before `select()`, scheme-flag reset in URL parsing).

- **Material Design icons on every default-package entity.** Each entity in `packages/tailscale/tailscale.yaml` now ships a sensible `icon:` (e.g. `mdi:shield-check` for VPN Connected, `mdi:account-network` for Peers Online, `mdi:calendar-clock` for Node Key Expiry), so the Tailscale entities show meaningful glyphs in Home Assistant out of the box. Inspired by [@sorrypqa](https://github.com/sorrypqa)'s fork. Not a breaking change — the entity `name`/`id`/`unique_id` are unchanged, and you can still override any icon in HA per entity.

### Fixed
- **Works with the current Headscale (≥ 0.26) map protocol.** Newer Headscale answers the classic non-streaming netmap fetch with an empty body — the netmap is only delivered on the streaming long-poll. The component now detects the empty answer instantly (no 60-second stall and no misleading "check auth_key" hint) and reads the initial netmap — VPN IP, peers and the DERP map — from the stream instead of failing with `Empty MapResponse` and reconnect-looping. Verified live against Headscale 0.28. Tailscale SaaS behaviour is unchanged.
- **Custom control-plane (Headscale) support regressed in 0.3.0 — restored.** The 0.3.0 vendored-library resync silently dropped both the `login_server` URL parsing (scheme/port were handed raw to the DNS resolver and the port was hardcoded to 80 — the "DNS error" in [#23](https://github.com/Csontikka/esphome-tailscale/issues/23)) and the Noise server-key fetch (`GET /key?v=88`), without which every Headscale handshake failed against the baked-in Tailscale SaaS key. Versions 0.3.0–0.4.2 could therefore only connect to Tailscale SaaS; `host`, `host:port`, `http://…` and (new) `https://…` login servers all work again.

### Documentation
- **Troubleshooting:** added an entry explaining that PSRAM is a hard requirement and that forcing the PSRAM check off (as a few forks do by hardcoding the detected size to `0`) does **not** enable a working no-PSRAM mode — that small-buffer path was never implemented, so it only stops the device from connecting ([#9](https://github.com/Csontikka/esphome-tailscale/issues/9)).

## [0.4.2] — 2026-06-03

### Changed
- **Telemetry device id now carries a 2-character integrity check.** The on-the-wire id is 18 hex chars: the same one-way 16-hex anonymous id plus a 2-hex check (`SHA-256(salt + id)[0]`). The receiving Worker recomputes the check from the id and drops random/garbage posts — cheap anti-abuse friction, not authentication. **Backward compatible:** firmware ≤ 0.4.1 (bare 16-hex id, no check) is still accepted through **2026-08-31 UTC**; from 2026-09-01 only the 18-hex form is accepted, so update before then. The stored anonymous id is unchanged (still the 16-hex hash) — no new data is collected (`components/tailscale/telemetry.{h,cpp}`, `telemetry/worker.js`).
- **Telemetry status now logs through the standard ESPHome logger** instead of raw ESP-IDF logging (which was invisible at default log levels) — init and send results now show under the `tailscale.telemetry` tag.

### Backend (telemetry Worker — no device firmware change required)
- Replaced the per-source-IP rate limit with an **accept-always policy plus a per-device storage cap** (the most recent ~200 events per device are kept; older rows age out). A crash-looping device's boot reports — exactly the signal worth seeing — are never dropped, while no single device can grow the database unbounded.
- Added a **`device_versions` rollup** (one row per device+version with first/last-seen and a count, never pruned) so each device's version-upgrade timeline survives the per-device events cap.
- **`/v1/stats` is now behind the same HTTP Basic admin auth as `/admin`** (it was previously publicly readable).
- Worker responses now send `cache-control: no-store` so the Cloudflare edge no longer serves stale cached telemetry responses.

## [0.4.1] — 2026-06-03

### Changed
- **Telemetry admin dashboard:** the Recent activity and Top devices tables now have client-side per-column filters, click-a-header sorting, and a row-limit selector (50–1000) with a "showing X of Y" counter (`telemetry/worker.js`). Backend/admin only — **no device firmware change** from 0.4.0.

## [0.4.0] — 2026-06-03

### Added
- **Anonymous telemetry (on by default; one YAML line to opt out).** On boot, then roughly once a day, the component POSTs a small anonymous JSON event to a Cloudflare Worker over HTTPS. The entire payload: an anonymous device id (`SHA-256(WiFi MAC + salt)[0..7]`, one-way), component version, event type, chip model, uptime, boot count, reset reason, PSRAM-present flag, and tailnet-connected flag — never the MAC, SSID, IP, tailnet name, peers, or auth key. The device sends no IP; the Worker stores only coarse geo (country/region from the Cloudflare edge), never the IP. Turn it off with `disable_telemetry: true`. Implementation: `components/tailscale/telemetry.{h,cpp}`; backend: `telemetry/worker.js`. See the [Telemetry](README.md#telemetry) section.

## [0.3.0] — 2026-06-03

### Breaking
- **PSRAM is now a hard requirement.** Boards without PSRAM never actually worked — the HTTP/2 + JSON control-plane buffers are a fixed 512 KB each and cannot be allocated from internal RAM, so a no-PSRAM board never fetches the tailnet map and never connects ([#9](https://github.com/Csontikka/esphome-tailscale/issues/9)) — but earlier docs wrongly implied a small-buffer no-PSRAM fallback. If your board has no PSRAM it will not connect; the boot log now says so explicitly (`ESP_LOGE`). The large microlink update in this release also changes memory/timing behaviour, so **re-verify after updating** and pin `packages:` to a tag rather than `ref: main` if you need stability.

### Changed
- **Updated the vendored microlink library to the consolidated dev line (`058b374`).** Large upstream jump that brings the DERP / WireGuard work which previously lived only on feature branches:
  - DERP relay client split into concurrent reader + writer tasks, and the exit-node throughput collapse eliminated (TLS-write backpressure no longer forces a reconnect; `TCP_NODELAY` + frame coalescing; fixed the non-blocking-socket I/O hot-spin that starved other tasks).
  - WireGuard DERP fallback is now gated on the WG data plane (`wireguardif_peer_is_up()`) instead of the DISCO has-direct-path latch — fixes the after-roam/reboot wedge where a peer with live DISCO pongs but no completed WG handshake was never relayed.
  - control-plane + DERP sockets pinned to the upstream STA netif so they don't blackhole when an exit node flips `netif_default` to the tunnel.
  - new netcheck module (DERP-region RTT measurement) plus assorted WG/heap/stability fixes and a coord/DERP teardown use-after-free fix.
  - Validated end-to-end on ESP32-S3 (8 MB octal PSRAM) via the HA ESPHome builder: clean build, OTA, HA API handshake over Tailscale, full peer list, DERP connected, stable.
- microlink's bundled x25519 is namespaced to `ml_x25519` so it no longer clashes with wireguard_lwip's identical `x25519` in the vendored build (object-file/symbol de-duplication; no functional change).
- The "No PSRAM detected" boot log is now an honest `ESP_LOGE` stating the device will not connect without PSRAM (was a misleading "using small buffers (max ~30 peers)" warning).

### Documentation
- **PSRAM is now documented as required, not "recommended".** The previous docs claimed the component falls back to small buffers and works without PSRAM (~30 peers) — that small-buffer mode was never actually implemented: the HTTP/2 + JSON control-plane buffers are a fixed 512 KB each and cannot be allocated from internal RAM, so a no-PSRAM board fails to fetch the tailnet map and never connects (this is [#9](https://github.com/Csontikka/esphome-tailscale/issues/9)). README and the `Device Memory` "Internal RAM" description updated to state PSRAM is a hard requirement.

## [0.2.2] — 2026-06-02

### Added
- **Ethernet support.** The `tailscale:` component no longer hard-requires `wifi:` — it now depends on the generic ESPHome `network` layer, so it works on Ethernet-equipped ESP32 boards (e.g. Waveshare ESP32-S3-ETH / W5500). A `wifi:` **or** an `ethernet:` block is still required; a config with neither is rejected at validation with a clear message. Contributed by @DylanSallee ([#22](https://github.com/Csontikka/esphome-tailscale/pull/22), closes [#21](https://github.com/Csontikka/esphome-tailscale/issues/21)).

## [0.2.1] — 2026-05-19

### Added
- Stable `tailscale_*` IDs on every entity in the default `packages/tailscale/tailscale.yaml` so they can be referenced from lambdas, `on_*` triggers, and conditions inside ESPHome ([#17](https://github.com/Csontikka/esphome-tailscale/issues/17)). HA-side `entity_id`s, `unique_id`s, and the web_server URLs are unchanged (derived from each entity's `name:`, not `id:`), so this is **not** a breaking change — existing HA history and automations keep working.

### Documentation
- FAQ entry clarifying the ESP is not a subnet router / connector / TCP forwarder ([#16](https://github.com/Csontikka/esphome-tailscale/issues/16))
- Entity Reference note pointing out the `tailscale_*` IDs and how to use them in lambdas / `on_*` triggers ([#17](https://github.com/Csontikka/esphome-tailscale/issues/17))

## [0.2.0] — 2026-05-03

### Added

- **Minimal-install package variant: `tailscale-core.yaml`.** New
  alternative import file that loads the Tailscale component, its
  ESP-IDF lwIP tweaks, the NTP time source, and the logger baud rate
  — but does NOT auto-register any of the diagnostic entities
  (binary_sensor, text_sensor, sensor, switch, text, button). The
  user then declares only the entities they want. Requested in
  [#14](https://github.com/Csontikka/esphome-tailscale/issues/14) by
  @tybord, who wanted a clean device web UI focused on their own
  sensors and switches. The regular `tailscale.yaml` package still
  registers the full entity set as before — backward-compatible.

### Changed

- **Per-platform schema defaults removed (breaking for direct
  `external_components` users only).** The component's per-platform
  Python schemas (`binary_sensor.py`, `text_sensor.py`, `sensor.py`,
  `switch.py`, `text.py`, `button.py`) previously declared
  `cv.Optional("entity_name", default={"name": "..."})` for every
  Tailscale-platform entity, which silently auto-registered the
  full default entity set even when the user listed only a few.
  This blocked the per-entity opt-in that the new
  `tailscale-core.yaml` package needed. Defaults are now removed —
  every entity must be explicitly listed in the user YAML to be
  registered. **No effect on users who import `tailscale.yaml` via
  `packages:` — that package YAML still spells out every default
  entity verbatim, so behavior is unchanged.** Direct
  `external_components: source:` users who relied on the implicit
  defaults need to add the entities they want explicitly.

## [0.1.6] — 2026-04-29

### Added

- **Runtime PSRAM hint with concrete YAML config.** When the firmware
  boots and `esp_psram_get_size()` returns 0 on an ESP32-S3, it now
  emits a multi-line WARN log with a copy-pasteable `psram:` block for
  both common variants (`N8R8` / `N16R8` octal/80MHz and
  `N8R2` / `N16R2` quad/40MHz), explicitly noting that ESPHome's
  `psram:` block forces the configured mode. Users hitting the
  Dylan-style "PSRAM not detected even though it's there" case now
  get the fix from the serial log alone, without needing to read the
  Troubleshooting docs.
- **Tailscale tag now respects the debug-log level switch.**
  `esp_log_level_set("tailscale", level)` is now called alongside the
  microlink (`ml_*`) tags in `apply_debug_log()`. Previously the
  tailscale-tagged warnings (including "No PSRAM detected") were
  silently dropped because the tag stayed at the ESP-IDF default
  level. With this fix, WARN-level logs from this component
  propagate at default config and INFO when the debug switch is on.

### Documentation

- **Hardware compatibility: AI-Thinker ESP32-CAM added to verified
  boards.** Community-confirmed in
  [#15](https://github.com/Csontikka/esphome-tailscale/issues/15) by
  @gastonc on the 8 MB PSRAM revision of the AI-Thinker ESP32-CAM
  with `psram: mode: quad speed: 80MHz` (classic ESP32 has no octal
  PSRAM). Verified to run alongside the ESPHome `esp32_camera`
  component on the same device with 4 peers online over a direct
  Tailscale route — first non-S3 board with a confirmed-working
  setup, demonstrating RAM and task-scheduling headroom is sufficient
  on classic ESP32 once PSRAM is enabled.
- **Step #4 warning: don't use `web.esphome.io` for repeated flashes.**
  In response to
  [#13](https://github.com/Csontikka/esphome-tailscale/issues/13) by
  @TimDowker, the README now warns at the `use_address` pinning step
  that the browser-based ESPHome flasher erases the full flash on
  every write, which wipes the NVS partition where the Tailscale
  identity (machine_key + WireGuard keypair + disco keypair) lives.
  Each re-flash with `web.esphome.io` therefore registers as a
  brand-new node and gets a new `100.x` IP, breaking the just-pinned
  `use_address`. Recommended alternatives that preserve NVS: the
  ESPHome HA add-on, the ESPHome CLI (`esphome run`), or OTA from
  the dashboard once the first pinning has succeeded.
- **Tailnet lock: pre-signed auth key path documented as not-a-shortcut.**
  In response to
  [#12](https://github.com/Csontikka/esphome-tailscale/issues/12) by
  @TimDowker, the *Known limitations → Tailnet lock* section now
  explains why the `tailscale lock sign $AUTH_KEY` (pre-signed auth
  key) flow does not bypass the lock barrier on its own: the wrapped
  `tskey-auth-XXXXXXX--TL{...}` form carries a client-side crypto
  payload (a `SigCredential` + single-use Ed25519 private key) that
  the client must unwrap and use to Ed25519-sign its own node key
  before sending a full `NodeKeySignature` chain in `RegisterRequest`
  — the same crypto stack microlink does not implement (no Ed25519
  primitive, no NKS struct, no register-side field). Wire-format
  reference: [tailscale/tailscale#7431](https://github.com/tailscale/tailscale/pull/7431).
- **Fixed misleading advice in the PSRAM troubleshooting section.** The
  v0.1.3 entry told users "if unsure of variant, try `mode: quad
  speed: 40MHz` first because octal chips can run in quad mode at
  lower bandwidth" — that turned out to be **wrong** (verified during
  v0.1.4 testing). ESPHome's `psram:` block forces the configured
  mode and an octal chip configured for quad mode does NOT initialize
  PSRAM. Replaced with honest trial-and-error guidance: try
  `mode: octal speed: 80MHz` first (the most common variant on
  ESP32-S3 dev boards), and if PSRAM stays undetected switch to
  `mode: quad speed: 40MHz`. One of the two will work; the YAML
  block must match the chip variant exactly.

## [0.1.5] — 2026-04-26

### Reverted

- **Reverted v0.1.4's PSRAM-default-on change.** Post-publication
  testing showed that an explicit `psram: mode: quad speed: 40MHz`
  block does NOT work on octal-PSRAM hardware (`N8R8` / `N16R8`) —
  ESPHome's `psram:` component **forces the configured mode** rather
  than auto-detecting, so an octal chip configured for quad mode
  fails to initialize and `esp_psram_get_size()` returns 0
  (`Available: NO`, `Device Memory: Internal RAM`). The v0.1.4
  default would have broken the most common ESP32-S3 dev board
  (N16R8) for users who copied the example. `example.yaml` is back to
  a commented `psram:` hint that lists the matching block for each
  variant. The README "Why PSRAM?" and "Memory modes" sections are
  back to their v0.1.3 wording. The Troubleshooting entry that
  explains the per-variant `psram:` block (added in v0.1.3) remains
  the correct path: there is no universal default that works for
  both quad and octal chips.

  Lesson: ESPHome's `psram:` block is hardware-specific, not
  fallback-tolerant. Don't ship YAML defaults that lock to a single
  chip mode. **If you're already on v0.1.4 and your board worked,
  staying on v0.1.4 is fine** — this revert only matters for users
  copying the new example.

## [0.1.4] — 2026-04-26

### Changed

- **PSRAM is now enabled by default in the example YAMLs.**
  `example.yaml` and `example-dev.yaml` ship with an active `psram:`
  block instead of leaving it commented. `example.yaml` uses
  `mode: quad speed: 40MHz` — the safe combination that works on every
  ESP32-S3 PSRAM variant (Quad `N8R2`/`N16R2` chips run at native
  speed; Octal `N8R8`/`N16R8` chips run at reduced bandwidth, still
  ample for the Tailscale workload because the network is the
  bottleneck). `example-dev.yaml` uses `mode: octal speed: 80MHz` to
  match the maintainer's reference hardware. This eliminates the most
  common first-boot frustration where a PSRAM-equipped board reported
  `Device Memory: Internal RAM` because no `psram:` block was active
  and the board defaults didn't match the chip variant. Octal users
  who want maximum throughput should override to
  `mode: octal speed: 80MHz`.

### Documentation

- **README "Why PSRAM?" and "Memory modes" sections aligned with the
  new default.** Both now reflect that PSRAM mode is the path users
  land on when following the example YAML, with internal-RAM mode
  treated as an explicit opt-out for boards without PSRAM hardware
  or configurations where the user removed the `psram:` block. Cross
  link to the existing Troubleshooting entry for the
  detection-mismatch case.

## [0.1.3] — 2026-04-26

### Documentation

- **PSRAM detection troubleshooting** — Reported in
  [#9](https://github.com/Csontikka/esphome-tailscale/issues/9) by
  @Martian-Dylan3. When the user's board ships with quad PSRAM (e.g.
  `N8R2` / `N16R2`) instead of the more common octal variant
  (`N8R8` / `N16R8`), ESPHome's `psram:` component fails to initialize
  because the `esp32-s3-devkitc-1` board defaults assume octal/80MHz.
  The result is `Device Memory: Internal RAM` even though the board
  has PSRAM, the MapResponse buffers fall back to 64 KB internal-RAM
  allocations, and the VPN never connects. Documented as a
  Troubleshooting entry in the README plus a commented `psram:` hint
  in the example YAMLs, since we can't predict the user's hardware
  variant from the package side.

### Diagnostics

- **`do_fetch_peers` failure-path logging expanded.** Previously the
  outer `MapRequest failed, will retry` warning fired for any silent
  `return -1` inside `do_fetch_peers`, with no way to tell which step
  actually failed. Added WARN-level logs at the most informative exit
  points so user reports can distinguish: `noise_send` transport
  failure (with elapsed time since MapRequest start), `frame_buf` /
  `h2_recv` / `resp_buf` allocation failures (with `free_heap` and
  `largest_free_block` so the heap-fragmentation case is visible),
  and incomplete MapResponse after the recv loop exits (with iter
  count, last `noise_recv` return code, body bytes received vs
  expected, and a 32-byte hex dump of the H2 buffer to identify
  `RST_STREAM`, `GOAWAY`, etc.).

## [0.1.2] — 2026-04-24

### Documentation

- **Tailnet lock is not supported** — reported in
  [#10](https://github.com/Csontikka/esphome-tailscale/issues/10) by
  @TimDowker. Added a "Known limitations" section to the README that
  spells out the gap: the upstream microlink library this component
  wraps does not implement the client side of tailnet lock — no
  `NodeKeySignature` field in `/machine/register`, no Ed25519 verifier
  in the crypto stack, no NKS validation when parsing
  `MapResponse`. Neither the "Sign machine" admin-panel flow nor the
  pre-signed auth key flow will work for an ESP32 node joining a
  locked tailnet. Workarounds documented: disable lock if it was
  enabled exploratorily, run embedded devices on a separate unlocked
  tailnet, or track the feature upstream on the microlink repo.

### Fixed

- **`max_peers` YAML option silently capped at 16** — reported in
  [#11](https://github.com/Csontikka/esphome-tailscale/issues/11). The
  option accepted values up to 64 at codegen time, but microlink's
  `ml_peer_t peers[ML_MAX_PEERS]` array is sized at compile time from
  the `CONFIG_ML_MAX_PEERS` Kconfig symbol (default 16), and
  `microlink_init()` clamped the runtime `config.max_peers` to that
  ceiling. Result: setting `max_peers: 64` in YAML produced a firmware
  that still capped peers at 16, with no warning. The Python codegen
  now propagates `max_peers` into `sdkconfig` via
  `add_idf_sdkconfig_option("CONFIG_ML_MAX_PEERS", ...)`, so the
  compiled ceiling matches the YAML value. Verified on ESP32-S3 with
  PSRAM: `max_peers: 32` → `VPN Peers Max` sensor reports `32` and
  `VPN Peer Status` flips from `Warning` (15/16) to `OK` (15/32).

## [0.1.1] — 2026-04-21

### Added

- **Automatic CGNAT self-heal** — merged
  [#8](https://github.com/Csontikka/esphome-tailscale/pull/8) from
  @aviadra. When the device is behind carrier-grade NAT (phone
  hotspot, cellular, hotel WiFi), Tailscale's coordinator still
  advertises each peer's direct UDP endpoint but packets sent there
  are silently dropped. WireGuard's cached direct path then fails with
  `errno=113` (ESP-IDF lwIP surfaces `ERR_CONN` as errno 113, which is
  not always aliased to `EHOSTUNREACH` in newlib) until it eventually
  rotates to DERP on its own — tens of seconds to minutes of dead
  outbound traffic. `ml_tcp`'s retriable-errno set now includes literal
  113 and `ECONNABORTED`; when a connect fails with 113 and the WG
  output is not already pinned to DERP, the TCP layer flips
  `force_derp_output` on before the retry so the second attempt rides
  DERP and succeeds (~3 s total instead of tens of seconds). Home-WiFi
  paths are unaffected (first connect wins, branch never taken).

  Verified on ESP32-S3 hotspot cold boot: no `errno=113` storm, first
  outbound TCP connection lands via DERP on its first attempt.

### Changed

- **Named the WG `ERR_CONN` errno constant.** `ml_tcp.c` now defines
  `ML_ERRNO_WG_ERR_CONN` (value 113) and matches against it by name
  instead of the literal, with an inline comment explaining the
  ESP-IDF lwIP + wireguardif / newlib interaction so the magic number
  no longer needs re-deriving from commit archaeology.

### Documentation

- **HAOS Tailscale add-on userspace networking prerequisite** — merged
  [#7](https://github.com/Csontikka/esphome-tailscale/pull/7) from
  @aviadra documenting that the Tailscale add-on must be switched out
  of userspace networking mode so other add-ons (ESPHome etc.) can
  reach tailnet peers. Includes a Quick Start callout, a Step 6 note
  about updating the ESPHome integration host address after switching
  from LAN IP to tailnet IP, and a Troubleshooting entry. Closes
  [#6](https://github.com/Csontikka/esphome-tailscale/issues/6).
- **Userspace networking follow-up** — added a disambiguation note
  between the new Troubleshooting entry and the existing "Userspace
  WireGuard" section (which is about the ESP's microlink stack, not
  the HA add-on checkbox), plus a short trade-off note on what is
  actually given up by disabling userspace mode on HAOS.
- **Mobile hotspots and CGNAT** — new README subsection under "Direct
  connections versus DERP relays" explaining the automatic
  `errno=113` self-heal: no configuration needed, ~3 s to first
  useful connection on hotspots, home WiFi unaffected.

## [0.1.0] — 2026-04-13

### Added

- **Runtime auth key override** — new `VPN Auth Key Override` text entity
  (password mode) lets you change the Tailscale auth key from HA without
  reflashing. Empty submit reverts to the YAML default. Key is persisted
  in NVS across reboots. New `VPN Auth Key Source` text sensor shows
  `Default (YAML)` or `Override (YYYY-MM-DD HH:MM)` with the timestamp.
- **VPN Auto-Rollback binary sensor** — shows whether turning off VPN would
  trigger the 60 s dead-man's-switch rollback (i.e. HA is connected via
  Tailscale).
- **Registration failure detection** — if the device fails to reach
  `CONNECTED` within 60 seconds of starting, the setup hint sensor shows
  an auth-source-aware message: either "Check your YAML auth key" or
  "Check your Override auth key" depending on which key is active.
- **Node key expiry date in setup hint** — when node key expiry is enabled,
  the hint now shows the actual deadline date (e.g. "Disable node key
  expiry … before: 2026-10-08 14:30") instead of a generic warning.
- **Headscale FAQ** — three new FAQ entries: self-hosted setup,
  Headscale key expiry differences, switching between control planes.
- **Consistent "Unknown" sensor states** — when VPN is disconnected, all
  dynamic text sensors, numeric sensors, HA route/IP sensors, and the key
  expiry warning binary sensor now show HA-native "Unknown" instead of blank
  or stale values. Static config values (Control Plane, Login Server, Peers
  Max) and lifetime counters (Connect Count) remain visible.
- **VPN switch OFF/ON reliability** — fixed use-after-free in microlink's
  zombie coord task that caused VPN to auto-reconnect ~18 s after switch OFF.
  Stop/destroy now runs on a background FreeRTOS task to avoid blocking
  loopTask and triggering WDT. Added atomic pointer guard (`s_active_ml`)
  in callbacks and sequencing gate (`s_stop_in_progress`) to prevent
  resource contention during OFF/ON cycles.
- **Pre-publish sensor clearing** — when HA is connected via Tailscale and
  VPN is turned off, sensor clear values are published before the tunnel
  dies (while API is still alive), so HA sees the state change.
- **HA API sensors accuracy** — HA API Connected, Connection Route, and
  Connection IP now correctly reflect real-time API state during VPN
  shutdown (detect Tailscale route and show disconnected).
### Removed

- **`example-dev-tailscale.yaml`** and **`example-dev-headscale.yaml`** —
  consolidated into `example-dev.yaml` (use the commented `login_server`
  line to switch between Tailscale SaaS and Headscale).

### Fixed

- **Debug log switch not restoring after reboot** — the VPN Debug Log
  switch state was correctly restored by ESPHome, but
  `TailscaleComponent::setup()` unconditionally reset the log level to
  OFF (priority 200 runs after the switch's priority 600 restore).
  Now reads the switch's already-restored state at setup time.
- **Microlink logs missing in package builds** — ESPHome defaults
  `CONFIG_LOG_MAXIMUM_LEVEL` to ERROR, which compiles out all ESP_LOGI/ESP_LOGW
  at the preprocessor level. The component now sets
  `CONFIG_LOG_MAXIMUM_LEVEL_INFO` automatically so the debug log switch works
  in all builds (including HA dashboard package installs), not just dev builds.
- **State-aware VPN Setup Hint** — when disconnected, the setup hint sensor now
  shows the current microlink state (Connecting, Registering, Reconnecting,
  Error) instead of a generic "Waiting for VPN..." message, giving users
  actionable feedback when auth_key is wrong or network is unreachable.
- **Reboot crash** — `microlink_stop()` is now skipped during
  `safe_reboot()`. Previously the stop path's FreeRTOS cleanup could
  race with the reboot sequence, triggering an idle-task WDT reset
  instead of a clean restart.
- **HA API Connection IP dedup** — when multiple HA API clients connect
  simultaneously, the sensor now shows only the unique IPs instead of
  duplicated entries.
- **Static sensors blank on boot** — `Peers Max`, `Memory Mode`,
  `Control Plane`, `Login Server`, and `Auth Key Source` are now
  published during `setup()` even when VPN is disconnected, so they
  never show as "Unknown" after a fresh boot.
- **Periodic sensor refresh when VPN disconnected** — a 10 s fallback
  publish cycle keeps static and cleared sensors up-to-date during
  extended disconnected periods.
- **Stop task timeout** — the background FreeRTOS stop task now has a
  timeout and rate-limited cleanup logging instead of potentially
  hanging indefinitely.
- **Node key expiry warning stuck Unknown** — after a reconnect,
  `invalidate_state()` cleared the `has_state` flag but kept the old
  boolean value. If the new value matched the pre-invalidation value,
  the publish was silently skipped. All four binary sensors now check
  `!has_state() || state != new_value` to guarantee re-publish.
- **Auth key empty submit** — submitting an empty value in the
  `VPN Auth Key Override` text entity now correctly reverts to the
  YAML default. Previously HA skipped the `control()` call because
  the published state was already empty; the entity now publishes
  `"********"` when a custom key is active.
- **VPN Uptime log spam** — publish frequency reduced from every 5 s
  to a delta threshold: 5 s for the first 5 minutes (responsive
  during startup), then 60 s thereafter.
- **VPN Auto-Rollback false positive on Local** — the rollback was
  incorrectly arming when HA was connected via LAN. Now only arms
  when `detect_ha_route_()` reports a Tailscale route.

### Changed

- **VPN Connect Count** — renamed from "VPN Connections" for clarity.
- **VPN Debug Log switch** — runtime-togglable switch (persisted across
  reboots via NVS) replaces the old `debug_log` YAML option. When OFF
  (default), all microlink INFO logs are suppressed to WARN for a quiet
  serial console; when ON, full diagnostic output is restored. Requires
  `CONFIG_LOG_TAG_LEVEL_IMPL_LINKED_LIST` sdkconfig (auto-set by the
  component).
- **WireGuard printf noise eliminated** — converted raw `printf("[WG_...")`
  calls in the WireGuard lwIP layer to `WG_DEBUG()` macro, which compiles
  to a no-op when `WG_DEBUG_LOGGING=0` (default).
- **Setup Hint URLs** — the VPN Setup Hint sensor now includes clickable
  GitHub README links: key expiry warning points to `#disable-key-expiry`,
  wifi use_address hint points to `#wifi-use-address`. Key expiry warning
  takes priority over the use_address hint.
- **Package YAML updated** — added all missing entities (HA API Connected,
  VPN Auto-Rollback, VPN Hostname, HA API Connection IP, VPN Control Plane,
  VPN Login Server, VPN Network, VPN Connect Count, VPN Debug Log switch)
  and fixed stale key names (`tailscale_enabled` → `vpn_enabled`,
  `tailscale_hostname` → `vpn_hostname`, `tailnet_name` → `network_name`).
- **Key Expiry → Node Key Expiry** — the `key_expiry` text sensor and
  `key_expiry_warning` binary sensor default names now include "Node" to
  clearly distinguish the per-device node key lifecycle from the one-time
  auth key. Entity IDs are unchanged.
- **Auth key entity naming** — the text input entity is now called
  `VPN Auth Key Override` (was `VPN Auth Key`) and its status sensor is
  `VPN Auth Key Source` (was `VPN Auth Key Status`). Override status
  shows `Override (YYYY-MM-DD HH:MM)` instead of `Custom (...)`.
- **Auth-source-aware failure hints** — the 60 s connection-failure
  hint now tells you which key to check (YAML default vs runtime
  override) and resets the reconnect phase so the next attempt starts
  clean.
- **Improved hint wording** — node key expiry hint shows the actual
  deadline date; wifi `use_address` hint uses clearer conditional
  phrasing ("If ESPHome is offline from builder…").
- **Package `refresh: 0s`** — the external_components block in the
  package YAML now bypasses GitHub's 24 h cache by default.
- **Scrubbed personal infrastructure details** — removed real LAN IP,
  Proxmox container reference, and local filesystem path from
  example-dev.yaml, CHANGELOG, and scripts.

- **Tailscale VPN on ESP32** as a drop-in ESPHome external component. The
  device joins your tailnet as a real Tailscale node — no subnet router,
  reverse proxy, or middleman. Built on the
  [microlink](https://github.com/CamM2325/microlink) protocol implementation.
- **Home Assistant entity surface** exposing the live state of the tunnel:
  - **Binary sensors:** `connected`, `key_expiry_warning`
  - **Text sensors:** `ip_address`, `hostname`, `memory_mode`, `setup_status`,
    `peer_status`, `magicdns`, `tailnet_name`, `key_expiry`,
    `ha_connection_route`, `ha_connection_ip`
  - **Numeric sensors:** `peers_online`, `peers_direct`, `peers_derp`,
    `peers_max`, `uptime`
  - **Buttons:** `reconnect` (multi-phase rebind → full restart → safe reboot)
  - **Switches:** `tailscale_enabled` (with 60 s dead-man's-switch rollback
    that restores the previous state if Home Assistant can no longer reach
    the device after the change)
- **Runtime PSRAM detection** — large buffers are enabled automatically when
  PSRAM is present, falling back to small buffers (~30 peers) otherwise.
- **Automatic `wifi: use_address` handling** — the component detects whether
  the configured address matches the actual Tailscale VPN IP at runtime and
  logs a hint if they diverge, so you don't have to hardcode it on first boot.
- **HA API connection route detection** — walks lwIP's TCP pcb table to show
  whether Home Assistant is reaching the device via LAN or via Tailscale, and
  exposes the HA-side IP as a separate sensor.
- **Reconnect state machine** with three escalating phases (rebind, full
  microlink restart, safe reboot) triggered by the `reconnect` button or
  automatic state transitions.
- **Peer capacity warnings** — periodic log lines warn when online peers
  approach or exceed `max_peers`.
- **Periodic diagnostic log summary** every 10 minutes: connection state,
  peer counts by type (direct vs DERP), heap, PSRAM, uptime.
- **SNTP time sync** included in the package so key-expiry timestamps render
  correctly in Home Assistant.
- **Headscale support via `login_server`** — the YAML option points the
  node at a custom control plane (Headscale, or any other Tailscale-
  compatible coordinator) instead of Tailscale SaaS. Empty keeps the
  default. The value may be a bare hostname, an IP, `host:port`, or a
  full `http://host[:port]` URL; `https://` is rejected. The setter
  reaches microlink via a new public `ctrl_host` field on
  `microlink_config_t` (vendored microlink fork change); config-
  supplied values take priority over the NVS-persisted override
  microlink already supported. Authentication, node registration, and
  the streaming MapResponse long-poll against a Headscale 0.23.0 instance
  are verified end-to-end (see *Confirmed working* below). Tailscale
  SaaS remains the default.
- **`contrib/headscale-test/`** — docker-compose harness, minimal
  `config.yaml`, and step-by-step README for standing up a local
  Headscale instance against which the component's auth and register
  flow can be reproduced end-to-end. Not shipped via `packages:`.
- **Packages-based distribution** — end users can drop a one-line
  `packages:` import into their YAML (see `example.yaml`) instead of hand-
  wiring every entity.
- **`example.yaml`** — end-user reference config using the GitHub package.
- **`example-dev.yaml`** — self-contained development config that points at
  the local component checkout and inlines all entity definitions, for
  contributors iterating on the component itself.
- **Comprehensive README** with quick-start, entity reference, configuration
  table, hardware requirements, troubleshooting, how-it-works, credits,
  and a dedicated *Deployment Notes* section covering real-world lessons:
  subnet routers vs userspace WireGuard, auth-key vs node-key expiry, NAT
  traversal realities, the ESPHome package cache footgun, and hardware
  expectations.
- **Screenshots** throughout the README: Home Assistant dashboard, device
  page, auth-key dialog, key-expiry states, web flasher.
- **`SECURITY.md`** describing the vulnerability reporting process.
- **`LICENSE`** (MIT) with proper attribution for microlink, WireGuard,
  Tailscale, and X25519.
- **GitHub Actions workflows:**
  - `validate.yml` — ESPHome config validation on every push and PR.
  - `check-microlink-update.yml` — alerts when the vendored microlink copy
    falls behind its upstream release.
  - `codeql.yml` — GitHub CodeQL static analysis for the Python codegen layer.
- **Dependabot** configuration for automated dependency updates.

### Changed

- **⚠ Breaking — removed the `update_interval` config option.** The
  component is now fully event-driven: sensors publish only when the
  underlying state actually changes, driven by microlink callbacks,
  reconnect transitions, and switch changes. If you had `update_interval:`
  set under `tailscale:`, delete that line — it is now a schema error.
  Diagnostic log cadence (10 min) is now independent of any polling
  interval.
- **⚠ Breaking — auth-key sensors renamed to `key_*`.** The entities
  previously named `auth_key_*` now live under `key_*` (e.g.,
  `key_expiry`, `key_expiry_warning`). This matches the underlying
  Tailscale concept: what the sensor exposes is the *node key* lifecycle,
  not the original auth key. If you had automations referencing
  `sensor.*_auth_key_*`, update them to `sensor.*_key_*`.
- **⚠ Breaking — `Tailscale Peers Total` sensor removed.** It was
  redundant with `Tailscale Peers Online`. Remove any automations that
  referenced it.
- **⚠ Breaking — `Tailscale DERP` switch removed.** Toggling DERP at
  runtime never worked reliably and added confusing state. The reboot
  button added in the same commit provides a cleaner recovery path.
- The default **node-key lifetime is now 180 days** (previously 90 days)
  to match Tailscale's own default.
- **Event-driven sensor publishing** replaced the earlier 30 s polled
  force-publish behaviour. Prior iterations used polling to keep the
  web-server SSE stream alive, but the underlying state-change paths now
  cover every case, and the polling path was pure noise.
- **Thread safety reworked** for the microlink ↔ ESPHome boundary:
  shared state uses `std::atomic`, and all lwIP netif operations are
  wrapped in `LOCK_TCPIP_CORE`.
- `Setup Status` sensor renamed to `Setup Hint` to better reflect its
  purpose (a hint about how to configure `wifi: use_address`).
- The component now uses the
  [Csontikka/microlink](https://github.com/Csontikka/microlink) fork as
  its tracked upstream, vendored as a direct copy into the repo rather
  than a git submodule.
- `example.yaml` now pulls the component + entities via `packages:`
  from GitHub so the build output exactly matches what end users get.
- README badge renames, screenshots refreshed, key-expiry documentation
  rewritten to clarify the relationship between auth keys and node keys.
- Hardware guidance generalised from "ESP32-S3 only" to "ESP32 with a
  currently-tested-on-S3 note," with an explicit acknowledgment that
  only ESP32-S3 + PSRAM has been verified end-to-end.

### Fixed

- **`web_server` + microlink ringbuf assert resolved.** Enabling
  ESPHome's `web_server:` block would reliably crash the device at
  ~50 s uptime with
  `assert failed: prvSendItemDoneNoSplit ringbuf.c:367
  ((pxCurHeader->uxItemFlags & rbITEM_WRITTEN) == 0)`, hit from
  `xRingbufferSendComplete` → `TaskLogBuffer::send_message_thread_safe`
  → `Logger::log_vprintf_non_main_thread_` → `esp_log_va` on the
  `ml_derp_tx_task` path. Root cause: ESPHome's non-main-thread log
  buffer (TaskLogBuffer) races between microlink's high-rate
  `esp_log` calls from `ml_derp_tx_task` / `ml_wg_mgr` and the
  `/events` SSE subscriber that `web_server` adds to the log
  consumer list, corrupting the ringbuf item header. Workaround in
  `example-dev.yaml`: `logger: task_log_buffer_size: 0` disables
  TaskLogBuffer entirely so `esp_log` routes straight to UART. The
  trade-off is that non-main-thread logs no longer reach the HA API
  `/events` stream or the web_server `/events` stream — UART
  (921 600 baud) remains the source of truth for microlink diagnostics.
  Verified 372 s clean with full WireGuard traffic + `web_server: port: 80`
  + 37 tailnet peers. The underlying TaskLogBuffer ringbuf race is an
  ESPHome-core issue and deserves an upstream report separately.
- **~40 s boot-time crash storm resolved.** Under stock settings the
  device would reliably reboot between ~35-45 s uptime with one of
  three symptoms: `task_wdt: loopTask (CPU 1)` watchdog reset,
  `sys_mutex_unlock: failed to give the mutex sys_arch.c:79` from the
  Logger → API log-forward path, or
  `assert failed: lwip_netconn_do_writemore api_msg.c:1738 (offset <
  len)` from `sent_tcp` on the tcpip_thread. Root cause: ESPHome's
  logger calls `uart_write_bytes` on the ESP-IDF UART driver, which
  is installed with `tx_buffer_size=0` and therefore blocks the
  calling task on the hardware-FIFO semaphore whenever the FIFO is
  full. At the default 115 200 baud (~11.5 KB/s) the microlink
  INFO-level log bursts around peer setup / initial MapResponse
  saturate the FIFO, `loopTask` stalls inside `uart_write_bytes`
  for multiple seconds, and the watchdog fires. With
  `LWIP_TCPIP_CORE_LOCKING=y` the stalled `loopTask` was also
  holding the lwIP core lock during the stall, which in turn
  exposed a latent race between `lwip_netconn_do_write`'s
  partial-write UNLOCK/sem_wait/LOCK dance (api_msg.c:1913-1919)
  and the `sent_tcp` callback re-entering `do_writemore` on
  tcpip_thread — the `api_msg.c:1738` assert and the stray mutex
  give failures. The fix has four parts, all in `example-dev.yaml`
  (and any user YAML targeting the same profile) plus one
  microlink change:
  - `logger: baud_rate: 921600` — eight times the throughput of
    the 115 200 default so `uart_write_bytes` drains the FIFO fast
    enough to never block under realistic log volume.
  - `sdkconfig_options: CONFIG_LWIP_TCPIP_CORE_LOCKING: n` — switch
    lwIP from core-locking to the mbox-based api message path so
    the partial-write race window cannot re-appear even if
    `loopTask` stalls briefly for any reason.
  - `sdkconfig_options: CONFIG_LWIP_TCPIP_TASK_STACK_SIZE: "6144"`
    — raise tcpip_thread's stack above the ESP-IDF default 3 072
    so API log-streaming and WireGuard callbacks have headroom
    and cannot silently corrupt adjacent heap objects.
  - `ml_udp.c:201`: `ml_udp_rx` priority lowered from
    `configMAX_PRIORITIES - 2` (23 on a stock build) to `5`. At
    priority 23 pinned to CPU 1 the task could preempt ESPHome's
    priority-1 `loopTask` on the same core; at priority 5 it
    sits in the same tier as other microlink worker tasks and
    can no longer starve the main loop. Not strictly required
    after the baud-rate fix but removes an entire future
    starvation class.
  Verification: 179 s continuous INFO-level stability run against
  the Tailscale SaaS control plane (`controlplane.tailscale.com`)
  with full microlink WireGuard traffic — zero reboots, zero
  asserts, zero `task_wdt` hits. The fix is on the logger UART
  path so it is control-plane-independent; a Headscale endurance
  re-run under the same profile is pending.
- **Headscale initial peer fetch works against non-streaming `serve()`.**
  Headscale v0.28's non-streaming `serve()` path does not write a
  `MapResponse` body for `OmitPeers=false`, so the old two-phase
  `MapRequest` flow (a `Stream=false` peer fetch on stream 3 followed
  by a `Stream=true` long-poll on stream 5) silently hung on stream 3
  and never populated peers. `do_fetch_peers` now sends a single
  `Stream=true` `MapRequest` on stream 5 and reads the initial
  `MapResponse` as the first length-prefixed chunk of the long-poll
  body. The parser was rewritten to use the deterministic 4-byte
  little-endian length prefix instead of the old "scan the first few
  bytes for `{`" heuristic, and to track `h2_parsed` incrementally
  so each Noise frame is parsed once. `do_start_long_poll` is gone —
  the single long-poll is the same connection the initial fetch used.
- **Bulk peer ingest no longer starves IDLE.** On first `MapResponse`
  with ~14 peers, `process_peer_updates` used to drain the entire
  queue in a tight loop. Each `ML_PEER_ADD` does a synchronous NVS
  flash write (~200 ms with NVS cache disabled) plus WireGuard peer
  setup plus a NaCl `box_beforenm` x25519 scalar-mult, so draining
  14 peers back-to-back blocked the `ml_wg_mgr` task for ~3 s and
  tripped `task_wdt` against the IDLE task on its core. Fix: the
  dispatcher now processes **at most one `ML_PEER_ADD` per call**
  and returns so the outer loop's `vTaskDelay(10)` yields. Cheap
  ops (`REMOVE`, `UPDATE_ENDPOINT`) still drain fully per tick.
- **`ml_wg_mgr` moved to CPU 0.** Previously pinned to CPU 1, which
  is also where ESPHome's `loopTask` runs. The WireGuard handshake
  init path calls `x25519` scalar-mult twice (~500 ms each on refc),
  and peer init calls it once more; concentrating all of that on
  CPU 1 starved `loopTask` long enough to trip `task_wdt` on the
  initial MapResponse burst. Moving `ml_wg_mgr` to CPU 0 leaves
  `loopTask` alone on CPU 1.
- **DISCO ping/pong encryption cost reduced ~500 ms → sub-ms.**
  `add_peer` now precomputes the per-peer NaCl `box_beforenm`
  shared secret once at peer-add time and caches it on the peer
  struct. Subsequent `disco_build_ping`, `disco_build_pong`,
  `disco_send_call_me_maybe`, and `process_disco_packet` use
  `box_afternm`/`box_open_afternm`, skipping the x25519 scalar
  multiply on every DISCO packet. Large tailnets that used to
  stutter during periodic DISCO pings now run smoothly.
- **lwIP thread safety** — replaced `ip_input` with `tcpip_input` in the
  WireGuard data path and added `LOCK_TCPIP_CORE` around netif
  operations, eliminating a class of crashes under traffic.
- **Reply routing** — peer reply traffic now tracks per-peer source IPs
  instead of relying on a single `last_rx` fallback, which broke when
  multiple peers were talking to the device simultaneously.
- **`wifi: use_address` injection** — now emitted via `RawExpression`
  C++ code so the ESPHome codegen can safely override the WiFi
  component's configured address at the right point in the init order.
- **`web_server` SSE crashes** — publish sensors only on value change,
  raised `LWIP_MAX_SOCKETS` to 24 to avoid httpd accept errors under the
  additional SSE load.
- **Peers Max sensor** now uses `PEER_SCHEMA` with `accuracy_decimals=0`
  so Home Assistant renders it as an integer count.
- **DERP/Enable switches** — full microlink restart on toggle, switch UI
  rollback if the change fails, HA-API auto-confirm after 30 s if the
  device remained reachable.
- **HA route byte order** — corrected a little-endian / big-endian mixup
  in the HA connection detection logic.
- **Setup Status / Setup Hint** — compares the configured IP with the
  actual VPN IP, not a stale copy.
- **Node-key expiry detection** — values below a sane epoch baseline
  (`2020-01-01 UTC`) are treated as "expiry disabled" (the Tailscale
  control plane sends Go's zero time when an admin disables expiry for
  a node). The `key_expiry` text sensor renders as empty in that state
  so Home Assistant shows "unknown," which is the correct state for a
  timestamp that does not exist. Both "Unknown + OK" and "valid
  timestamp + Warning" are explicitly documented as correct pairs.
- **Auth key no longer logged in plaintext.** Previously the full
  Tailscale auth key was emitted at INFO level inside
  `start_microlink_()`, which meant it landed in the serial console,
  the HA log stream, and any remote log collector the user had wired
  up. The log line now masks the key to its first 12 characters plus
  ellipsis, which is enough to distinguish `tskey-auth-` from
  `tskey-client-` and similar variants during debugging without
  exposing the secret portion.
- **Headscale Noise handshake** — microlink now fetches the server's
  Noise static public key from the Tailscale-compatible `/key?v=88`
  HTTP endpoint at setup time and passes it into `ml_noise_init` as
  the remote static key, replacing the previous behavior of always
  using Tailscale SaaS's hardcoded pubkey. Applies only when
  `login_server` is set; the SaaS path is unchanged. Implemented in
  `microlink/components/microlink/src/ml_coord.c` as a new
  `fetch_server_pubkey()` helper that parses the JSON response,
  extracts the `publicKey` field, strips the `mkey:` prefix, and
  hex-decodes the 32 bytes into a per-instance buffer on
  `microlink_t`.
- **`login_server` URL parsing.** The microlink control-plane host is
  now parsed into host + port + HTTP-Host-header components instead
  of being passed verbatim. Accepts bare hostname, `host:port`,
  `http://host`, and `http://host:port`; the HTTP/1.1 `Host:` header
  and HTTP/2 `:authority` pseudo-header are constructed correctly
  (bare host for port 80, `host:port` otherwise). `https://` is
  rejected because TLS is not implemented in this path. Previously
  the TCP path was hardcoded to port 80 and `ctrl_host` was copied
  raw into the HTTP Host header, which Headscale rejected as
  `400 Bad Request: malformed Host header` for any URL-form value.

### Removed

- **`update_interval` config option** — replaced by the fully
  event-driven publish path (see the Breaking entry above).
- **`Tailscale Peers Total` sensor** — redundant with `Peers Online`.
- **`Tailscale DERP` switch** — runtime toggling was unreliable.
- **Dead `enable_stun` / `enable_disco` knobs** — microlink runs both
  unconditionally and has no way to disable them; the options never
  actually did anything.
- **`tailscale_ip` explicit config parameter** — replaced by runtime
  detection that reads the VPN IP directly from microlink and compares
  it against the WiFi component's `use_address`.
- **Stale "Headscale is not supported" disclaimers** throughout the
  README have been removed in favor of the new Headscale section
  that describes the verified end-to-end auth, register, and
  streaming long-poll paths.
- **SonarCloud integration** — workflow file, `sonar-project.properties`,
  README badges, and the `SONAR_TOKEN` repo secret. Replaced by GitHub's
  native CodeQL static analysis.
- **Stale scaffolding files** from early development: `.gitmodules`,
  `include_fix`, broken symlinks, leftover packages directory.
- **Real Tailscale IPs and tailnet names** scrubbed from tracked files,
  comments, and screenshots (git history was rewritten once to remove
  an earlier leak).

### Security

- **Tailscale auth key is no longer logged in plaintext** on boot
  (`tailscale.cpp:45-47` in earlier revisions). See the Fixed section
  for the full explanation of the fix. This is the reason the v0.1.0
  release is now safe to cut — the prior behavior was a real
  secret-leak path into every log surface the ESPHome runtime
  touches.
- Added `SECURITY.md` describing the vulnerability reporting channel.
- CodeQL static analysis now runs on every push via `.github/workflows/codeql.yml`.
- The CI `validate.yml` workflow now also runs a full `esphome compile`
  of `example.yaml` on every push and pull request, catching C++-level
  breakage in the component or the vendored microlink before it lands
  on `main` and reaches users via `packages: ref: main`. Prior CI only
  ran `esphome config`, which validated YAML schema but never invoked
  the toolchain.
- Git history was rewritten (and force-pushed once, with branch
  protection temporarily relaxed for that single push) to remove a
  previously committed tailnet name and an unmasked device-page
  screenshot. No secrets were in the leaked content, but the cleanup was
  done to keep the public repo free of personal identifiers.

### Known limitations

These are not bugs — they are the current boundaries of what has been
verified. Treat them as the honest answer to "can I rely on this for X?"

- **Only ESP32-S3 with PSRAM is verified end-to-end.** Other ESP32
  variants (classic ESP32, C3, C6, P4) may work via microlink, but are
  not tested by this project. If you try it on a different chip, please
  open an issue with your results.
- **Node-key auto-renewal at 180 days is not yet verified.** The
  component exposes the current expiry timestamp via the `key_expiry`
  sensor and warns via `key_expiry_warning`, but whether microlink
  renews the node key without a device reboot has not been confirmed in
  a long-running deployment. Plan to reflash / reboot the device at
  least once every 180 days until this is verified.
- **Subnet routes and exit-node functionality** are intentionally
  out of scope for this release. The ESP is a *node* on your tailnet,
  not a gateway.
- **No automated tests** beyond the ESPHome config validation CI. The
  component has been tested manually and in a live deployment.

### Confirmed working

- **OTA updates over the Tailscale IP** — flashing the device via its
  `100.x.x.x` tailnet address (while the LAN path is unavailable) has
  been verified end-to-end.
- **Headscale authentication, registration, and streaming long-poll.**
  Against a local Headscale 0.23.0 instance (see `contrib/headscale-test/`),
  the device completes the Noise IK handshake,
  registers via `/machine/register`, and the streaming `/machine/map`
  long-poll on HTTP/2 stream 5 stays open and delivers delta
  `MapResponse` chunks on every periodic endpoint update. Verified with
  both bare-IP (`login_server: "192.168.1.42"`) and URL
  (`login_server: "http://192.168.1.42:80"`) forms. `headscale nodes list`
  shows the node present with IP `100.64.0.1` and online.

---

<!-- Link references for the Keep a Changelog tooling -->
[Unreleased]: https://github.com/geriaune/gn-alarmoo/compare/v2.2.1...main
[2.2.1]: https://github.com/geriaune/gn-alarmoo/compare/v2.2.0...v2.2.1
[2.2.0]: https://github.com/geriaune/gn-alarmoo/compare/v2.1.2...v2.2.0
[2.1.2]: https://github.com/geriaune/gn-alarmoo/compare/v2.1.1...v2.1.2
[2.1.1]: https://github.com/geriaune/gn-alarmoo/compare/v2.1.0...v2.1.1
[2.1.0]: https://github.com/geriaune/gn-alarmoo/compare/v2.0.2...v2.1.0
[2.0.2]: https://github.com/geriaune/gn-alarmoo/compare/v2.0.1...v2.0.2
[2.0.1]: https://github.com/geriaune/gn-alarmoo/compare/v2.0.0...v2.0.1
[2.0.0]: https://github.com/geriaune/gn-alarmoo/compare/v1.1.1...v2.0.0

<!-- The [0.x] links below are upstream Csontikka/esphome-tailscale references. -->
