# Recovery preparation — dre / DE2117

Status: documentation and publisher metadata only; no device acceptance or flash authorization.

The [official device guide](https://wiki.lineageos.org/devices/dre/install/) is authoritative. The checked device definition specifies ARM64, DE2117, A/B, Android 12 firmware for initial installation, recovery in boot, and dtbo/vbmeta/vendor_boot as additional prerequisites. Never apply these to another variant or use mixed-date images.

- Confirm the exact handset, current OS/firmware, bootloader status, and whether this is a clean install, supported upgrade, or update. Back up all data and independently verify restoration.
- Follow the official fastboot instructions for any required boot-stack and recovery setup; these are not recovery ZIPs.
- The initial-install guide lists [copy-partitions-20261011-signed.zip](https://mirrorbits.lineageos.org/tools/copy-partitions-20261011-signed.zip) as a one-time A/B firmware consistency step. No publisher checksum was located; do not treat it as verified by the manifest. Review and verify the upstream signature before use.
- ROM and optional Android 17 ARM64 MindTheGapps are separate recovery sideload packages. Follow any required recovery reboot between installations; GApps must precede first system boot when installing it fresh.
- super_empty.img and build-manifest.xml are reference artifacts, not routine flash steps. Do not flash an image simply because it is listed.
- Use the official [firmware instructions](https://wiki.lineageos.org/devices/dre/fw_update/) where applicable; no stock firmware or recovery guarantee is provided.

Do not disable AVB, remove device checks, relock a modified device, or treat SHA-256 as an OTA signature. No automated destructive commands are supplied. The full source manifest is available from the publisher at the URL pinned in packages.json.

## Customization workflow

Prefer original signed ROM plus separate owner-installed APKs and assets. Recovery add-ons require a reviewed install mechanism for this device and Android version, isolated testing, signing, explicit recovery trust, backup and uninstall/rollback. A modified payload requires compatible target-files generation and OTA/AVB signing; do not unzip/repack the upstream ROM. GApps are proprietary and optional; no redistribution or modification rights assumed.
