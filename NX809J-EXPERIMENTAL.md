# NX809J Orange State — GBL Chainload 2.3.4

Experimental device-specific port, based on [1vivy/gbl-chainload v2.3.4](https://github.com/1vivy/gbl-chainload/tree/v2.3.4) (3f19d7afe3b14ef836a0804ea2d67987866cde09). Original project and BSD-3-Clause license: 1vivy and upstream contributors. NX809J adaptation and hardware validation: Austin Young (EliteDarkKaiser).

## Supported test configuration
RedMagic 11 Pro NX809J (canoe), existing Global 11.0.18 boot-chain baseline, Resurrected Remix 17 with 11.5.6-derived vendor. This is not a firmware upgrade or a general device unlock utility. No display stack, Pixel device, ABL partition, XBL partition or vbmeta changes are required. The NX809J option retains the compatibility policy and required EFISP hook; upstream default remains unchanged.

## Build and package on Linux
Install Git, Docker, Python 3 and Android platform-tools. Clone the fork and initialize pinned submodules:
```sh
git clone --recurse-submodules -b nx809j-experimental-2.3.4 https://github.com/austineyoung2000/gbl-chainload.git
cd gbl-chainload
git submodule update --init --recursive
bash tests/host/095_nx809j_blockio_policy.sh
./scripts/build.sh --nx809j --no-recovery --no-host
```
The output is `dist/gbl-chainload-nx809j.efi` (EFI only). To reproduce the tested variant's label, use `--nx809j-experimental` instead, with corresponding EFI filename. Build timestamps/toolchain differences can change EFI hashes.

Use your own exact known working NX809J Orange State 2.2.2 image or verified EFISP backup as the template. The packaging helper accepts only known hashes from this validation; unknown inputs fail closed. It preserves the cached ABL, source metadata and device-specific profile, adds the v2.3.4 manifest where needed, and combines that overlay with the new EFI. No raw device-specific firmware files need to be committed to Git.
```sh
python3 scripts/package-nx809j.py --efi dist/gbl-chainload-nx809j.efi --template /path/to/your/working-orange-state.img --out NX809J-OrangeState-2.3.4.img
```
Inspect with upstream 2.3.4 host tools (`gbl inspect NX809J-OrangeState-2.3.4.img`), check SHA-256 and size; never flash the standalone EFI. The validated payload is 1,413,656 bytes; EFISP is 3,145,728 bytes. The script does not access or write any device.

## Installation and recovery
Only for the exact tested baseline. Back up user data and have the working EDL recovery kit available. Do not relock the bootloader. From rooted Android, check EFISP size and back it up to the computer:
```sh
adb shell "su -c 'blockdev --getsize64 /dev/block/by-name/efisp'"
adb exec-out "su -c 'cat /dev/block/by-name/efisp'" > efisp-backup.img
stat -c '%s' efisp-backup.img
sha256sum efisp-backup.img
```
The backup must be 3145728 bytes; retain it off-device. Compare the downloaded asset hash against the release checksum. Stage first from current GBL bootloader fastboot (not fastbootd):
```sh
adb reboot bootloader
fastboot getvar is-userspace
fastboot getvar partition-size:efisp
fastboot getvar gbl-chainload_version
fastboot stage NX809J-OrangeState-2.3.4.img
fastboot oem boot-efi
```
If the temporary session works, verify logs from Android as shown below. Re-enter bootloader and confirm the original version and partition size. Only proceed after successful temporary boot and with the recovery kit ready:
```sh
adb reboot bootloader
fastboot flash efisp NX809J-OrangeState-2.3.4.img
```
If either send or write fails, stop. If both succeed, reboot bootloader and verify version/build, then reboot Android:
```sh
fastboot reboot bootloader
fastboot getvar gbl-chainload_version
fastboot getvar gbl-chainload_build
fastboot reboot
```
Use the actual selected asset filename in all commands. If Android is unreachable, use the known-good EDL recovery path to restore the original EFISP; do not assume fastboot will remain available. No guarantee of safety; boot-chain images can brick devices.

## Hardware evidence (2026-12-25)
The exact experimental-labeled image, SHA256 `e3691453b1124a62203d5fe5ca41b8d2d6b244c8fc14e37a35f550cd91fb49c5`, passed:
- Temporary RAM boot, with `source=staged-buffer` and all 1,413,656 bytes.
- Original EFISP SHA unchanged after RAM boot.
- Permanent bootloader installation, fastboot access and RR boot; multiple log sequences reported `source=efisp-blockio`.
- Cached ABL handoff (688128 bytes), mode-2 profile load, NX809J missing-Oppo-reserve handling and installation of 141 BlockIO records.
- 11 host policy assertions, compilation and GBLP1 verification.

The separately rebuilt clean-label variant (SHA256 `839b9991433f83f1df45eb7511d7d8eac3f4d38805491719ae1d45b4b4c4273a`) retains identical overlay bytes and the same compatibility logic. It passes offline checks but has not itself been hardware-tested. Both are experimental release candidates. Full power-off boot, recovery boot, and repeat userdata/fingerprint checks remain pending.

Read logs:
```sh
adb exec-out "su -c 'cat /dev/block/by-name/logfs'" > logfs.img
strings -a logfs.img | grep -iE 'gbl-chainload|gbl-payload|BlockIoHook|BootFlow'
```
Look for version 2.3.4 and `source=staged-buffer` (temporary) or `source=efisp-blockio` (permanent) within the same session, not older rotated logs.
