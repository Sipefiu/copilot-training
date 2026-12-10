#!/usr/bin/env python3
"""Print how long the system has been running."""

import platform
import subprocess
import time


def get_uptime_seconds():
    system = platform.system()

    if system == "Linux":
        with open("/proc/uptime", encoding="utf-8") as uptime_file:
            return float(uptime_file.read().split()[0])

    if system == "Windows":
        import ctypes

        get_tick_count64 = ctypes.windll.kernel32.GetTickCount64
        get_tick_count64.restype = ctypes.c_ulonglong
        return get_tick_count64() / 1000

    if system == "Darwin":
        result = subprocess.run(
            ["sysctl", "-n", "kern.boottime"],
            check=True,
            capture_output=True,
            text=True,
        )
        boot_time = int(result.stdout.split("sec = ")[1].split(",")[0])
        return time.time() - boot_time

    raise RuntimeError(f"Unsupported operating system: {system}")


def format_uptime(seconds):
    days, remainder = divmod(int(seconds), 24 * 60 * 60)
    hours, remainder = divmod(remainder, 60 * 60)
    minutes, seconds = divmod(remainder, 60)

    parts = []
    if days:
        parts.append(f"{days} day{'s' if days != 1 else ''}")
    if hours:
        parts.append(f"{hours} hour{'s' if hours != 1 else ''}")
    if minutes:
        parts.append(f"{minutes} minute{'s' if minutes != 1 else ''}")
    parts.append(f"{seconds} second{'s' if seconds != 1 else ''}")
    return ", ".join(parts)


if __name__ == "__main__":
    print(f"System uptime: {format_uptime(get_uptime_seconds())}")
