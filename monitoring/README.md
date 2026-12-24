# EarthNG Monitor

Read-only diagnostic utility for Windows + BeamNG.drive. It samples system CPU/RAM/disk, BeamNG process CPU/RAM/threads/I/O, and NVIDIA GPU telemetry when `nvidia-smi` is available. It also optionally discovers or accepts a BeamNG `beamng.log` path and samples recent error/warning counts plus the last level-load duration. By default it scans the Steam install's `mods` directory at `C:\\Program Files (x86)\\Steam\\steamapps\\common\\BeamNG.drive\\mods` every 30 seconds, recording total size, file/ZIP counts, and the five largest ZIP archives. It writes CSV samples and a JSON session summary to `%USERPROFILE%\Documents\EarthNG-Monitor`.

It does **not** inject into the game, change graphics/quality settings, or claim FPS values it cannot measure. Use the repository's existing `earthng/game_bench.py` benchmark for in-game FPS and frame-time measurements; combine its output with the monitor CSV.

## Install / update from this fork

Run in PowerShell:

```powershell
py -m pip install --upgrade "earthng-monitor @ git+https://github.com/fakticfaktovic-commits/earthng.git@work/earthng-monitoring#subdirectory=monitoring"
```

## Create desktop shortcut

```powershell
earthng-monitor --create-shortcut
```

This creates **EarthNG Monitor.lnk** on the Windows desktop. Double-click it to start continuous monitoring; close with Ctrl+C.

## Run manually

```powershell
earthng-monitor
earthng-monitor --duration 300
earthng-monitor --interval 0.5
earthng-monitor --log "C:\\Users\\YOU\\Documents\\BeamNG.drive\\0.37\\beamng.log"
earthng-monitor --mods-dir "C:\\Program Files (x86)\\Steam\\steamapps\\common\\BeamNG.drive\\mods"
earthng-monitor --inventory-interval 60
```

The first command runs until Ctrl+C; the second records five minutes.

## What to send back

After a repeatable test, stop the monitor and send:
- the CSV file;
- the matching `*_summary.json`;
- the EarthNG game benchmark output / BeamNG log for the same run.

For a useful baseline: start monitoring, launch BeamNG, load the same EarthNG location, wait for streaming to settle, drive the same route for 2–3 minutes, then stop monitoring. Repeat with the same game settings after each optimization.

GPU fields may be empty on AMD/Intel systems or when NVIDIA's `nvidia-smi` is unavailable. FPS is intentionally not fabricated; frame-time instrumentation will be added only through a supported BeamNG telemetry source.
