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
    output = (result.stderr or result.stdout).strip()
    return result.returncode == 0, output or ("Concluído." if result.returncode == 0 else "Falha ao executar a operação.")

def audio_devices() -> dict[str, list[tuple[str, str, bool]]]:
    ok, output = run(["wpctl", "status", "-n"])
    result: dict[str, list[tuple[str, str, bool]]] = {"sinks": [], "sources": []}
    if not ok:
        return result
    section = None
    for line in output.splitlines():
        stripped = line.strip()
        header = re.match(r"^[│├└─\s]*(Sinks|Sources):\s*$", stripped)
        if header:
            section = "sinks" if header.group(1) == "Sinks" else "sources"
            continue
        if stripped.endswith(":"):
            section = None
            continue
        if section:
            match = re.match(r"^[│├└─\s]*([*]?)\s*(\d+)\.\s+(.+)$", stripped)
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

POWER_ON_LID_OPEN_PATH = Path("/sys/class/firmware-attributes/samsung-galaxybook/attributes/power_on_lid_open/current_value")

def power_on_lid_open_state() -> tuple[bool, bool | None, str]:
    if not POWER_ON_LID_OPEN_PATH.is_file():
        return False, None, "O driver/firmware não disponibilizou o atributo power_on_lid_open."
    try:
        value = POWER_ON_LID_OPEN_PATH.read_text(encoding="ascii").strip()
    except OSError as exc:
        return False, None, f"Não foi possível ler a configuração do firmware: {exc}"
    if value not in {"0", "1"}:
        return False, None, "O firmware retornou um estado desconhecido."
    return True, value == "1", "Configuração lida diretamente do firmware Samsung."

def set_power_on_lid_open(enabled: bool) -> tuple[bool, str]:
    if not isinstance(enabled, bool):
        return False, "Estado inválido."
    supported, _current, status = power_on_lid_open_state()
    if not supported:
        return False, status
    helper = lid_helper_path()
    if not helper:
        return False, "O auxiliar administrativo não está instalado. Instale o pacote DEB."
    if not shutil.which("pkexec"):
        return False, "pkexec/Polkit não está disponível nesta sessão."
    action = "power-on-lid-open:on" if enabled else "power-on-lid-open:off"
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
        device_match = re.search(r"(?m)^Device ID:\s*(\S+)", block)
        if not device_match:
            continue
        device = device_match.group(1)
        if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,180}", device):
            continue
        profiles = re.findall(
            r"(?m)^Profile \d+:\s*(/org/freedesktop/ColorManager/profiles/[A-Za-z0-9_.:/-]+)",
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


BATTERY_CHARGE_LIMIT_ROOT = Path("/sys/class/power_supply")

def battery_charge_limit_state() -> tuple[bool, int | None, str]:
    """Detect a kernel-exposed writable charge threshold; do not assume hardware support."""
    if not BATTERY_CHARGE_LIMIT_ROOT.is_dir():
        return False, None, "O sistema não expôs dispositivos de bateria."
    for battery in sorted(BATTERY_CHARGE_LIMIT_ROOT.glob("BAT*")):
        attribute = battery / "charge_control_end_threshold"
        if not attribute.is_file():
            continue
        try:
            raw = attribute.read_text(encoding="ascii").strip()
            value = int(raw)
        except (OSError, ValueError) as exc:
            return False, None, f"Não foi possível ler o limite de carga: {exc}"
        if value not in range(1, 101):
            return False, None, "O driver retornou um limite de carga inválido."
        return True, value, f"Limite exposto pelo kernel em {attribute}."
    return False, None, "O driver/firmware não disponibilizou charge_control_end_threshold."

def set_battery_charge_limit(limit: int) -> tuple[bool, str]:
    if type(limit) is not int or limit not in {85, 100}:
        return False, "Limite inválido. Use somente 85% ou 100%."
    supported, _current, status = battery_charge_limit_state()
    if not supported:
        return False, status
    helper = lid_helper_path()
    if not helper:
        return False, "O auxiliar administrativo não está instalado. Instale o pacote DEB."
    if not shutil.which("pkexec"):
        return False, "pkexec/Polkit não está disponível nesta sessão."
    action = f"battery-charge-limit:{limit}"
    return run(["pkexec", helper, action], timeout=30)
