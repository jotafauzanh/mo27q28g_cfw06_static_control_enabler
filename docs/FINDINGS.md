# Findings

Evidence levels: **S** = real firmware code run in the emulator with hardware stubbed. **R** = read in disassembly. **U** = unknown. **H** = reported on hardware by the owner. Only the F06 patch has H.

Addresses are `bank:address` (hex address, decimal bank). File offset = bank x 0x10000 + address.

## Image

- Installer: 7-Zip self-extracting archive. Holds the image, a .NET updater and Realtek flash libraries.
- Image: 1,769,472 bytes, not encrypted. 8051 code, 24 banks of 64 KiB, Realtek scaler. (R)
- F06 common code: `0x0000-0x5FCC`. Bank switch entries: `0x011F + 0x13 * bank`. (R)
- The updater files are byte-identical in F06 and F08.
- The updater compares a CRC of the file with the written data. No signature check was found. (R) The monitor accepted the changed F06 image. (H)

| File | SHA-256 |
|---|---|
| F06 installer | `6002bd40f95985f8dd5256f16c7df847894f2051d1754f9879da5cb39f97b57b` |
| F06.bin | `8ecc5a1e41f018de3d9847201aad7acd1b059f33a6d9956e9bcc51a5a13e1250` |
| F08 installer | `ff084b11bb2213482180dbf0828771136dc9dc080604a2444506405a39456b99` |
| F08.bin | `1d874aeb52e517c4a1ad93080de82c3a60bf6654a9ad7792b750e3939e1972cb` |

## Static Control lock

| | F06 | F08 |
|---|---|---|
| Item ID | `0xA9` | `0xAA` |
| Lock function | `02:95AA` | `02:990D` |
| Always-locked return | `02:9A97` | `02:9E0E` |
| Patch offset (`01` to `00`) | `0x29A98` | `0x29E0F` |
| Result | H: works, one owner report. S: unlocked, other items unchanged | S: unlocked. Rest of menu path not simulated |
| Default settings byte | `0x77` (On) | `0x77` (On) |

## F06 setting path

- OLED Care byte: XDATA `0xD629`. Bit 0 = Static Control. (S)
- Menu setter: `13:D4FE` > `17:FA46` > `18:FCDC` > `12:FBB5`.
- Panel I2C: write `12:FCD1`, read `12:FE17`.
- Off clears bit 6 of panel register `0x0001`. On sets it. Same in SDR and HDR. (S)
- No HDR-specific override was found. (R)
- With Static Control On, `23:684D` also polls panel status through `12:F995` (register `0x005C`). (R)
- The dimming logic itself is not in this image. It is probably in the LG panel controller. (U)

Other OLED Care items (F06): `0xAA` Pixel Shift, `0xAB` APL Stabilize, `0xAC` Sub-Logo Dim, `0xAD` Corner Dim, `0xAE` Brightness Control, `0xAF` Tone Control.

## Factory menu: TPC switch, no flashing

- XDATA `0xD83C` bit 4 is a master switch. If it is 0, `18:FCDC` sends Off to the panel even when Static Control is On. (S)
- The hidden factory menu has an item labelled `TPC` (`10:939E`). Handlers `10:F980` and `10:F994` change this bit, save it and update the panel. (S)
- TPC Off is still sent at the next power-on. (S)
- F08 has the same label at `11:9E0D`. The F08 handler was not checked.

Opening it, as far as known:

1. Power state must be 0, probably monitor off but still plugged in. (R)
2. Press the button with key code `0x20`. This sets `0xD810` bits 0 and 1 (factory mode). (S, `23:82CA`)
3. With the monitor on, key index 0 then opens the factory menu instead of the normal one (`22:EB87`). Key index 0 is probably the joystick press. (R)

**U:** which physical direction is `0x20`. It is key index 3. Indexes 1 to 4 look like the four joystick directions.

A reset routine at `17:AB1E` clears factory mode. Its effect on TPC was not simulated.

**Warning:** the same menu has burn-in mode, panel time reset and panel link settings. Change only TPC. Write down the old value first.

## APL Stabilize

- Level selector: `20:F974`. In HDR Peak it always returns High. Other HDR modes use their own saved level. (R)
- High sets bit 3 of panel register `0x000B`. Low and Middle leave it clear. The meaning is unknown. (S)
- Low writes a flat limit table. Middle and High use the panel's own curve. (R)
- HDR mode numbers: 0 HDR, 1 Game, 2 Movie, 3 Vivid, 4 Peak. Names were inferred from the default values.
- F06 allows APL changes in HDR Vivid. F06 locks it in mode 0. F08 locks it in Peak. (S)

## Ruled out or weak

- Updating to F08: same lock.
- Factory reset: the default is On.
- Static Control should need a still image. Gigabyte's general OLED article says more than 2 minutes: https://www.aorus.com/blog/detail?i=1233. Dimming within seconds or during movement points to APL instead.
