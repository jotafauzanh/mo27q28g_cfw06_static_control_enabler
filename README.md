# MO27Q28G F06 custom firmware: Static Control unlocked

An unofficial version of Gigabyte's **F06** firmware for the **MO27Q28G** OLED monitor. It unlocks **OLED Care > Settings > Static Control**, so you can turn it off.

Static Control dims the screen when the picture stays still for a while. In the stock F06 firmware the setting is always greyed out and always On. This version changes one byte to remove that lock. Nothing else in the firmware is changed.

**[Download from the Releases page](https://github.com/jotafauzanh/mo27q28g_cfw06_static_control_enabler/releases/latest)**

## What Static Control does

Gigabyte's Static Control behaves much like LG's **ASBL** (Auto Static Brightness Limiter). ASBL is an OLED anti-burn-in feature that gradually dims the screen when it detects a static or low-motion image for too long.

On this Gigabyte monitor, long exposure to a dark image can trigger the dimming too. That can be a problem with content that stays at low brightness for an extended period, such as dark games, films, and dark mode websites or software. It even triggers on me while coding: the picture slowly gets darker while I am still using it.

## Disclaimer: read this first

**You flash this firmware entirely at your own risk. I am not responsible for any problem that comes from flashing or using it on your monitor.** This includes, but is not limited to:

- a bricked monitor that no longer turns on or shows a picture
- OLED burn-in or image retention, which is more likely with Static Control off
- a refused warranty claim or repair
- any other fault, damage or loss

Also know that:

- This project is not made, approved or supported by Gigabyte.
- It was developed with the help of AI: **Claude Opus 5.5** by Anthropic.
- It has been confirmed working on **one monitor: mine**. Yours may behave differently.
- It is **only for the MO27Q28G**. Do not flash it on any other model, including the MO27Q28GR.

If you do not accept these risks, do not flash it.

## Why F06?

I prefer how HDR looks on F06 compared with the newer versions, so that is the version I use and modified.

**I won't be making this change for any other firmware version.** Please don't request F07, F08 or later. If you are on a newer version, flashing this replaces it with F06, and you lose whatever the newer version added.

## How to install

### Before you start

- Download Gigabyte's original F06 firmware from the [MO27Q28G support page](https://www.gigabyte.com/Monitor/MO27Q28G/support) and keep it. It is your way back.
- Connect the monitor to a Windows PC with its **USB cable** as well as the video cable.
- Unplug the USB cables of any other monitors.
- Close games, Gigabyte Control Center and OSD Sidekick, and stop the PC from going to sleep.
- Have a second screen available if you can.

### Flash it

1. Download `MO27Q28G_F06_StaticControl_Unlock.zip` from the [Releases page](https://github.com/jotafauzanh/mo27q28g_cfw06_static_control_enabler/releases/latest).
2. Extract the whole zip to a folder. The `.exe` needs the other files next to it, so do not run it from inside the zip.
3. Run `UpdFW_RTK.exe` and click **YES**.
4. Wait for **Finish.** It took about 9 minutes for me. Do not touch the monitor, the cables or the PC until then.
5. Unplug the monitor's power for 10 seconds, then plug it back in.

**If you see an error,** do not turn the monitor off. Run Gigabyte's original F06 installer straight away.

## How to turn Static Control off

1. Press the monitor's control button to open the main menu.
2. Move the button **left** to open **OLED Care**.
3. Go to **Settings > Static Control** and choose **OFF**.

The default is still On, so you need to turn it off again after a factory reset.

With Static Control off, look after the panel yourself: avoid leaving a still picture on screen, let the screen turn off when idle, and keep running Pixel Clean. Other dimming features, such as APL Stabilize, are separate and still work as before.

## How to go back to stock

1. Set Static Control back to **ON**.
2. Run Gigabyte's original F06 installer, or a newer official version.

## Build it yourself

You can make the same firmware from Gigabyte's official installer instead of trusting my download. You need Python 3. The installer is unpacked, not run.

```sh
pip install -r requirements.txt
python tools/unpack.py path/to/MO27Q28G_F06_20251103.exe F06
python tools/patch.py F06          # writes build/F06_unlocked/
```

`patch.py` refuses any file that is not the known stock image. Check `F06.bin` against these SHA-256 values:

| File | SHA-256 |
|---|---|
| Stock `F06.bin` | `8ecc5a1e41f018de3d9847201aad7acd1b059f33a6d9956e9bcc51a5a13e1250` |
| Unlocked `F06.bin` | `2556b34eb9edf4e580b4854fce253640d32d214dc8359220041625f252166e2d` |

The change is at offset `0x29A98`: `01` becomes `00`.

## Technical details

[docs/FINDINGS.md](docs/FINDINGS.md) explains how the lock works and what was tested on hardware, simulated or only read in the code. It also has notes on F08, which are for research only: no F08 release is planned.

<details>
<summary>Research tools and tests</summary>

```sh
python tools/unpack.py path/to/MO27Q28G_F08.exe F08      # optional
python -m pytest -q                # 27 tests; skipped if firmware is missing
python tools/build_listing.py      # writes listing/, needed by func.py and switches.py
```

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

</details>

## License

The tools and notes in this repository are under the [MIT license](LICENSE). It does not cover Gigabyte's firmware or updater files, which belong to their owners.
