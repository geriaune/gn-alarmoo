# gn-alarmoo — Paradox Alarm Wi-Fi & VPN Module

Connect a Paradox alarm panel to Home Assistant over Wi-Fi with optional VPN

## Hardware module v1 vs v2

Two hardware modules are supported, each with its own set of ESPHome configs:

| Module | Connectivity | ESPHome config | ESP | Status LED |
|---|---|---|---|---|
| **v1** | Wi-Fi only | `paradox-*-v1.yaml` | ESP32-C3 (configs ship for C3; also runs on an S3) | none (red power LED only) |
| **v2** | Wi-Fi + Tailscale/Headscale VPN | `paradox-*.yaml` | ESP32-S3 only | RGB status LED |

The v1 firmware is small enough to run on an **ESP32-C3 or an ESP32-S3** — it
has no VPN stack, so it needs no PSRAM. **VPN support (v2) requires an
ESP32-S3** with ≥ 8MB flash and ≥ 8MB PSRAM; a C3 cannot run it.

Each config set ships ready to flash for the board it was built around — the v1
configs for an ESP32-C3, the v2 configs for an ESP32-S3:

| Config | `esp32:` block | UART TX | UART RX |
|---|---|---|---|
| `paradox-*-v1.yaml` | `variant: esp32c3`, `flash_size: 4MB` | `6` | `7` |
| `paradox-*.yaml` | `board: esp32-s3-devkitc-1` | `19` | `20` |

Both pinouts are confirmed working against a panel. To run a v1 config on an S3
instead, replace the `esp32:` block with `board: esp32-s3-devkitc-1` and set
`tx_pin: 19` / `rx_pin: 20` to match that module's wiring.

On a Seeed Studio XIAO ESP32-C3 the GPIO numbers are not what's printed on the
board — GPIO6 is silkscreened **D4** and GPIO7 is **D5**. Wire against the D
labels, but keep the GPIO numbers in the YAML: ESPHome's `tx_pin`/`rx_pin` take
the GPIO number, not the D label.

Pick the file matching **both** your module and your panel, e.g. a v1 module on
an SP7000 uses [paradox-sp7000-v1.yaml](paradox-sp7000-v1.yaml), a v2 module on
the same panel uses [paradox-sp7000.yaml](paradox-sp7000.yaml).

Everything below describing Tailscale, Headscale, `login_server`, exit nodes or
`use_address: "100.x.y.z"` applies to the **v2** module only. On a v1 module
you point PAI and the ESPHome integration at the module's LAN IP instead.

> ⚠️ Don't confuse the hardware module version with the release tags: `v1.x` /
> `v2.x` tags are firmware/ESPHome-compatibility versions (see
> [Software Stack](#software-stack)) and are independent of which hardware
> module you own.

---

> ⚠️ **Important:** Only one module can use the serial interface at a time. Remove any existing IP150 or GSM modules before connecting this one. Make sure your panel is not locked or running firmware with encrypted serial comms (maybe they have fixed this already? Don't update your panel's firmware if this works!).
> 
> 🔒 **Network Security:** The serial stream is exposed over the network **without authentication**.
> Anyone with access to port `10000` on the ESP can talk directly to your alarm panel.
> Keep the ESP on an isolated IoT Wi-Fi network or a dedicated VLAN with no external access.
> The Tailscale/VPN layer (v2 module) encrypts transit to HA, but does **not** protect the ESP itself from
> other devices on the same local network segment. The v1 module has no VPN layer at all, so keeping it
> on an isolated network is the only protection — never expose port `10000` beyond your LAN.

---

## How It Works

**v2 module — the VPN runs on the ESP itself:**

```
  Paradox panel
       │  serial cable
       ▼
  ESP32-S3 ── Tailscale (WireGuard) runs on the chip and encrypts the stream
       │
       │  Wi-Fi ─► router ─► LAN / internet       [already encrypted, end to end]
       ▼
  Home Assistant ── Tailscale app decrypts
       │
       ▼
  PAI app ─► MQTT ─► HA entities
```

**v1 module — Wi-Fi only, no VPN:**

```
  Paradox panel ──serial──► ESP32-C3/S3 ──Wi-Fi, NOT encrypted──► Home Assistant ─► PAI app ─► MQTT
                                          (keep it on your LAN)
```

The ESP32 exposes the panel's UART on port `10000`. On a v2 module the ESP is a
node on your tailnet: the stream is encrypted by WireGuard on the ESP **before**
it goes out over Wi-Fi, so it crosses your Wi-Fi, router and the internet
encrypted and is only decrypted by Tailscale on the Home Assistant side. On a v1
module the same stream goes over Wi-Fi in plain form, so keep that module on an
isolated local network (see *Network Security* above).

The **Paradox Alarm Interface (PAI)** app in Home Assistant connects to port
`10000`, decodes the data, and pushes it to an MQTT broker — making all zones,
sensors and PGMs available as HA entities.

> ⚠️ **Important:** (v2 module) When using the Plug-and-Play cable, serial communication over USB must be redirected to `UART0` — making GPIO19/20 available for panel communication (port marked as "USB"). The v1 configs leave `logger:` on its defaults: the C3 pinout uses GPIO6/7 for the panel, so there is no clash with the logger to route around.
> 
> (v2 module) "Exit Node" MUST be enabled for the Home Assistant Tailscale App (default) when your ESP is behind heavily restricted NAT or cellular internet! Traffic must be routed through HA in these situations; otherwise, the module will not be reachable from other Headscale nodes. This is also the preferred configuration in general.
---

## Hardware

| Part | Notes |
|---|---|
| ESP32-S3 N16R8 (16MB flash, 8MB PSRAM) | Min 8MB flash and 8MB PSRAM is required for VPN support (v2 module). The Wi-Fi-only v1 module needs no PSRAM and ships configured for an ESP32-C3 with 4MB flash |
| External Wi-Fi antenna | Optional, helps in poor signal spots |
| 4-pin Molex KK / Dupont connector | Connects to panel serial port |
| DC buck step-down (12V → 5V) | Powers ESP from panel's 12VDC rail |
| USB Type-C connector (with data pins) | For module power and TX/RX |
| 24 AWG wire | Low current draw (~1W total) |

**Panel wiring (confirmed for SP6000/SP7000 and SP7000+; swap TX/RX if no connection):**

```
Serial on Panel         BUCK              ESP32
┌───────┐               
│ Tx   ┌╵   == > == > == > == > == > == > RX
│ Rx   │    == > == > == > == > == > == > TX
│ GND  │    == > IN(-)   ->   OUT(-) == > USB GND 
│ AUX+ └╷   == > IN(+)   ->   OUT(+) == > USB 5V
└───────┘
```

✅ You can get one already built here: - [geriaune](https://link.geriaune.pro/gn-alarmoo)

<img src="images/gn-alarmoo-made.jpg" width="400">
---

## Status LED Indicator

On the v2 module the RGB LED provides visual feedback about the device's connection status.

**v2 module (`paradox-*.yaml`):**

| State | LED Color | Pattern | Meaning |
|-------|-----------|---------|---------|
| Booting | 🔴 Red | Blinking | Device initializing, WiFi not yet available |
| No WiFi | 🟡 Yellow | Blinking | Device is trying to connect to WiFi network |
| WiFi Only | 🔵 Blue | Solid | Connected to WiFi, VPN is not active |
| VPN Connected | 🟢 Green | Solid | Connected to WiFi and Tailscale VPN |

**v1 module (`paradox-*-v1.yaml`):**

| State | LED Color | Pattern | Meaning |
|-------|-----------|---------|---------|
| Powered | 🔴 Red | Solid | Board has power |

The v1 module has no RGB LED — the red LED is a plain power indicator and is
not driven by the firmware, so there is no visual connection status. Check the
device's state in Home Assistant or the ESPHome logs instead.

## Light Integration to HA

(v2 module only — the v1 module exposes no light entity.) This light can be integrated with Home Assistant; however, there is limited practical value, since the entity status will become “Unavailable” whenever the module loses Wi-Fi/VPN connectivity or stops reporting to Home Assistant.

---

## Software Stack

Install these as **Home Assistant Apps/Add-ons**:

1. **ESPHome** — flashes and manages ESP32 firmware
2. **Mosquitto broker** — MQTT broker
3. **[Paradox Alarm Interface (PAI)](https://github.com/ParadoxAlarmInterface/pai)** — decodes panel data → MQTT
4. **Tailscale or Headscale** — VPN (**v2 module only**; optional but recommended if HA is remote)

For VPN you also need a free [Tailscale](https://tailscale.com) account, or a self-hosted [Headscale](https://headscale.net) server. The v1 module is Wi-Fi only — skip items 4 and anything VPN-related below.

> ⚠️ **Release tags v1.x vs v2.x** (not the same thing as the hardware module
> version above): v1 (`v1.x` tags) targets older ESPHome releases. v2
> (`v2.x` tags, this branch) is tested against current ESPHome — notably,
> ESPHome's `esphome::network` API changed in a recent release and broke
> the `stream_server` component upstream depends on, which had to be
> patched to build again (see *About This Fork* below). If you're on an
> older ESPHome install and don't want to upgrade it, stay on a `v1.x` tag.

Working stack for release tags `v1.x`:
- Headscale version v0.28.0
- Tailscale (2026-06-16)
- ESPHome Device Builder version: 2026.5.3
- WiFi and cellular networks
- gn-alarmoo v2 hardware module

Working stack for release tags `v2.x`:
- Headscale version v0.29.3
- Tailscale (2026-08-03)
- ESPHome Device Builder version: 2026.11 (also tested on 2026.9.0)
- WiFi and cellular networks
- gn-alarmoo v2 hardware module (`paradox-*.yaml`)
- gn-alarmoo v1 hardware module (`paradox-*-v1.yaml`, Wi-Fi only — no Headscale/Tailscale involved)

ESPHome support per `v2.x` release:

| Release | ESPHome |
|---|---|
| `v2.3.1` and later | 2026.9.0 or newer, including 2026.11 |
| `v2.3.0` | 2026.9.0 or newer, but does **not** build on 2026.11 — use `v2.3.1` |
| `v2.0` – `v2.2` | tested on 2026.7.3 |

---

## About This Fork

This repo vendors and patches the upstream `esphome-tailscale` and
`esphome-stream-server` components rather than pulling them live from
upstream, so an upstream change can't unexpectedly break your build. Notable
differences from upstream as of **v2.3.3**:

- **Builds on current ESPHome.** Upstream `oxan/esphome-stream-server` calls
  `esphome::network::get_use_address()`, which was renamed/removed in ESPHome
  ≥ 2025.11.0 (replaced by `get_use_address_to()`) — upstream fails to
  compile on recent ESPHome versions. This fork's vendored `stream_server`
  component is patched to use the current API, so `paradox-*.yaml` builds
  cleanly on current ESPHome (last verified: 2026.11).
- **Builds on ESPHome 2026.11.** ESPHome 2026.11 leaves TLS and the CA
  certificate bundle out of the build unless a component asks for them. The
  vendored `tailscale` component now asks, so microlink compiles and HTTPS
  `login_server` and the DERP relay keep working (v2.3.1).
- **microlink kept in sync with upstream.** The vendored `microlink/` is the
  copy from upstream `esphome-tailscale` (currently v0.5.33), which includes
  among others the fix for single-core chips tripping the task watchdog while
  connecting and the 1280-byte tunnel MTU. The upstream commit it matches, and
  the local changes on top, are recorded in
  [microlink/UPSTREAM](microlink/UPSTREAM); a weekly workflow opens an issue
  when upstream moves on.
- **No telemetry.** Anonymous telemetry (on by default upstream, phoning
  home to a Cloudflare Worker on boot and roughly daily) has been removed
  entirely — both the device-side sender and the collector backend. Nothing
  is sent anywhere by this firmware.
- **Fixed Headscale handshake version mismatch.** The Noise pubkey fetch was
  hardcoded to request `/key?v=88` while the handshake itself declared a
  newer protocol version, so Headscale ≥ 0.24 rejected the connection with
  "unsupported client version." Both request paths now consistently use the
  same protocol version. (Fixed here first; upstream has since fixed it too.)
- Per-panel configs (`paradox-sp6000.yaml`, `paradox-sp7000.yaml`,
  `paradox-sp7000+.yaml`) confirmed against real hardware, with the tested
  software/hardware stack documented above. The matching `-v1.yaml` files are
  the same configs with the VPN layer stripped out for the Wi-Fi-only v1
  hardware module.
- **`login_server` now also accepts `https://` URLs** for self-hosted
  Headscale — previously only `http://` worked.
- **The DERP relay's TLS certificate is verified by default**
  (`derp_tls_verify: true`), against the ESP-IDF public-CA bundle. Set
  `derp_tls_verify: false` under `tailscale:` only if you self-host a DERP
  relay with a private or self-signed CA.
- **An expired node key is replaced and the VPN restarts on its own**, without
  a reboot.
- **OTA uploads are encrypted** with the `api:` encryption key
  (`ota: encryption:`) in place of an OTA password. This needs ESPHome 2026.9.0
  or newer. See the comments in the `ota:` block for the one-time migration of a
  device flashed with a password.
- **Logger defaults to `level: INFO`** (per upstream's own recommendation) to
  suppress noisy Tailscale/microlink debug messages on the serial console;
  switch to `DEBUG` if you need the verbose output.

See [CHANGELOG.md](CHANGELOG.md) for the full history — upstream's changelog
entries are kept for reference, with this fork's own changes called out
separately at the top.

---

## ESPHome Config (`paradox-*.yaml` / `paradox-*-v1.yaml`)

Key settings — see the full file in this repo for the complete config.

> The `packages: tailscale:` and `tailscale:` blocks shown below exist **only in
> the v2 configs**. The `paradox-*-v1.yaml` files pull in `stream_server` alone
> and have no VPN configuration at all. The `logger:` settings below are also
> v2-only — the v1 configs leave `logger:` on its defaults.

⚠️ **Important:** :
> The following pasted Tailscale package and stream server `external_components` code is for the original repositories.
> The `paradox-*.yaml` files in this repo use explicit refs to my repository for supported alarm panels, so ESPHome upgrades are less likely to break your alarm panel integration.
> If you want the latest upstream version or a specific release, replace those YAML lines with the code shown below.
> Note that upstream `oxan/esphome-stream-server` does **not** build on ESPHome 2025.11 or newer (see *About This Fork*), so keep this repo's `stream_server` on current ESPHome.

```yaml
...
# Tailscale VPN package
packages:
  tailscale:
    url: https://github.com/Csontikka/esphome-tailscale
    ref: main
    files: [packages/tailscale/tailscale.yaml]
    refresh: 0s

external_components:
  - source: github://oxan/esphome-stream-server
...
```

> ⚠️ **Important:** `logger: baud_rate` must stay at `115200` — the module's USB cable only outputs logs to your PC at that rate. Changing it does not affect the panel's own serial speed, which is set separately under `uart:` (see the table below).

> ⚠️ **Important:** Different panels may have different serial connection speed. Below are ones confirmed working:

| Panel | Baud rate |
|---|---|
| SP6000/SP7000 | `9600` |
| SP7000+ | `115200` |


**Secrets to add in ESPHome:**
```yaml
wifi_ssid: "YourSSID"
wifi_password: "YourPassword"
api_encryption_key: "base64-key-from-ESPHome"   # 32-byte base64 key ESPHome generates when you add the device
tailscale_auth_key: "tskey-auth-****"   # v2 module only — generate one by adding a linux device in the Tailscale/Headscale
```

The API encryption key is referenced as `!secret api_encryption_key` rather than
being written into the YAML, so no usable key ships in this repo. Copy the key
ESPHome generates for your device into your ESPHome secrets.

The same key also encrypts and authenticates OTA updates (`ota:` →
`encryption:`), so there is no separate OTA password. A module flashed earlier
with an OTA password needs one migration install first; the comments in the
`ota:` block of each config walk through it.

Self-hosting a DERP relay with a private or self-signed certificate? Add
`derp_tls_verify: false` under `tailscale:` (v2 only). Relays with a public
certificate, including Let's Encrypt, need nothing.

After flashing a **v2** module, find the Tailscale IP in the ESP logs or your Tailscale dashboard, then uncomment and set `use_address` in your ESPHome `paradox.yaml` file.

On a **v1** module there is no Tailscale IP — if mDNS discovery is unreliable on your network, set `use_address` to the module's LAN IP (ideally a DHCP reservation) instead.

---

## PAI App Configuration

| Setting | Value |
|---|---|
| `CONNECTION_TYPE` | `IP` |
| `IP_CONNECTION_HOST` | v2: your Tailscale IP of ESP (`100.x.y.z`) — v1: the module's LAN IP (`192.168.x.y`) |
| `IP_CONNECTION_PASSWORD` | Panel password (default: `paradox`) |
| `IP_CONNECTION_BARE` | ✅ Enable (⚠️ required!) — this hides under "Show unused optional configuration options" |
| `MQTT_ENABLE` | ✅ Enable |
| `MQTT_USERNAME` / `MQTT_PASSWORD` | Match Mosquitto broker user |
| `MQTT_HOST` | HA's local IP (find with `ha network info`) |
| `PASSWORD` | for SP6000/SP7000: `0000` / for SP7000+: `a` |
| Port (Network section) | `10000` |

> Use the local HA IP (e.g. `192.168.0.222`), not `127.0.0.1` — it won't work inside Docker.

**Healthy PAI log output:**
```
INFO - Connection established
INFO - Panel Identified SP7000 version 7.0
INFO - Authentication Success
INFO - Connection OK
```

---

## ESPHome

Go to **HA Settings → Apps → ESPHome** and enable **"Use ping for status"**.
mDNS doesn't work across subnets (VPN), so ICMP ping is needed to show nodes as online.
On a v1 module with HA on the same subnet, mDNS works and this is not needed.

---

## VPN IP Note (v2 module)

Every re-flash from PC or re-authentication assigns a new Tailscale IP. When that happens, update the IP in:
- ESPHome device config (`use_address`)
- PAI App (`IP_CONNECTION_HOST`)
- ESPHome integration in HA

---

## Credits

This component provides the ESPHome and ESP32 integration only. The wire protocol, WireGuard cryptography, discovery/STUN, and DERP implementations are all developed and maintained by upstream projects:

- [ESPHome](https://github.com/esphome/esphome)
- [Paradox Alarm Interface (PAI)](https://github.com/ParadoxAlarmInterface/pai)
- [esphome-tailscale](https://github.com/Csontikka/esphome-tailscale)
- [MicroLink v2 — ESP32 Tailscale Client](https://github.com/CamM2325/microlink)
- [esphome-stream-server](https://github.com/oxan/esphome-stream-server)
- [Full build article](https://geriaune.pro/howto/2026/05/01/10-paradox-alarm-wi-fi-and-vpn-module/)
- [Hardware](https://link.geriaune.pro/gn-alarmoo)

## Trademark & non-affiliation notice

This project is not affiliated with, sponsored by, or endorsed by Tailscale Inc., Jason A. Donenfeld, or the WireGuard project.

    "Tailscale" is a trademark of Tailscale Inc. "WireGuard" is a registered trademark of Jason A. Donenfeld. Both names are used here only to describe interoperability with the respective services and protocols. No Tailscale source code is included, copied, or redistributed in this repository — the protocol layer is provided by the separate, independently-maintained microlink library.

    This is an independent community effort for educational and interoperability purposes. The authors make no guarantees about security, correctness, stability, or compatibility with official Tailscale software, Upstream project changes or used hardware. Use at your own risk.
