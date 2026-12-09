#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="0.6.0"
ARCH="all"
PKG="vibeos-settings"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
DEST="$WORK/${PKG}_${VERSION}_${ARCH}"
install -d "$DEST/DEBIAN" "$DEST/usr/lib/vibeos-settings" "$DEST/usr/bin" "$DEST/usr/libexec" "$DEST/usr/share/applications" "$DEST/usr/share/icons/hicolor/scalable/apps"
cp -r "$ROOT/vibesettings" "$DEST/usr/lib/vibeos-settings/"
cat > "$DEST/usr/bin/vibeos-settings" <<'LAUNCHER'
#!/usr/bin/env sh
export PYTHONPATH="/usr/lib/vibeos-settings${PYTHONPATH:+:$PYTHONPATH}"
exec /usr/bin/python3 -m vibesettings "$@"
LAUNCHER
chmod 0755 "$DEST/usr/bin/vibeos-settings"
install -m 0755 "$ROOT/packaging/vibeos-settings-lid-action" "$DEST/usr/libexec/vibeos-settings-lid-action"
install -m 0644 "$ROOT/packaging/vibeos-settings.desktop" "$DEST/usr/share/applications/vibeos-settings.desktop"
install -m 0644 "$ROOT/packaging/vibeos-settings.svg" "$DEST/usr/share/icons/hicolor/scalable/apps/vibeos-settings.svg"
cat > "$DEST/DEBIAN/control" <<CONTROL
Package: vibeos-settings
Version: $VERSION
Section: admin
Priority: optional
Architecture: $ARCH
Maintainer: VibeOS Project
Depends: python3, python3-gi, gir1.2-gtk-4.0, policykit-1
Recommends: pipewire-bin, wireplumber, brightnessctl, network-manager, bluez, power-profiles-daemon, gammastep, colord
Description: Central de configurações GTK para Linux
 Painel de configurações do VibeOS com controles e diagnóstico local.
CONTROL
mkdir -p "$ROOT/dist"
dpkg-deb --root-owner-group --build "$DEST" "$ROOT/dist/${PKG}_${VERSION}_${ARCH}.deb"
echo "Pacote criado em dist/${PKG}_${VERSION}_${ARCH}.deb"
