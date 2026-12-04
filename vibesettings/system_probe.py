from __future__ import annotations

import shutil
import subprocess
import platform
from pathlib import Path

from .distro import detect_distribution


def command_exists(name: str) -> bool:
    return shutil.which(name) is not None


def read_text(path: str) -> str | None:
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError):
        return None


def run_readonly(args: list[str]) -> str:
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=3, check=False)
        return (result.stdout or result.stderr).strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def get_distribution_info() -> dict[str, str]:
    return detect_distribution()


def collect_system_info() -> dict[str, str | bool]:
    distro = read_text("/etc/os-release") or ""
    pretty = next((line.split("=", 1)[1].strip('"') for line in distro.splitlines()
                   if line.startswith("PRETTY_NAME=")), platform.platform())
    battery = Path("/sys/class/power_supply")
    has_battery = any(p.name.startswith("BAT") for p in battery.glob("*")) if battery.exists() else False
    return {
        "system": pretty,
        "kernel": platform.release(),
        "architecture": platform.machine(),
        "battery": has_battery,
        "network_manager": command_exists("nmcli"),
        "audio": command_exists("wpctl") or command_exists("pactl"),
        "bluetooth": command_exists("bluetoothctl"),
        "brightness": command_exists("brightnessctl"),
        "power_profiles": command_exists("powerprofilesctl"),
        "systemd": command_exists("systemctl"),
    }


def get_battery_status() -> str:
    root = Path("/sys/class/power_supply")
    if not root.exists():
        return "Informações de bateria indisponíveis."
    for item in root.glob("BAT*"):
        capacity = read_text(str(item / "capacity"))
        status = read_text(str(item / "status"))
        if capacity:
            return f"{capacity}% · {status or 'Estado desconhecido'}"
    return "Nenhuma bateria detectada."


def get_tool_status() -> list[tuple[str, str, bool]]:
    names = [
        ("NetworkManager (nmcli)", "nmcli"),
        ("PipeWire (wpctl)", "wpctl"),
        ("PulseAudio (pactl)", "pactl"),
        ("Bluetooth (bluetoothctl)", "bluetoothctl"),
        ("Brilho (brightnessctl)", "brightnessctl"),
        ("Perfis de energia", "powerprofilesctl"),
        ("Modo noturno", "gammastep"),
        ("Gerenciamento ICC", "colormgr"),
        ("Polkit", "pkexec"),
        ("systemd", "systemctl"),
    ]
    return [(label, name, command_exists(name)) for label, name in names]
