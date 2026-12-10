#!/usr/bin/env python3
"""Print how long the system has been running."""

import math
import platform
import re
import subprocess
import sys
import time

COMMAND_TIMEOUT_SECONDS = 5


def get_uptime_seconds():
    """Return system uptime in seconds."""
    system = platform.system()

    if system == "Linux":
        with open("/proc/uptime", encoding="utf-8") as uptime_file:
            fields = uptime_file.read().split()
        if not fields:
            raise ValueError("Could not read uptime from /proc/uptime")
        uptime = float(fields[0])

    elif system == "Windows":
        import ctypes

        get_tick_count64 = ctypes.windll.kernel32.GetTickCount64
        get_tick_count64.restype = ctypes.c_ulonglong
        uptime = get_tick_count64() / 1000

    elif system == "Darwin":
        result = subprocess.run(
            ["/usr/sbin/sysctl", "-n", "kern.boottime"],
            check=True,
            capture_output=True,
            text=True,
            timeout=COMMAND_TIMEOUT_SECONDS,
        )
        match = re.search(r"\bsec = (\d+)", result.stdout)
        if not match:
            raise ValueError("Could not parse system boot time")
        uptime = time.time() - int(match.group(1))

    else:
        raise RuntimeError(f"Unsupported operating system: {system}")

    if not math.isfinite(uptime) or uptime < 0:
        raise ValueError("System returned an invalid uptime")
    return uptime


def format_uptime(seconds):
    """Format uptime seconds as a readable duration."""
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


def main():
    try:
        print(f"System uptime: {format_uptime(get_uptime_seconds())}")
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"Error getting system uptime: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
