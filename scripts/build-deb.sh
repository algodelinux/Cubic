#!/bin/bash
# ============================================================================
# build-deb.sh
#
# Construye el paquete .deb de "Cubic + cubic-clean" (versión independiente,
# sin overlay) para Ubuntu jammy o noble.
#
# Uso:
#   bash scripts/build-deb.sh [jammy|noble] [sufijo-versión]
#
# Requiere: dpkg-deb, msgfmt (paquete gettext).
# El árbol fuente completo está en src/; los metadatos del paquete en
# packaging/DEBIAN/; las traducciones en po/.
# ============================================================================
set -euo pipefail

cd "$(dirname "$0")/.."

DISTRO="${1:-noble}"

case "$DISTRO" in
  jammy) APP_VERSION="2026.12.16-release~202612160000~ubuntu22.04.1"; DEFAULT_SUFFIX="~jammy" ;;
  noble) APP_VERSION="2026.12.16-release~202612160000~ubuntu24.04.1"; DEFAULT_SUFFIX="~noble" ;;
  *) echo "Error: distribución desconocida '$DISTRO' (usa jammy o noble)"; exit 1 ;;
esac

SUFFIX="${2:-$DEFAULT_SUFFIX}"
NEW_VERSION="${APP_VERSION}${SUFFIX}"

WORK=$(mktemp -d /tmp/cubic-clean-build.XXXXXX)
trap 'rm -rf "$WORK"' EXIT
PKG="$WORK/cubic-pkg"

echo "==> Distribución: $DISTRO"
echo "==> Copiando el árbol fuente (src/)..."
mkdir -p "$PKG"
cp -a src/. "$PKG/"

echo "==> Copiando metadatos del paquete (packaging/DEBIAN)..."
cp -a packaging/DEBIAN "$PKG/DEBIAN"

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
