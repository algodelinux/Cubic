#!/bin/bash
# ============================================================================
# build-deb.sh
#
# Construye el paquete .deb de Cubic con la integración de cubic-clean a
# partir del paquete oficial del PPA y la capa de archivos modificados
# de este repositorio (overlay/).
#
# Uso:
#   bash scripts/build-deb.sh [sufijo-versión]
#
# Requiere: curl, dpkg-deb, rsync, msgfmt (paquete gettext).
# Ejecutar desde la raíz del repositorio.
# ============================================================================
set -euo pipefail

cd "$(dirname "$0")/.."

BASE_VERSION="2026.09.110-release~202609120048~ubuntu24.04.1"
SUFFIX="${1:-+cubicclean28}"
PPA_URL="https://ppa.launchpadcontent.net/cubic-wizard/release/ubuntu/pool/main/c/cubic"
NEW_VERSION="${BASE_VERSION}${SUFFIX}"

WORK=$(mktemp -d /tmp/cubic-clean-build.XXXXXX)
trap 'rm -rf "$WORK"' EXIT
PKG="$WORK/cubic-pkg"

echo "==> Descargando Cubic oficial (${BASE_VERSION})..."
curl -fsSL -A "apt/2.7" "${PPA_URL}/cubic_${BASE_VERSION}_all.deb" -o "$WORK/cubic.deb"

echo "==> Extrayendo paquete..."
dpkg-deb -x "$WORK/cubic.deb" "$PKG"
dpkg-deb -e "$WORK/cubic.deb" "$PKG/DEBIAN"

echo "==> Superponiendo archivos modificados (overlay/)..."
rsync -a overlay/ "$PKG/"

echo "==> Compilando traducciones (po/)..."
command -v msgfmt >/dev/null || { echo "Error: se necesita msgfmt (apt install gettext)"; exit 1; }
for po_file in po/*.po; do
  [ -e "$po_file" ] || continue
  lang=$(basename "$po_file" .po)
  # GUI (dominio gettext estándar, lo lee cubic/utilities/i18n.py)
  locale_dir="$PKG/usr/share/locale/$lang/LC_MESSAGES"
  mkdir -p "$locale_dir"
  msgfmt --check -o "$locale_dir/cubic-clean.mo" "$po_file"
  # CLI (junto al script cubic-clean: en el entorno virtual de Cubic el
  # directorio commands/ del host se monta en /usr/local/share/cubic-commands)
  cli_locale_dir="$PKG/usr/share/cubic/commands/locale/$lang/LC_MESSAGES"
  mkdir -p "$cli_locale_dir"
  msgfmt --check -o "$cli_locale_dir/cubic-clean.mo" "$po_file"
  echo "    $lang"
done

echo "==> Permisos de ejecución..."
chmod 755 "$PKG/usr/share/cubic/commands/cubic-clean" \
         "$PKG/usr/share/cubic/commands/clean-root" \
         "$PKG/usr/share/cubic/commands/start-console" \
         "$PKG/usr/share/cubic/cubic_wizard.py"

echo "==> Version: ${NEW_VERSION}"
sed -i "s/^Version: .*/Version: ${NEW_VERSION}/" "$PKG/DEBIAN/control"

echo "==> Regenerando md5sums..."
find "$PKG" -type f ! -path "$PKG/DEBIAN/*" -printf '%P\0' | sort -z \
  | (cd "$PKG" && xargs -0 md5sum) > "$PKG/DEBIAN/md5sums"

IS=$(du -sk --exclude=DEBIAN "$PKG" | cut -f1)
sed -i "s/^Installed-Size: .*/Installed-Size: ${IS}/" "$PKG/DEBIAN/control"

echo "==> Construyendo .deb..."
OUT="cubic_${NEW_VERSION}_all.deb"
dpkg-deb --root-owner-group -b "$PKG" "$OUT"
echo ""
echo "✅ Paquete construido: $(pwd)/${OUT}"
echo "   Instálalo con: sudo apt install ./${OUT}"