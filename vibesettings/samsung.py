from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

FIRMWARE_ROOT = Path("/sys/class/firmware-attributes/samsung-galaxybook/attributes")
BATTERY_ROOT = Path("/sys/class/power_supply")
LID_ATTRIBUTE = "power_on_lid_open"
RECORDING_ATTRIBUTE = "block_recording"
CHARGE_LIMIT_VALUES = (60, 80, 85, 100)


def is_supported_device() -> bool:
    model = read(Path("/sys/class/dmi/id/sys_vendor")) or ""
    return "samsung" in model.lower() or Path("/sys/module/samsung_galaxybook").exists()


def read(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError):
        return None


def attribute_path(name: str, field: str = "current_value") -> Path:
    if name not in {LID_ATTRIBUTE, RECORDING_ATTRIBUTE, "usb_charging"}:
        raise ValueError("Atributo Samsung não permitido.")
    return FIRMWARE_ROOT / name / field


def firmware_attribute(name: str) -> dict[str, str | bool | None]:
    path = attribute_path(name)
    if not path.is_file():
        return {"supported": False, "value": None, "display_name": name, "possible_values": None}
    value = read(path)
    label = read(path.parent / "display_name") or name
    possible = read(path.parent / "possible_values")
    return {
        "supported": value in {"0", "1"},
        "value": value,
        "display_name": label,
        "possible_values": possible,
    }


def battery_path() -> Path | None:
    if not BATTERY_ROOT.exists():
        return None
    return next((p for p in BATTERY_ROOT.glob("BAT*") if (p / "present").exists()), None)


def battery_info() -> dict[str, int | str | None]:
    battery = battery_path()
    if battery is None:
        return {"present": False}
    def number(name: str) -> int | None:
        value = read(battery / name)
        try:
            return int(value) if value is not None else None
        except ValueError:
            return None
    full = number("charge_full")
    design = number("charge_full_design")
    health = round(full * 100 / design, 1) if full and design and design > 0 else None
    return {
        "present": True,
        "name": read(battery / "model_name") or battery.name,
        "manufacturer": read(battery / "manufacturer"),
        "capacity": number("capacity"),
        "status": read(battery / "status"),
        "cycles": number("cycle_count"),
        "charge_full": full,
        "charge_full_design": design,
        "health_percent": health,
        "charge_limit": number("charge_control_end_threshold"),
        "charge_limit_supported": (battery / "charge_control_end_threshold").is_file(),
    }


def keyboard_backlights() -> list[tuple[str, int, int]]:
    result = []
    root = Path("/sys/class/leds")
    if not root.exists():
        return result
    for device in root.glob("*kbd_backlight*"):
        try:
            current = int(read(device / "brightness") or "-1")
            maximum = int(read(device / "max_brightness") or "0")
        except ValueError:
            continue
        if maximum > 0 and current >= 0:
            result.append((device.name, current, maximum))
    return result


def power_profile_info() -> tuple[str | None, list[str]]:
    if not shutil.which("powerprofilesctl"):
        return None, []
    try:
        current = subprocess.run(
            ["powerprofilesctl", "get"], capture_output=True, text=True, timeout=4, check=False
        )
        listed = subprocess.run(
            ["powerprofilesctl", "list"], capture_output=True, text=True, timeout=4, check=False
        )
    except (OSError, subprocess.TimeoutExpired):
        return None, []
    active = current.stdout.strip() if current.returncode == 0 else None
    available = []
    if listed.returncode == 0:
        for profile in ("power-saver", "balanced", "performance"):
            if re.search(rf"(?m)^\\s*[*]?\\s*{re.escape(profile)}\\s*:", listed.stdout):
                available.append(profile)
    return active, available


def diagnostics() -> list[tuple[str, str]]:
    dmi_model = read(Path("/sys/class/dmi/id/product_name")) or "Modelo não identificado"
    driver = Path("/sys/module/samsung_galaxybook").exists()
    lid = firmware_attribute(LID_ATTRIBUTE)
    recording = firmware_attribute(RECORDING_ATTRIBUTE)
    usb = firmware_attribute("usb_charging")
    battery = battery_info()
    return [
        ("Modelo DMI", dmi_model),
        ("Driver samsung_galaxybook", "Carregado" if driver else "Não detectado"),
        ("Power On Lid Open", str(lid.get("value")) if lid["supported"] else "Não exposto pelo firmware"),
        ("Block Recording", str(recording.get("value")) if recording["supported"] else "Não exposto pelo firmware"),
        ("USB Charging", str(usb.get("value")) if usb["supported"] else "Não exposto pelo firmware"),
        ("Extensão da bateria", "Disponível" if battery.get("charge_limit_supported") else "Não detectada"),
        ("Teclado iluminado", "Detectado" if keyboard_backlights() else "Não exposto pelo kernel"),
    ]


def _run_helper(action: str) -> tuple[bool, str]:
    helper = Path("/usr/libexec/vibeos-settings-lid-action")
    if not helper.is_file():
        return False, "Auxiliar administrativo não instalado. Reinstale o pacote VibeOS Settings."
    if not shutil.which("pkexec"):
        return False, "Polkit/pkexec não está disponível nesta sessão."
    try:
        result = subprocess.run(
            ["pkexec", str(helper), action],
            capture_output=True, text=True, timeout=30, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)
    message = (result.stdout or result.stderr).strip()
    return result.returncode == 0, message or ("Configuração aplicada." if result.returncode == 0 else "O sistema recusou a alteração.")


def set_firmware_attribute(name: str, enabled: bool) -> tuple[bool, str]:
    if name not in {LID_ATTRIBUTE, RECORDING_ATTRIBUTE} or not isinstance(enabled, bool):
        return False, "Controle ou estado inválido."
    state = firmware_attribute(name)
    if not state["supported"]:
        return False, "Este controle não está disponível no firmware deste computador."
    action_name = {
        LID_ATTRIBUTE: "power-on-lid-open",
        RECORDING_ATTRIBUTE: "block-recording",
    }[name]
    return _run_helper(f"samsung:{action_name}:{'on' if enabled else 'off'}")


def set_charge_limit(value: int) -> tuple[bool, str]:
    if isinstance(value, bool) or value not in CHARGE_LIMIT_VALUES:
        return False, "Escolha um limite permitido: 60%, 80%, 85% ou 100%."
    info = battery_info()
    if not info.get("charge_limit_supported"):
        return False, "O kernel não disponibilizou o controle de limite de carga."
    return _run_helper(f"samsung:charge-limit:{value}")


def perform_action(action: str) -> tuple[bool, str]:
    match = re.fullmatch(r"(lid|recording):(on|off)", action)
    if match:
        name = LID_ATTRIBUTE if match.group(1) == "lid" else RECORDING_ATTRIBUTE
        return set_firmware_attribute(name, match.group(2) == "on")
    match = re.fullmatch(r"charge:(60|80|85|100)", action)
    if match:
        return set_charge_limit(int(match.group(1)))
    match = re.fullmatch(r"profile:(power-saver|balanced|performance)", action)
    if match:
        if not shutil.which("powerprofilesctl"):
            return False, "power-profiles-daemon não está disponível."
        try:
            result = subprocess.run(
                ["powerprofilesctl", "set", match.group(1)],
                capture_output=True, text=True, timeout=8, check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            return False, str(exc)
        message = (result.stderr or result.stdout).strip()
        return result.returncode == 0, message or "Perfil de energia atualizado."
    return False, "Ação Samsung não permitida."
