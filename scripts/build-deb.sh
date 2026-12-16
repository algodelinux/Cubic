#!/bin/bash
# ============================================================================
# build-deb.sh
#
# Construye el paquete .deb de "Cubic + cubic-clean" para Ubuntu jammy o noble.
#
# Uso:
#   bash scripts/build-deb.sh [jammy|noble] [sufijo-versión]
#
# Requiere: curl, dpkg-deb, rsync, msgfmt (paquete gettext).
# ============================================================================
set -euo pipefail

cd "$(dirname "$0")/.."

DISTRO="${1:-noble}"
SUFFIX="${2:-+cubicclean30}"

case "$DISTRO" in
  jammy) ASSET_BASE_VERSION="2026.09.110-release~202609120048~ubuntu22.04.1"; APP_VERSION="2026.12.16-release~202612160000~ubuntu22.04.1" ;;
  noble) ASSET_BASE_VERSION="2026.09.110-release~202609120048~ubuntu24.04.1"; APP_VERSION="2026.12.16-release~202612160000~ubuntu24.04.1" ;;
  *) echo "Error: distribución desconocida '$DISTRO' (usa jammy o noble)"; exit 1 ;;
esac

PPA_URL="https://ppa.launchpadcontent.net/cubic-wizard/release/ubuntu/pool/main/c/cubic"
# ASSET_BASE_VERSION se usa para descargar la base del PPA; APP_VERSION es la
# versión que llevará el paquete construido (y la que muestra la aplicación).
NEW_VERSION="${APP_VERSION}${SUFFIX}"

WORK=$(mktemp -d /tmp/cubic-clean-build.XXXXXX)
trap 'rm -rf "$WORK"' EXIT
PKG="$WORK/cubic-pkg"

echo "==> Distribución: $DISTRO"
echo "==> Descargando base de activos binarios (${ASSET_BASE_VERSION})..."
curl -fsSL -A "apt/2.7" "${PPA_URL}/cubic_${ASSET_BASE_VERSION}_all.deb" -o "$WORK/cubic.deb"

echo "==> Extrayendo activos..."
dpkg-deb -x "$WORK/cubic.deb" "$PKG"
dpkg-deb -e "$WORK/cubic.deb" "$PKG/DEBIAN"

echo "==> Aplicando el árbol de fuentes del repositorio (overlay/)..."
rsync -a overlay/ "$PKG/"

echo "==> Compilando traducciones (po/)..."
command -v msgfmt >/dev/null || { echo "Error: se necesita msgfmt (apt install gettext)"; exit 1; }
for po_file in po/*.po; do
  [ -e "$po_file" ] || continue
  lang=$(basename "$po_file" .po)
  locale_dir="$PKG/usr/share/locale/$lang/LC_MESSAGES"
  mkdir -p "$locale_dir"
  msgfmt --check -o "$locale_dir/cubic-clean.mo" "$po_file"
  cli_locale_dir="$PKG/usr/share/cubic/commands/locale/$lang/LC_MESSAGES"
  mkdir -p "$cli_locale_dir"
  msgfmt --check -o "$cli_locale_dir/cubic-clean.mo" "$po_file"
  echo "    $lang"
done

echo "==> Permisos de ejecución..."
chmod 755 "$PKG/usr/share/cubic/commands/cubic-clean"          "$PKG/usr/share/cubic/commands/clean-root"          "$PKG/usr/share/cubic/commands/start-console"          "$PKG/usr/share/cubic/cubic_wizard.py"

echo "==> Version: ${NEW_VERSION}"
sed -i "s/^Version: .*/Version: ${NEW_VERSION}/" "$PKG/DEBIAN/control"

echo "==> Regenerando md5sums..."
find "$PKG" -type f ! -path "$PKG/DEBIAN/*" -printf '%P\0' | sort -z \
  | (cd "$PKG" && xargs -0 md5sum) > "$PKG/DEBIAN/md5sums"

IS=$(du -sk --exclude=DEBIAN "$PKG" | cut -f1)
sed -i "s/^Installed-Size: .*/Installed-Size: ${IS}/" "$PKG/DEBIAN/control"

echo "==> Construyendo .deb para $DISTRO..."
OUT="cubic_${NEW_VERSION}_all.deb"
dpkg-deb --root-owner-group -b "$PKG" "$OUT"
echo ""
echo "✅ Paquete construido ($DISTRO): $(pwd)/${OUT}"