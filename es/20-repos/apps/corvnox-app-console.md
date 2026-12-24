# corvnox-app-console

**Capa:** Host de consola básica / instalador / recuperación · **Depende de:** types, kernel, render (software), session/ipc, config · **Usado por:** live ISOs, instaladores, servidores, recuperación.

**Layout de código:** [RFMT](../../40-standards/05-code-structure.md).

## Árbol estructural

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

## Qué va en cada parte

- KMS/DRM dumb-buffer + renderer software (GLES más adelante), evdev/libinput + libxkbcommon + manejo de seat libseat/logind, fuentes bitmap/PSF/Unifont incorporadas (+ FreeType opcional), handoff/restauro de VT, host de consola serial, modos TUI de instalador/recuperación.

## Contratos y fronteras

- Sin compositor/GPU/fontconfig daemon/sesión DBus/red; cadena de fallback KMS/DRM -> fbcon -> serial; sin ladrillos.
- El renderer software y la TUI golden deben coincidir con el contrato del core; sin chrome de ventana de escritorio; root solo para DRM/evdev, soltar privilegios tras setup si se puede.
- El modo serial es tipo termios/PTY y seguro en 80x25; sin asumir box-drawing UTF-8; layout de teclado/fuente se eligen en consola.
- El instalador corre como root: sin secretos en logs, sin servicios de red sin auth, autologin solo live/confiable.

## Manual de construcción

- Usar unidad systemd/hook de init para tomar la VT; restaurar modo texto/teclado al salir/señal; manejar VT switch/pérdida de seat con gracia.
- Renderizar tarjetas de prueba 80x25 y 120x40; probar fallback de fuentes para cajas/bloques/CJK básico.
- Proveer widgets TUI agnósticos de CLI/GUI desde config/session/kernel. Mantener pantallas de instalador en este repo usando primitivas de session/CLI; no duplicar parser/kernel.
- Validar con QEMU BIOS/UEFI + serial (`-nographic`, `console=ttyS0`), virtio-gpu/bochs, límites de memoria/COW, xauto/autoinstall cuando aplique.
- Evitar suposiciones sobre proyectos sin mantenimiento (verificar estado de fbterm/kmscon); libdrm/libseat/libxkbcommon vía platform/FFI con feature-gate.

## Puertas de calidad

- Transcripción instalador serial + boot QEMU BIOS/UEFI, KMS TUI software golden, test VT switch/restore, fallback sin DRM, revisión de seguridad de instalador/recuperación.

## Detalle de arranque, consola e instaladores

- **Conocimiento de la cadena de boot:** bootloader (GRUB/systemd-boot/Limine/rEFInd/syslinux) -> kernel (`console=tty0|ttyS0,115200|hvc0`, `earlycon`, `quiet`/`loglevel`) -> initramfs (mkinitcpio/dracut/booster; LUKS/resume/fsck/shell de emergencia) -> switch_root -> systemd-vconsole-setup (keymap/fuente de `/etc/vconsole.conf`) -> getty/agetty (`--noclear`, autologin solo live) -> login/instalador. `console=ttyS0` solo no da login: hace falta `serial-getty@ttyS0`/`console-getty`.
- **Mecánica KMS:** DRM master + dumb buffer, blit software primero, EGL/GLES2/GBM opcional después; evdev/libinput + keymaps libxkbcommon + libseat/logind/seatd; PSF/Unifont/bitmap 8x16 incorporado, FreeType opcional; ioctls `VT_*`/`KD*`, `KDSETMODE`/restauro de modo texto, VT switch/seat handoff.
- **Restricciones TUI de instaladores:** los stacks TUI están catalogados en [Estado del arte](../../00-foundations/05-state-of-the-art.md); Calamares 3.4.x es Qt6 gráfico, no instalador de consola. Fuera del contrato de consola: COW live ~256 MiB default, prompts LUKS/resume/fsck, shell de recuperación/emergencia, layout de teclado antes de GUI, auth/solo-local para cualquier servicio de red.
- **Verificación:** QEMU/OVMF BIOS+UEFI, virtio-gpu/bochs/std VGA, serial `-nographic`/`-serial mon:stdio` + `console=ttyS0,115200`, poca memoria/COW, caminos automatizados (archinstall JSON, Subiquity autoinstall, Kickstart, `xauto=1 + cidata`), TUI golden 80x25/120x40, shell de recuperación/emergencia, restauro de VT, accesibilidad por lector/serial donde sea posible.
