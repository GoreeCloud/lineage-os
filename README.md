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

## Download helper (development)

Create a trusted, private local download directory outside the repository. Run `python3 tools/fetch.py /path/to/downloads --with-gapps` for a no-network preview; add `--apply` to actually fetch every pinned file, including optional GApps. Omit `--with-gapps` for the Google-free set. Select one or more exact filenames with repeated `--file`. Downloads stop on failure, never overwrite existing files and publish only after length and SHA-256 match. No automated resume, no hostile/concurrently changed directory support, and no signature or flashing qualification. The full-set verifier expects every manifest entry including optional GApps; Google-free downloads can use a reviewed manifest subset. Copy Partitions remains a separate official-guide step, not a verified manifest entry.

Run `python3 -B -m unittest discover -s tests -v` for synthetic tests. No device operation is performed.

## Continuous maintenance

The [Upstream maintenance workflow](https://github.com/GoreeCloud/lineage-os/actions/workflows/upstream.yml) checks publisher metadata daily at 12:23 UTC and on manual dispatch or relevant commits. It compares the full pinned ROM, recovery, boot stack and optional GApps identities, including hashes, sizes and URLs. When publisher metadata changes, it opens or updates a maintenance issue containing a candidate manifest. A new Android major version, malformed or unavailable metadata blocks automatic selection. The workflow does not overwrite packages.json, authorize flashing, or guarantee upstream availability. Review, download and verify candidate bytes/signatures, qualify the independent customization layer and phone, then promote the reviewed manifest; preserve the previous set and close the issue only after resolution. GitHub schedules are best-effort and public repositories may have scheduled workflows disabled after inactivity. Inspect Actions status periodically.

Run `python3 -B tools/upstream.py` for a live check (0=current, 3=candidate drift, 2=blocked). The current mapping is LineageOS 24.0 / Android 17 (SDK 37) / ARM64; changes require explicit mapping review.
