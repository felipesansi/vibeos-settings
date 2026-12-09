#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PKG="$ROOT/dist/vibeos-settings_0.5.0_all.deb"

for command in dpkg-deb apt-get; do
    if ! command -v "$command" >/dev/null 2>&1; then
        echo "Comando ausente: $command"
        echo "Instale com: sudo apt update && sudo apt install dpkg apt"
        exit 1
    fi
done

echo "==> Gerando pacote instalável do VibeOS Settings..."
bash "$ROOT/packaging/build-deb.sh"

echo "==> Instalando o VibeOS Settings no sistema..."
sudo apt-get install -y "$PKG"

echo
echo "Instalação concluída."
echo "Abra o menu do Linux Mint e pesquise por: VibeOS Settings"
echo "O aplicativo será iniciado pelo menu, sem precisar abrir terminal."
