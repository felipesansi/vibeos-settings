from __future__ import annotations

import shlex
from pathlib import Path


def parse_os_release(content: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in content.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, raw = line.split("=", 1)
        key = key.strip()
        if not key or not key.replace("_", "").isalnum():
            continue
        try:
            parsed = shlex.split(raw, posix=True)
            values[key] = parsed[0] if parsed else ""
        except ValueError:
            values[key] = raw.strip().strip('"').strip("'")
    return values


def detect_distribution(path: str = "/etc/os-release") -> dict[str, str]:
    try:
        content = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        content = ""

    data = parse_os_release(content)
    distro_id = data.get("ID", "").lower()
    id_like = data.get("ID_LIKE", "").lower().split()
    pretty_name = data.get("PRETTY_NAME") or data.get("NAME") or "Linux"

    if distro_id == "linuxmint":
        family, support = "Ubuntu (Linux Mint)", "Linux Mint"
    elif distro_id == "zorin":
        family, support = "Ubuntu (Zorin OS)", "Zorin OS"
    elif distro_id == "ubuntu" or "ubuntu" in id_like:
        family, support = "Ubuntu", "Distribuição baseada em Ubuntu"
    elif distro_id == "debian" or "debian" in id_like:
        family, support = "Debian", "Base Debian"
    else:
        family = data.get("ID_LIKE", "").strip() or distro_id or "Desconhecida"
        support = "Compatibilidade não validada"

    return {
        "id": distro_id,
        "name": pretty_name,
        "family": family,
        "support": support,
        "version_id": data.get("VERSION_ID", ""),
        "version_codename": data.get("VERSION_CODENAME", ""),
    }
