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

**v2.2.0** adds localization and game-neutral guidance. Windows operation was confirmed with dual T.16000M joysticks. Other hardware and driver combinations may need manual adjustment.

## Quick start

1. Download `StickTuner-Windows-x64.zip` from the [latest release](https://github.com/almiares/sticktuner/releases/latest).
2. Extract the complete ZIP, keep the `StickTuner` folder intact and run `StickTuner.exe`. No Python installation is required. The executable is unsigned.
3. Connect both joysticks and check their left/right assignments and individual axes. Use simulation mode to explore without hardware.
4. Alternatively, clone the source, install Python 3.12 x64, run `instalar.bat` then `iniciar.bat`. Run `generar_exe.bat` to build locally.

Monitoring requires no virtual joystick driver. To use corrected outputs, install a compatible vJoy driver separately and configure device IDs 1 and 2 with X, Y, Rz and Slider, 16 buttons and one continuous POV. See the [Spanish setup guide](README.es.md) for details.

### Optional HidHide setup
HidHide is a separate Windows driver/configuration utility, not bundled with StickTuner. It can prevent games or mapping utilities from reading both a physical and virtual joystick at once.

1. In HidHide Configuration Client → **Applications**, add the exact `StickTuner.exe` path (or the Python executable used to run the source).
2. In **Devices**, select only the physical joysticks to hide; keep vJoy devices visible. Enable device hiding.
3. Restart affected applications when needed, confirm StickTuner can read both physical joysticks, and verify the virtual devices in `joy.cpl`.
4. Bind your game/simulator or input mapping utility to vJoy 1 and 2. Remove duplicate physical bindings only after backing up your profiles.

Do not hide or allowlist unrelated devices or applications indiscriminately.

### Language
Open **Startup & tray → Language / Idioma**. Select Español or English, then use **Exit completely** from the tray and reopen the app. Language is stored separately; axis profiles, device mapping and CSV schema are unchanged. Changing language does not automatically stop virtual output or restart the app. Standard system/driver messages may follow Windows or the installed Qt translations.

## Updating StickTuner

Save a JSON profile backup and exit completely from the system tray. Replace the entire application folder with the new extracted folder, preferably at the same path. Existing StickTuner preferences and session are retained. If the executable path changes, update the HidHide allowlist and save startup preferences again. Check physical left/right assignments and virtual output before playing.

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
