# Security model — defaults, capabilities and gates

All terminal output is attacker-controlled input. Corvnox treats every protocol side effect as a policy decision with quotas, explicit capability and audit. This applies to the kernel parser, adapters, plugins, IPC, agents and the console/installer tier.

## Secure defaults

| Surface | Default | Controls |
|---|---|---|
| OSC 52 clipboard read | deny or confirm always | per-session/per-host; never silent remote read |
| OSC 52 write | confirm or explicit allow | size cap, indicator |
| OSC 5522 typed clipboard | confirm per MIME; text-only default | typed clipboard opt-in |
| OSC 8 links | modifier+click/explicit; scheme allowlist; confirm file/custom | show URI, sanitize label, no auto-open |
| Kitty file media `t=f/t=t/s`, iTerm2 `inline=0` | terminal temp dir only + confirm; shm off | direct transmission preferred; symlink/.. canonicalization |
| Images/media quotas | on: bytes, dimensions/pixels, count, frames, decode memory/time, duration | reject before allocation; error responses; per-protocol off switch |
| DECRQCRA / screen scraping | off | opt-in diagnostics only |
| Dynamic color queries | allowed with rate limit; config disable | theme detection; no secrets |
| Notifications | rate-limited; quiet mode; source label | no spoofed system UI |
| Titles/OSC 1337 profile | sanitized, capped, opt-out | no profile changes without policy |
| Paste protection | on for multiline/control/large; CR/LF/ESC-aware | Ghostty 1.4 CR-bypass class |
| DnD | quoted paths only; no auto-exec/open; remote path consent | caps files/size |
| Plugins | none installed; sandboxed WASM/out-of-process + grants | no ambient FS/net/process |
| Media network | off | local file consent; sandboxed decoders |
| IPC/control socket | local only, 0600 + peer UID, per-client capabilities | no TCP default; read-only/own-pane |
| Agents/MCP | read-only default; own pane/tab; explicit grants | screen text untrusted, audit, labels |
| Persistence | off or encrypted/0600; no clipboard | warn restore, cleanup |

## Threat classes and mandatory mitigations

1. **Escape injection:** sanitize titles, labels, notifications, filenames (C0/C1, bidi, zero-width, length); no eval; no auto-open/download; cap responses/rate-limit; DECRQCRA off.
2. **Paste/clipboard:** paste protection regardless of bracketed paste; exact `CSI 200~`/`201~` markers; huge paste caps; typed clipboard MIME scopes; never expose clipboard via queries.
3. **Links:** scheme allowlist/confirm file/custom; destination shown; control/bidi stripped; URL handlers receive no secrets; Ghostty-style cmd-click advisories tested.
4. **Graphics/media:** quotas before allocation; temp-dir-only file media; no shm unless enabled; PNG/zlib/sixel/frame bombs; decode off-thread (out-of-process for FFmpeg); filename sanitize; hostile fixtures/fuzz.
5. **Shell integration:** percent-encode/escape cwd/title/command/host; adversarial dir names (ESC/BEL/ST/newlines/bidi/Unicode) tested in bash/zsh/fish/nushell/pwsh.
6. **PTY/console/installer:** emulator without controlling tty; CLOEXEC/close_range; env hygiene; no TIOCSTI reliance; serial getty/auth hardened; autologin only live/trusted; installer secrets not logged; no unauthenticated network services; termios/modes restore.
7. **Plugins:** WIT capability broker; validation in every host function (paths/URLs/MIME/commands); fuel/time/memory limits; crash quarantine; no permission expansion on update; signing/lockfile; host-rendered UI with provenance; no native third-party ABI.
8. **IPC/agents:** peer UID + token; per-client capabilities; read-only/own-pane scoping; request size/timeouts/backpressure; audit; no TCP default; TLS/token/origin if remote; MCP tools minimal/annotated/confirmed; screen content untrusted; no auto exfiltration.
9. **Persistence/supply chain:** encrypted/0600 state; no clipboard; cargo-audit/deny; license allowlist; SBOM; signed/reproducible releases; pinned actions; advisory response and backports.

## Architecture controls

- **Capability broker** in `corvnox-extensions`/`corvnox-ipc`: every plugin/client host function checks capability; scopes (own pane/tab/all) are tokens, not advisory flags.
- **Quota objects** in kernel/graphics/media: passed explicitly, tested; limits visible in config and error messages.
- **Policy events (enforcement seam):** kernel emits `ClipboardRequest`, `LinkOpenRequest`, `NotificationRequest`, `ImageFileRequest`, `PasteRequest`; the session/host confirms/denies and logs; no direct side effects from parser; tests assert denial by default, confirmation flows, audit entries and no secret/payload leakage in logs.
- **Audit log:** policy decisions (grant/deny, client connect/commands, plugin permission changes, file/media opens) without secrets/payloads.
- **Fuzzing** is part of every release: parser/UTF-8/OSC/DCS/APC, sixel/kitty/iTerm2, config/theme imports, IPC, plugin host functions, shell integration, media containers.

## Release gate

Run the security checklist before every release: defaults verified in config/tests; hostile fixtures pass; every new protocol/host function reviewed; advisories for pinned versions checked; release notes have a security section; known deviations documented. Regression-test the advisory classes below and verify current advisories for every pinned dependency.

## 2026 advisory evidence to regression-test

- **Ghostty 1.4.0** security section (verify current advisories): `GHSA-mhff-mv4q-fp63` malicious Kitty graphics could crash/hang, force huge allocations, or in limited cases read/delete files outside allowed temp dirs; `GHSA-4hwh-wx3w-3fqg` paste protection missed CR as line ending; `GHSA-2r63-vmw6-3m3c` crafted directory name made zsh integration emit arbitrary escapes (OSC 52); `GHSA-cw69-wm67-5pv8` cmd-click crafted OSC 8 could open unsafe local files/custom schemes; `GHSA-hcr9-7hcr-mjm8`/`GHSA-hp9c-qp4q-cpw3` malicious tmux control-mode output crashed Ghostty; `GHSA-w9q4-5jvv-mcv4` scrollback corruption with styled/hyperlinked cursor.
- **Windows Terminal 1.25/1.26** fixed Sixel-/VT-related security issues; **Zellij 0.46.2** fixed bracketed-paste sanitization, XTSAVE/XTRESTORE handling and plugin permission-cache atomic writes; **Alacritty 0.18-dev** fixed unbounded Kitty keyboard stack and unbounded per-cell memory for zero-width cells; **WezTerm** disables DECRQCRA by default against silent screen scraping.
- Regression tests must cover: paste with CR/LF/CRLF/ESC with bracketed paste off; craft OSC 8 labels/URIs; hostile Kitty file/temp/shm paths; zsh/bash integration with adversarial directory names; tmux control-mode malformed/huge streams; XTSAVE/XTRESTORE; kitty keyboard stack flood; zero-width/wide-cell search/erase; OSC 5522 typed clipboard; iTerm2 `inline=0` downloads; DECRQCRA off; giant Sixel/PNG/zlib/frame floods.
