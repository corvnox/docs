# corvnox-app-console

**Layer:** Bare-console / installer / recovery host · **Depends on:** types, kernel, render (software), session/ipc, config · **Consumed by:** live ISOs, installers, servers, recovery.

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

## Structural tree

```text
corvnox-app-console/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/corvnox-console/
│   ├── Cargo.toml                   # types, kernel, render(software), session/ipc, config; no compositor
│   ├── src/
│   │   ├── main.rs
│   │   ├── kms/{mod.rs,drm.rs,dumb.rs,renderer_sw.rs,gles.rs,handoff.rs}
│   │   ├── input/{mod.rs,evdev.rs,xkb.rs,seat.rs,keymap.rs}
│   │   ├── fonts/{mod.rs,bitmap.rs,psf.rs,unifont.rs,freetype.rs}
│   │   ├── console/{mod.rs,restore.rs,vt.rs,serial.rs}
│   │   └── modes/{installer.rs,recovery.rs}
│   └── tests/{golden_tui.rs,fallback.rs,restore.rs}
├── systemd/{corvnox-console@.service,corvnox-console-vt.conf}
├── scripts/{qemu-bios.sh,qemu-uefi.sh,qemu-serial.sh}
└── docs/README.md
```

## What belongs where

- KMS/DRM dumb-buffer + software renderer (GLES later), evdev/libinput + libxkbcommon + libseat/logind seat handling, built-in bitmap/PSF/Unifont fonts (+ optional FreeType), VT handoff/restore, serial console host, installer/recovery TUI modes.

## Contracts and boundaries

- No compositor/GPU/fontconfig daemon/DBus session/network requirement; fallback chain KMS/DRM -> fbcon -> serial; no bricks.
- Software renderer and golden TUI must match core contract; no desktop window chrome; root only for DRM/evdev, drop after setup where possible.
- Serial mode is termios/PTY-like and 80x25-safe; no UTF-8 box-drawing assumptions; keyboard layout/font selected in console.
- Installer runs as root: no secrets in logs, no unauthenticated network services, autologin only live/trusted.

## Construction manual

- Use systemd unit/init hook to take the VT; restore text mode/keyboard on exit/signal; handle VT switch/seat loss gracefully.
- Render 80x25 and 120x40 test cards; test fonts fallback for box drawing/blocks/CJK basics.
- Provide CLI/GUI-agnostic TUI widgets from config/session/kernel. Keep installer screens in this repo using session/CLI primitives; do not duplicate parser/kernel.
- Validate with QEMU BIOS/UEFI + serial (`-nographic`, `console=ttyS0`), virtio-gpu/bochs, low-memory/COW limits, xauto/autoinstall where applicable.
- Avoid unmaintained assumptions (fbterm/kmscon status verify); libdrm/libseat/libxkbcommon via platform/FFI, feature-gated.

## Quality gates

- QEMU BIOS/UEFI boot + serial installer transcript, KMS software TUI golden, VT switch/restore test, fallback when DRM unavailable, installer/recovery security review.

## Boot, console and installer detail

- **Boot chain awareness:** bootloader (GRUB/systemd-boot/Limine/rEFInd/syslinux) -> kernel (`console=tty0|ttyS0,115200|hvc0`, `earlycon`, `quiet`/`loglevel`) -> initramfs (mkinitcpio/dracut/booster; LUKS/resume/fsck/emergency shell) -> switch_root -> systemd-vconsole-setup (keymap/font from `/etc/vconsole.conf`) -> getty/agetty (`--noclear`, autologin only live) -> login/installer. `console=ttyS0` alone does not log in: a `serial-getty@ttyS0`/`console-getty` is required.
- **KMS mechanics:** DRM master + dumb buffer, software blit first, optional EGL/GLES2/GBM later; evdev/libinput + libxkbcommon keymaps + libseat/logind/seatd; PSF/Unifont/built-in 8x16 bitmap, optional FreeType; `VT_*`/`KD*` ioctls, `KDSETMODE`/text-mode restore, VT switch/seat handoff.
- **Installer TUI constraints:** TUI stacks are catalogued in [State of the art](../../00-foundations/05-state-of-the-art.md); Calamares 3.4.x is Qt6 graphical, not a console installer. Beyond the console contract: live COW ~256 MiB default, LUKS/resume/fsck prompts, recovery/emergency shell, keyboard layout before GUI, auth/local-only for any network service.
- **Verification:** QEMU/OVMF BIOS+UEFI, virtio-gpu/bochs/std VGA, serial `-nographic`/`-serial mon:stdio` + `console=ttyS0,115200`, low memory/COW, automated paths (archinstall JSON, Subiquity autoinstall, Kickstart, `xauto=1 + cidata`), golden TUI 80x25/120x40, recovery/emergency shell, VT restore, screen-reader/serial accessibility where feasible.
