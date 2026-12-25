# NX809J experimental compatibility port

This branch is based on upstream gbl-chainload v2.3.4 (3f19d7afe3b14ef836a0804ea2d67987866cde09). Original project and license: 1vivy, BSD-3-Clause. NX809J adaptation maintained by Austin Young (EliteDarkKaiser).

This is an opt-in source-only development branch for the RedMagic 11 Pro (NX809J, canoe), targeting the existing Global 11.0.18 boot-chain baseline with RR and 11.5.6-derived Android vendor. It is not a general firmware upgrade or a validated production release. The default build remains upstream-compatible; no Pixel or Android display-stack changes are included.

The NX809J variant adapts partition discovery to the non-Oppo device layout while retaining strict error handling for discovered partitions and required EFISP handling. The previous device-specific firmware inputs are not distributed here.

Build with the upstream Docker-based build environment:
```sh
./scripts/build.sh --nx809j-experimental --no-recovery --no-host
```

Host policy regression test:
```sh
bash tests/host/095_nx809j_blockio_policy.sh
```

The local firmware build and 11 policy checks passed. The assembled candidate passed offline structural validation, but the new EFI has not yet been boot-tested on hardware. No prebuilt image, private firmware inputs, or device-specific profile are included in this fork. Do not deploy to other models or flash as a production update before hardware validation and a verified recovery plan.
