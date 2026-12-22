# Handover for Claude Code

Read `README.md`, then `docs/FINDINGS.md`. This work started in a Claude chat (17-22 Dec 2026).

## Current state

- Owner has an MO27Q28G on F06 and prefers its picture to other versions.
- Symptom: the screen dims by itself in Path of Exile 2. Owner reports it in HDR only. Uses HDR Vivid with APL Stabilize High.
- Owner flashed the patched F06 and said "it works i can confirm" (22 Dec 2026). No details were given. Ask which of these were seen: menu unlocked, dimming gone in HDR Vivid, setting kept after a power cycle.
- `patch.py F06` rebuilds that `F06.bin` exactly: SHA-256 `2556b34eb9edf4e580b4854fce253640d32d214dc8359220041625f252166e2d`.
- 27 tests passed with both firmware images present.

## First task: put this in git

1. `git init`, then check `git status --ignored`. `firmware/`, `build/` and `listing/` must stay ignored.
2. Commit. Ask the owner for the remote and whether it is private or public before you push.
3. No license is chosen. Ask the owner.

## Rules

- Never commit Gigabyte binaries, patched images or disassembly listings. Commit tools and offsets only.
- Never run the `.exe` or `.dll` files. Never flash the monitor. The owner does that.
- Keep the stock hash check in `patch.py`. Do not patch an unknown image.
- Keep "read in code", "simulated" and "tested on hardware" separate. Only the F06 patch is in the third group (one owner report, one unit).

## Open work, in order

1. Record the owner's result in detail: Static Control On against Off, with a still grey image for 5 minutes, in SDR and in HDR Vivid.
2. Find which joystick direction is key code `0x20` (see FINDINGS, factory menu). This could let other owners avoid flashing.
3. Only if some dimming remains: try APL Stabilize Middle, then Low, in HDR Vivid.
4. Check F05 and F07 for the same lock.
5. Simulate the rest of the F08 menu path before removing `--experimental`.

## Traps

- F06 and F08 have different layouts. F06 offsets do not work in F08.
- The saved bank number is at internal RAM `0x4F` in F06 and `0x2F` in F08. The emulator sets both. Missing this gave a false "unlocked" result once.
- F08 item IDs are F06 IDs plus 1 in OLED Care (Static Control is `0xA9` in F06, `0xAA` in F08).
- `mcu8051.py` and the listing tools support F06 only. Common code ends at `0x5FCD` in F06 and `0x60DA` in F08.
- The listing is incomplete: code reached by jump tables can be missing. "No callers" does not mean unused. Use `thunks.py` or `show.py`.
