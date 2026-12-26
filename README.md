# StickTuner

**Joystick drift detection, calibration and virtual axis correction for Windows 11, with optional vJoy and HidHide integration.**

English | [Español — guía completa](README.es.md)

StickTuner is a local desktop utility designed for dual Thrustmaster T.16000M joysticks (HOSAS). It helps identify unwanted center offset and jitter, recommend deadzones, and optionally feed corrected axes, buttons and POV hats to two virtual vJoy devices.

## Features

- Real-time physical axis position and history, CSV export and automatic drift/jitter diagnostics.
- Per-axis center correction, deadzone, gain, response curve and inversion.
- Optional vJoy 1 and 2 output, with a preview mode that does not acquire virtual devices.
- JSON profiles, last-session restoration and conservative physical device matching.
- Optional Windows login startup, opt-in automatic virtual output and system tray operation.
- Simulation mode for inspection without physical joysticks.
- English and Spanish interface (v2.2.0), with a persistent language selector.
- Compatible with the optional HidHide device filter to prevent duplicate physical/virtual input in games.

**v2.2.0** (candidate) adds localization and game-neutral guidance. The stable **v2.1.0** release preserves the HOSAS Monitor v2.1 calibration and correction engine under a new name. The maintainer confirmed Windows operation with the dual T.16000M setup. Other hardware and driver combinations may need manual adjustment.

## Quick start

1. Download the [latest release](https://github.com/almiares/sticktuner/releases) or clone this repository.
2. To run from source, install Python **3.12 x64** on Windows, run `instalar.bat`, then `iniciar.bat`.
3. For a standalone Windows application, run `generar_exe.bat`. Keep the entire `dist\StickTuner` directory and run `StickTuner.exe` inside it. The executable is unsigned.
4. For a demo without hardware, run `iniciar_demo.bat`.
5. Connect both joysticks and check their left/right assignments and individual axes.

Monitoring requires no virtual joystick driver. To use corrected outputs, install a compatible vJoy driver separately and configure device IDs 1 and 2 with X, Y, Rz and Slider, 16 buttons and one continuous POV. See the [Spanish setup guide](README.es.md) for details.

### Optional HidHide setup
HidHide is a separate Windows driver/configuration utility, not bundled with StickTuner. It can prevent games or mapping utilities from reading both a physical and virtual joystick at once.

1. In HidHide Configuration Client → **Applications**, add the exact `StickTuner.exe` path (or the Python executable used to run the source).
2. In **Devices**, select only the physical joysticks to hide; keep vJoy devices visible. Enable device hiding.
3. Restart affected applications when needed, confirm StickTuner can read both physical joysticks, and verify the virtual devices in `joy.cpl`.
4. Bind your game/simulator or input mapping utility to vJoy 1 and 2. Remove duplicate physical bindings only after backing up your profiles.

Do not run HOSAS Monitor and StickTuner simultaneously. Do not hide or allowlist unrelated devices or applications indiscriminately.

### Language
Open **Startup & tray → Language / Idioma**. Select Español or English, then use **Exit completely** from the tray and reopen the app. Language is stored separately; axis profiles, device mapping and CSV schema are unchanged. Changing language does not automatically stop virtual output or restart the app. Standard system/driver messages may follow Windows or the installed Qt translations.

## Migrating from HOSAS Monitor

Save a JSON backup, disable the old application's Windows startup, and exit it fully from the system tray. A first normal launch of StickTuner imports a valid previous v2.1 session if its own settings do not yet exist; the files in the original folder are unchanged. For earlier releases, manually import the JSON profile. Check physical left/right assignments before activating output. Windows startup and automatic virtual output must be re-enabled explicitly.

Settings are stored locally under `%LOCALAPPDATA%\StickTuner`.

## Development

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe main.py --demo
```

The Windows build workflow checks unit tests, simulated UI tests and startup of the packaged executable. Real hardware/vJoy/HidHide behavior must still be tested on Windows.

## Privacy and safety

StickTuner runs locally; it has no account requirement or telemetry. It does not modify physical joystick firmware or game profiles. Optional virtual output writes to vJoy, and optional Windows startup registers a per-user Run entry. Check the corrected output before gameplay and fully exit to release virtual devices. It cannot repair physically damaged sensors.

## License

The StickTuner source code is provided under the [MIT License](LICENSE). Dependencies, Qt/PySide6, and external drivers are separately licensed by their respective owners. StickTuner is independent of Thrustmaster, games, mapping utilities, vJoy and HidHide.

[Detailed Spanish documentation](README.es.md) · [Changelog](CHANGELOG.md) · [Issues](https://github.com/almiares/sticktuner/issues)
