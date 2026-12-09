# GoreeCloud LineageOS Toolkit

Independent development toolkit for OnePlus Nord N200 5G (`dre`, DE2117, ARM64). Not affiliated with LineageOS, OnePlus or Google. Not a flashable distribution yet.

Baseline: official LineageOS 24.0 / Android 17 nightly dated 2026-12-04; optional MindTheGapps Android 17 ARM64. See `packages.json` for pinned publisher metadata and `tools/verify.py` for offline size/SHA-256 verification. The official device wiki requires Android 12 firmware for initial installation, A/B partition preparation and the matching boot stack; verify the current device and official instructions before any change.

- [Official device guide](https://wiki.lineageos.org/devices/dre/)
- [Installation guide](https://wiki.lineageos.org/devices/dre/install/)
- [Official builds](https://download.lineageos.org/devices/dre/builds)
- [Google Apps guide](https://wiki.lineageos.org/gapps/)
- [Android OTA signing](https://source.android.com/docs/core/ota/sign_builds)

## Strategy
Keep original signed ZIPs and images byte-for-byte unchanged. Download from original publishers; do not publish Google proprietary apps or firmware blobs without confirmed redistribution rights. A/B payloads and AVB metadata require coordinated rebuild and signing for system modifications; never remove verification or device assertions. Customizations start as separately reviewed apps/settings/assets, then optional recovery add-ons only after compatibility, signing and physical-device tests. Do not flash a wrapper archive. Keep a tested backup and a stock recovery route; never relock a bootloader on unqualified modified software.

## Usage
`python3 tools/verify.py packages.json /path/to/downloads` checks local artifact lengths and SHA-256 against the pinned metadata. It does not download, extract, flash, authenticate a signing certificate, or establish compatibility. Missing or mismatched files fail. Use publisher signature verification and official installation instructions separately. No automatic flashing, unlocking, wiping or partition changes.

## Governance
GoreeCloud UI: accessible tooling; Mesh: scoped future interfaces; Identity: owner-authorized operations; Open Sync: opt-in app-state only; Wardveil: integrity and signing gates; GoreeShield: local-only device metadata and no telemetry. Integration is planned, not qualified. No production infrastructure changes.

Original toolkit code: see [LICENSE](LICENSE). Upstream projects and third-party binaries retain their own licenses. No binary redistribution rights are asserted.
