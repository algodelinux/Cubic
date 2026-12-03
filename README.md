# Cubic + cubic-clean

Proyecto independiente de creación de ISOs personalizadas de Ubuntu/Xubuntu,
derivado de [Cubic (Custom Ubuntu ISO Creator)](https://github.com/PJ-Singh-001/Cubic)
de PJ Singh. Cubic es software libre (GPLv3); este proyecto mantiene y evoluciona
su propio árbol de fuentes.

> **Modelo del repositorio**: contiene el árbol **completo de fuentes**
> (código Python, UI, comandos, políticas, traducciones) en `overlay/`, listo
> para construir el `.deb` con `scripts/build-deb.sh` (lo hace el CI de GitHub
> en cada release). Solo los activos binarios inmutables (iconos PNG, manual
> comprimido, `empty.squashfs`) se toman de una base anclada del PPA oficial:
> **no se sigue a upstream**, la base está clavada en `2026.09.110` y el
> código evoluciona aquí.

## Novedades respecto al Cubic original

### Página "Clean up" + cubic-clean
- Nueva página del asistente entre *Customize* y *Prepare*, con limpieza
  **síncrona** del sistema de archivos (apt, logs, documentación, locales,
  cachés, kernels huérfanos, snaps, firmware y temas).
- `cubic-clean`: script con bloques independientes, modo informe y CLI
  (`--bloques`, `--todos`, `--informe`).

### Página "Snaps" corregida
- Ya no reescribe el `state.json` ni el `seed.yaml` de snapd si no se
  selecciona ningún snap, y **nunca edita el `state.json`**: era la causa de
  ISOs sin instalador (snapd descarta el registro editado a mano y no monta
  ningún snap).
- Limpieza de sus archivos temporales `.tmp` al salir de la página.
- Al borrar un snap no arrastra los archivos de snaps con nombre más largo.
- Los snaps seleccionados se eliminan de verdad en el primer arranque de la
  sesión viva mediante un servicio silencioso (`cubic-remove-snaps.service`)
  que ejecuta `snap remove` cuando snapd está listo.

### Página "Test" corregida ("Unable to test the generated disk image")
- No usa KVM si `/dev/kvm` no es accesible por el usuario (antes bastaba que
  el CPU soportara virtualización).
- Sin soporte GTK, QEMU arranca con `-display none`.
- La ISO se prueba como **CD-ROM** (`media=cdrom`): antes se montaba como
  disco duro y fallaba con "Failed to get write lock" o
  "Block node is read-only".

## Instalación

Descarga el `.deb` de [Releases](https://github.com/algodelinux/Cubic/releases)
e instala con:

```bash
sudo apt install ./cubic_*_all.deb
```

## Desarrollo y releases

- `overlay/`: árbol completo de fuentes que se empaqueta.
- `po/`: traducciones de cubic-clean (se compilan al construir).
- `scripts/build-deb.sh`: construcción del paquete.
- Para publicar una versión: actualizar el sufijo en `scripts/build-deb.sh`,
  el `TAG`/título en `.github/workflows/release.yml`, `RELEASE_NOTES.md` y
  `CHANGELOG-cubicclean.md`; el CI construye y publica el release.

## Créditos y licencia

- Cubic original: PJ Singh (https://github.com/PJ-Singh-001/Cubic), GPLv3.
- Este proyecto conserva la licencia GPLv3 y los créditos del original.