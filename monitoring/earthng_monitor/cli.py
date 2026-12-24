"""Read-only system and BeamNG process monitor.

Writes timestamped CSV samples and a JSON hardware/session summary. It does not
change game settings, inject into BeamNG, or read game memory.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone

import psutil

PROCESS_NAMES = {
    "beamng.drive.x64.exe",
    "beamng.drive.exe",
    "beamng.drive.x64",
    "beamng.drive",
}


def find_game_processes():
    found = []
    for proc in psutil.process_iter(["pid", "name", "memory_info", "num_threads"]):
        try:
            name = (proc.info.get("name") or "").lower()
            if name in PROCESS_NAMES or name.startswith("beamng.drive"):
                found.append(proc)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return found


def gpu_snapshot():
    """Query NVIDIA telemetry when nvidia-smi is installed; otherwise return unavailable."""
    exe = shutil.which("nvidia-smi")
    if not exe:
        return {}
    query = [
        exe,
        "--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw",
        "--format=csv,noheader,nounits",
    ]
    try:
        result = subprocess.run(query, capture_output=True, text=True, timeout=1.5, check=False)
        if result.returncode != 0 or not result.stdout.strip():
            return {}
        rows = []
        for line in result.stdout.splitlines():
            parts = [part.strip() for part in line.split(",")]
            if len(parts) != 6:
                continue
            name, util, used, total, temp, power = parts
            def number(value):
                try:
                    return float(value)
                except (TypeError, ValueError):
                    return None
            rows.append({
                "name": name,
                "utilization_percent": number(util),
                "memory_used_mb": number(used),
                "memory_total_mb": number(total),
                "temperature_c": number(temp),
                "power_w": number(power),
            })
        return {"gpus": rows} if rows else {}
    except (OSError, subprocess.TimeoutExpired):
        return {}


def process_snapshot(proc):
    try:
        with proc.oneshot():
            mem = proc.memory_info()
            try:
                private = getattr(mem, "private", None)
            except Exception:
                private = None
            try:
                io = proc.io_counters()
                read_bytes, write_bytes = io.read_bytes, io.write_bytes
            except (psutil.AccessDenied, AttributeError, OSError):
                read_bytes = write_bytes = None
            return {
                "pid": proc.pid,
                "name": proc.name(),
                "cpu_time_s": sum(proc.cpu_times()[:2]),
                "rss_mb": round(mem.rss / 1048576, 1),
                "private_mb": round(private / 1048576, 1) if private is not None else None,
                "threads": proc.num_threads(),
                "read_mb_total": round(read_bytes / 1048576, 1) if read_bytes is not None else None,
                "write_mb_total": round(write_bytes / 1048576, 1) if write_bytes is not None else None,
            }
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return None


def create_desktop_shortcut():
    if os.name != "nt":
        raise RuntimeError("Создание ярлыка поддерживается только в Windows.")
    python_exe = sys.executable.replace("'", "''")
    home = str(Path.home()).replace("'", "''")
    command = (
        "$desktop=[Environment]::GetFolderPath('Desktop');"
        "$w=New-Object -ComObject WScript.Shell;"
        "$path=Join-Path $desktop 'EarthNG Monitor.lnk';"
        "$s=$w.CreateShortcut($path);"
        f"$s.TargetPath='{python_exe}';"
        "$s.Arguments='-m earthng_monitor';"
        f"$s.WorkingDirectory='{home}';"
        "$s.Description='EarthNG read-only performance monitor';"
        "$s.Save();Write-Output $path"
    )
    result = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", command],
        check=True, capture_output=True, text=True,
    )
    return result.stdout.strip()


def run_monitor(interval: float, duration: float, output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = output_dir / f"earthng_monitor_{stamp}.csv"
    json_path = output_dir / f"earthng_monitor_{stamp}_summary.json"

    psutil.cpu_percent(interval=None)
    previous_process_cpu = {}
    previous_sample_time = time.monotonic()

    hardware = {
        "monitor_version": "0.1.0",
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "platform": platform.platform(),
        "python": sys.version.split()[0],
        "cpu": platform.processor() or None,
        "logical_cpu_count": psutil.cpu_count(),
        "physical_cpu_count": psutil.cpu_count(logical=False),
        "ram_total_gb": round(psutil.virtual_memory().total / (1024 ** 3), 2),
        "disk_root": str(Path.home().anchor or "/"),
        "gpu_initial": gpu_snapshot(),
        "notes": [
            "Read-only process/system monitoring; no game injection or settings changes.",
            "FPS/frame-time is not guessed. Use the existing EarthNG game benchmark for in-game FPS.",
            "GPU telemetry is available only when a compatible nvidia-smi is installed.",
        ],
    }

    columns = [
        "timestamp_utc", "system_cpu_percent", "system_ram_used_mb",
        "system_ram_percent", "disk_free_gb", "beamng_process_count",
        "beamng_cpu_percent_total", "beamng_rss_mb_total",
        "beamng_private_mb_total", "beamng_threads_total",
        "beamng_read_mb_total", "beamng_write_mb_total",
        "gpu_name", "gpu_utilization_percent", "gpu_memory_used_mb",
        "gpu_memory_total_mb", "gpu_temperature_c", "gpu_power_w",
    ]
    started = time.monotonic()
    samples = 0
    print(f"EarthNG Monitor запущен. CSV: {csv_path}")
    print("Остановить: Ctrl+C. Игра может быть запущена до или после старта мониторинга.")
    try:
        with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            while True:
                now = datetime.now(timezone.utc).isoformat()
                vm = psutil.virtual_memory()
                try:
                    disk = psutil.disk_usage(Path.home().anchor or "/")
                    disk_free = round(disk.free / (1024 ** 3), 2)
                except OSError:
                    disk_free = None
                processes = find_game_processes()
                metrics = [item for item in (process_snapshot(p) for p in processes) if item]
                sample_time = time.monotonic()
                elapsed = max(sample_time - previous_sample_time, 0.001)
                process_cpu = 0.0
                current_process_cpu = {}
                for item in metrics:
                    pid = item["pid"]
                    current = item["cpu_time_s"]
                    previous = previous_process_cpu.get(pid)
                    if previous is not None:
                        process_cpu += max(0.0, current - previous) / elapsed * 100.0
                    current_process_cpu[pid] = current
                previous_process_cpu = current_process_cpu
                previous_sample_time = sample_time
                gpu = gpu_snapshot()
                first_gpu = (gpu.get("gpus") or [{}])[0]
                row = {
                    "timestamp_utc": now,
                    "system_cpu_percent": psutil.cpu_percent(interval=None),
                    "system_ram_used_mb": round(vm.used / 1048576, 1),
                    "system_ram_percent": vm.percent,
                    "disk_free_gb": disk_free,
                    "beamng_process_count": len(metrics),
                    "beamng_cpu_percent_total": round(process_cpu, 1),
                    "beamng_rss_mb_total": round(sum(x["rss_mb"] or 0 for x in metrics), 1),
                    "beamng_private_mb_total": round(sum(x["private_mb"] or 0 for x in metrics), 1) if metrics else 0,
                    "beamng_threads_total": sum(x["threads"] or 0 for x in metrics),
                    "beamng_read_mb_total": round(sum(x["read_mb_total"] or 0 for x in metrics), 1),
                    "beamng_write_mb_total": round(sum(x["write_mb_total"] or 0 for x in metrics), 1),
                    "gpu_name": first_gpu.get("name"),
                    "gpu_utilization_percent": first_gpu.get("utilization_percent"),
                    "gpu_memory_used_mb": first_gpu.get("memory_used_mb"),
                    "gpu_memory_total_mb": first_gpu.get("memory_total_mb"),
                    "gpu_temperature_c": first_gpu.get("temperature_c"),
                    "gpu_power_w": first_gpu.get("power_w"),
                }
                writer.writerow(row)
                handle.flush()
                samples += 1
                if samples == 1 or samples % max(1, round(10 / interval)) == 0:
                    print(
                        f"\rCPU {row['system_cpu_percent']}% | RAM {row['system_ram_used_mb']} MB "
                        f"| BeamNG {row['beamng_rss_mb_total']} MB | GPU {row['gpu_utilization_percent']}%",
                        end="", flush=True,
                    )
                if duration > 0 and time.monotonic() - started >= duration:
                    break
                time.sleep(interval)
    except KeyboardInterrupt:
        print("\nМониторинг остановлен пользователем.")

    hardware["finished_utc"] = datetime.now(timezone.utc).isoformat()
    hardware["duration_seconds"] = round(time.monotonic() - started, 1)
    hardware["samples"] = samples
    hardware["csv_file"] = str(csv_path)
    json_path.write_text(json.dumps(hardware, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nГотово. Записей: {samples}")
    print(f"Данные: {csv_path}")
    print(f"Сводка: {json_path}")


def main():
    parser = argparse.ArgumentParser(description="Read-only EarthNG / BeamNG performance monitor")
    parser.add_argument("--interval", type=float, default=1.0, help="Интервал замера в секундах (по умолчанию 1)")
    parser.add_argument("--duration", type=float, default=0, help="Длительность в секундах; 0 = до Ctrl+C")
    parser.add_argument("--output", type=Path, default=Path.home() / "Documents" / "EarthNG-Monitor")
    parser.add_argument("--create-shortcut", action="store_true", help="Создать ярлык на рабочем столе Windows")
    args = parser.parse_args()
    if args.create_shortcut:
        print(f"Ярлык создан: {create_desktop_shortcut()}")
        return
    if args.interval < 0.25:
        parser.error("--interval должен быть не меньше 0.25 секунды")
    run_monitor(args.interval, args.duration, args.output)


if __name__ == "__main__":
    main()
