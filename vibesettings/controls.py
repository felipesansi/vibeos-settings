from __future__ import annotations
import shutil
import subprocess
from typing import Sequence

ALLOWED = {
    "brightness_up": ["brightnessctl", "set", "5%+"],
    "brightness_down": ["brightnessctl", "set", "5%-"],
    "volume_up": ["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", "5%+"],
    "volume_down": ["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", "5%-"],
    "volume_mute": ["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "toggle"],
    "wifi_on": ["nmcli", "radio", "wifi", "on"],
    "wifi_off": ["nmcli", "radio", "wifi", "off"],
    "bluetooth_on": ["bluetoothctl", "power", "on"],
    "bluetooth_off": ["bluetoothctl", "power", "off"],
}
POWER_PROFILES = {"power-saver", "balanced", "performance"}

def available(name: str) -> bool:
    return shutil.which(name) is not None

def execute(args: Sequence[str]) -> tuple[bool, str]:
    if not args or not available(args[0]):
        return False, f"Comando não instalado: {args[0] if args else 'vazio'}"
    try:
        result = subprocess.run(list(args), capture_output=True, text=True, timeout=8, check=False)
    except subprocess.TimeoutExpired:
        return False, "O sistema demorou demais para responder."
    except OSError as exc:
        return False, str(exc)
    message = (result.stderr or result.stdout).strip()
    if result.returncode:
        return False, message or f"Comando terminou com código {result.returncode}."
    return True, message or "Configuração aplicada."

def perform(action: str) -> tuple[bool, str]:
    args = ALLOWED.get(action)
    return execute(args) if args else (False, "Ação não permitida.")

def set_power_profile(profile: str) -> tuple[bool, str]:
    if profile not in POWER_PROFILES:
        return False, "Perfil inválido."
    return execute(["powerprofilesctl", "set", profile])

def read_status(command: Sequence[str]) -> str:
    ok, message = execute(command)
    return message if ok else f"Indisponível: {message}"

def wifi_status() -> str:
    return read_status(["nmcli", "-t", "-f", "WIFI", "radio"]) if available("nmcli") else "NetworkManager não instalado"

def bluetooth_status() -> str:
    return read_status(["bluetoothctl", "show"]) if available("bluetoothctl") else "Bluetooth não instalado"

def audio_status() -> str:
    return read_status(["wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@"]) if available("wpctl") else "PipeWire wpctl não instalado"

def brightness_status() -> str:
    return read_status(["brightnessctl", "-m"]) if available("brightnessctl") else "brightnessctl não instalado"
