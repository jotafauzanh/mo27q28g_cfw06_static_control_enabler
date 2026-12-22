# MO27Q28G firmware research

Static analysis of the Gigabyte MO27Q28G monitor firmware (F06 and F08). Goal: find why OLED Care > **Static Control** is greyed out, and how to turn it off.

> **Unofficial.** The patched F06 is reported working by one owner on one MO27Q28G (22 Dec 2026). The F08 patch and the TPC switch are not tested on hardware. Flashing changed firmware can make the monitor unusable and can affect the warranty. Turning off Static Control raises burn-in risk. MO27Q28G only, not MO27Q28GR.

## Result

- Static Control is always greyed out in F06 and F08. Its factory default is On.
- Changing one byte removes the lock.
- Stock F06 also has a hidden factory menu with a **TPC** switch that sends the same "off" command to the panel. This needs no flashing. The button sequence is only partly known.
- The owner confirmed that the patched F06 works. Whether the dimming stopped in every case (SDR, HDR Vivid) is not recorded yet.

Details: [docs/FINDINGS.md](docs/FINDINGS.md)

## Setup

No Gigabyte files are included. Download the official installers yourself. They are unpacked, not run.

```sh
pip install -r requirements.txt
python tools/unpack.py path/to/MO27Q28G_F06_20251103.exe F06
python tools/unpack.py path/to/MO27Q28G_F08.exe F08      # optional
python -m pytest -q                # 27 tests; skipped if firmware is missing
python tools/build_listing.py      # writes listing/, needed by func.py and switches.py
python tools/patch.py F06          # writes build/F06_unlocked/
```

## Tools

| File | Use |
|---|---|
| `unpack.py` | Extract an installer without running it |
| `patch.py` | Check the stock hash, change one byte, write a copy |
| `mcu8051.py` | 8051 disassembler and F06 bank model |
| `build_listing.py` | Disassemble all F06 banks |
| `show.py`, `func.py` | Print a range or a whole function |
| `thunks.py`, `switches.py` | Find cross-bank callers and switch tables |
| `osd_strings.py`, `factory_labels.py` | Decode menu text |
| `emu.py` | 8051 emulator used by the tests |
| `pe_disasm.py`, `dotnet_il.py` | Inspect the Windows updater |

## License

[MIT](LICENSE), for the tools and notes in this repository only. Gigabyte firmware is not included or covered.
