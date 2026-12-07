# Changelog

Each release on GitHub is published from its entry here. To release, raise
`__version__` in `nitro_panel.py`, add an entry for it below and push to `main`.

## 0.4.3 - 2026-12-07

- The Quiet tuned profile keeps CPU boost on. The firmware already holds Quiet at about 25 W, so all-core speed, temperature and fan noise stay the same, but single-core speed goes from 4.0 to 4.7 GHz: on an AN16-41 with a Ryzen 9 7940HS, 18% faster in a single-thread test, with fans still at about 1,930 RPM and the CPU at 76 °C under full load. Eco still turns boost off. Run `sudo make install-tuned` again to pick it up.

## 0.4.2 - 2026-12-07

- Works with tuned instead of against it. `sudo make install-tuned` adds one tuned profile per power mode (`nitro-eco` to `nitro-turbo`). With them installed, the panel, the widget, `--mode` and profiles change the mode by switching tuned, so the CPU settings change with it. Before, the mode was written behind tuned's back and the CPU could stay on a performance profile in Balanced mode, holding its clocks up and running hot.
- The background service moves tuned to the right profile after the NitroSense key or a charger change, and runs whenever the tuned profiles are installed.
- Only the Turbo profile asks the CPU for its highest clocks. Performance raises the firmware's power limits and fan curve but lets the CPU clock down when idle.

## 0.4.1 - 2026-11-22

- The Plasma widget calls into the BIOS far less often. Linuwu-Sense answers almost every read with an ACPI WMI call, and the widget used to read everything every 10 seconds, all day: about 50 calls a minute. Now, while the popup is closed, it reads the power mode every 10 seconds and the sensors every 30 seconds, about 14 calls a minute. The keyboard, charge limit and light timeout are read when the popup opens, every 10 seconds while it stays open, and after a change.
- The widget no longer fills the kernel log while the popup is closed. Linuwu-Sense logs two lines for every charge limit read and one for every light timeout read, so the old polling wrote about 26,000 lines a day, and with a small journal limit older entries were pushed out within days.
- `--status live` prints only the power mode and sensors, `--status mode` only the power mode. Plain `--status` is unchanged.

## 0.4.0 - 2026-11-01

- Keyboard light timeout: turn the light off after 30 seconds without typing, or keep it on. A switch in the panel's Keyboard tab and in the Plasma widget, and `--kb-timeout on|off` on the command line.
- `make install` makes the timeout writable for the `linuwu_sense` group, like the power mode. Linuwu-Sense leaves it root-only.
- On Nitro models, "keep it on" needs a Linuwu-Sense fix: the stock driver makes the light go out after 2-3 seconds instead. See the README.

## 0.3.0 - 2026-11-01

- Plasma 6 system tray widget, laid out like Plasma's Power and Battery popup: a five-step power mode slider, profiles, keyboard light, the 80% charge limit and sensors. The tray icon shows the current power mode.
- Command line options: `--status` (JSON), `--mode`, `--profile`, `--kb-brightness`, `--battery-limit` and `--kb-fine`. They run without loading GTK, so they return in about 30 ms.
- Keyboard brightness in NitroSense's steps (off, 25, 50, 75, 100%) or in steps of 1, shared between the panel and the widget.

## 0.2.0 - 2026-11-01

- Sensors on the Power tab: CPU and GPU temperature and fan RPM, read without waking a sleeping NVIDIA GPU.
- Battery health on the Battery tab.
- Profiles tab with Gaming, Quiet and Battery saver to start with.
- Optional background service: apply a profile when the charger is plugged in or out, and show the new power mode when the NitroSense key is pressed.

## 0.1.0 - 2026-11-01

- First release: four-zone keyboard RGB, power modes, fan control, 80% charge limit and USB charging while off, on top of Linuwu-Sense.
