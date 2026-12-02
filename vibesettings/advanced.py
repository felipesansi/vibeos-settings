from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

def run(args: list[str], timeout: int = 8) -> tuple[bool, str]:
    if not args or not shutil.which(args[0]):
        return False, f"Ferramenta não instalada: {args[0] if args else 'comando vazio'}"
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)
    output = (result.stdout or result.stderr).strip()
    return result.returncode == 0, output or ("Concluído." if result.returncode == 0 else "Falha ao executar a operação.")

def audio_devices() -> dict[str, list[tuple[str, str, bool]]]:
    ok, output = run(["wpctl", "status", "-n"])
    result: dict[str, list[tuple[str, str, bool]]] = {"sinks": [], "sources": []}
    if not ok:
        return result
    section = None
    for line in output.splitlines():
        stripped = line.strip()
        if stripped.startswith("Sinks:"):
            section = "sinks"
            continue
        if stripped.startswith("Sources:"):
            section = "sources"
            continue
        if stripped.endswith(":") and stripped not in {"Sinks:", "Sources:"}:
            section = None
        if section:
            match = re.match(r"([* ]?)\s*(\d+)\.\s+(.+)", stripped)
            if match:
                result[section].append((match.group(2), match.group(3), match.group(1) == "*"))
    return result

def set_audio_default(device_id: str) -> tuple[bool, str]:
    if not device_id.isdigit():
        return False, "Identificador de dispositivo inválido."
    return run(["wpctl", "set-default", device_id])

def lid_helper_path() -> str | None:
    candidate = Path("/usr/libexec/vibeos-settings-lid-action")
    return str(candidate) if candidate.is_file() else None

def set_lid_action(action: str) -> tuple[bool, str]:
    if action not in {"suspend", "hibernate", "ignore", "poweroff", "suspend-now", "hibernate-now", "default"}:
        return False, "Ação de energia inválida."
    helper = lid_helper_path()
    if not helper:
        return False, "O auxiliar administrativo não está instalado. Instale o pacote DEB."
    if not shutil.which("pkexec"):
        return False, "pkexec/Polkit não está disponível nesta sessão."
    return run(["pkexec", helper, action], timeout=30)

def night_light_supported() -> bool:
    return shutil.which("gammastep") is not None

def set_night_temperature(temp: int) -> tuple[bool, str]:
    if temp not in {3500, 4000, 4500, 5000}:
        return False, "Temperatura de cor não permitida."
    return run(["gammastep", "-O", str(temp)])

def reset_night_temperature() -> tuple[bool, str]:
    return run(["gammastep", "-x"])

def color_profile_options() -> list[tuple[str, str, str]]:
    """Return only ICC profiles already associated with each colord device."""
    if not shutil.which("colormgr"):
        return []
    ok_devices, devices_text = run(["colormgr", "get-devices"])
    if not ok_devices:
        return []
    options: list[tuple[str, str, str]] = []
    blocks = re.split(r"(?m)(?=^Object Path:)", devices_text)
    for block in blocks:
        device_match = re.search(r"(?m)^Device ID:\\s*(\\S+)", block)
        if not device_match:
            continue
        device = device_match.group(1)
        if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,180}", device):
            continue
        profiles = re.findall(
            r"(?m)^Profile \\d+:\\s*(/org/freedesktop/ColorManager/profiles/[A-Za-z0-9_.:/-]+)",
            block,
        )
        for profile in profiles:
            label = profile.rsplit("/", 1)[-1][:36]
            options.append((device, profile, label))
    return options

def apply_color_profile(device: str, profile: str) -> tuple[bool, str]:
    if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,180}", device):
        return False, "Identificador de monitor inválido."
    if not re.fullmatch(r"/org/freedesktop/ColorManager/profiles/[A-Za-z0-9_.:/-]+", profile):
        return False, "Identificador de perfil ICC inválido."
    ok, message = run(["colormgr", "device-add-profile", device, profile])
    if not ok:
        return False, message
    return run(["colormgr", "device-make-profile-default", device, profile])

def color_profile_status() -> str:
    if not shutil.which("colormgr"):
        return "colormgr não instalado; gerenciamento ICC não disponível."
    options = color_profile_options()
    return f"{len(options)} combinação(ões) de monitor/perfil ICC encontrada(s)." if options else "colord não retornou monitores e perfis ICC utilizáveis."

def keyboard_backlights() -> list[tuple[str, int, int]]:
    root = Path("/sys/class/leds")
    found = []
    if not root.exists():
        return found
    for item in root.glob("*kbd_backlight*"):
        try:
            current = int((item / "brightness").read_text().strip())
            maximum = int((item / "max_brightness").read_text().strip())
            if maximum > 0:
                found.append((item.name, current, maximum))
        except (OSError, ValueError):
            continue
    return found

def set_keyboard_backlight(device: str, value: int) -> tuple[bool, str]:
    if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,100}", device):
        return False, "Nome de dispositivo inválido."
    devices = {name: maximum for name, _current, maximum in keyboard_backlights()}
    if device not in devices or not 0 <= value <= devices[device]:
        return False, "Dispositivo ou nível não suportado."
    if not shutil.which("brightnessctl"):
        return False, "Instale brightnessctl para controlar a iluminação."
    return run(["brightnessctl", "-d", device, "set", str(value)])
