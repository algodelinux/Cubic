# Cubic + cubic-clean 30 (jammy + noble)

Paquetes .deb de Cubic (Custom Ubuntu ISO Creator) con la integración completa de cubic-clean, ahora disponibles para **Ubuntu 22.04 (jammy)** y **Ubuntu 24.04 (noble)**.

## Novedades de cubicclean30

- **Paquetes multi-distro**: el workflow de release genera paquetes separados para jammy y noble (cubicclean30-jammy, cubicclean30-noble).
- **Build parametrizado**: scripts/build-deb.sh [jammy|noble] [sufijo].
- **Tests en CI**: job test con 28 tests unitarios + reporte de coverage.
- **5 bugs corregidos**: == None → is None, mutable default arguments, time.sleep bloqueante en UI.
- **Seguridad**: os.system() → subprocess.Popen(), pickle → json.
- **Nuevo botón** "Copy files from the current directory" en la página Terminal.
- **Créditos actualizados**: algodelinux (mantenedor) + PJ Singh (Cubic original).

## Instalación

### Ubuntu 24.04 (noble)
```bash
sudo apt install ./cubic_*_ubuntu24.04.1+cubicclean30_all.deb
```

### Ubuntu 22.04 (jammy)
```bash
sudo apt install ./cubic_*_ubuntu22.04.1+cubicclean30_all.deb
```

## Novedades de cubicclean28

- **Desinstalación real de snaps al primer arranque**: cuando seleccionas snaps en la página Snaps, además de quitarse sus archivos y entradas de `seed.yaml` (y sin tocar nunca el `state.json` de snapd), se instala en la sesión viva un pequeño servicio silencioso que ejecuta `snap remove` sobre los snaps seleccionados en cuanto snapd está listo. Así desaparecen también del `snap list` de la sesión viva, con snapd modificando su propio registro de forma segura.

## Novedades de cubicclean27

- **Fix correcto de la prueba de la ISO**: QEMU adjunta ahora la imagen como CD-ROM (`media=cdrom`) en los cuatro modos de arranque. Antes la montaba como disco duro (ide-hd), lo que exigía abrirla en escritura: fallaba con "Failed to get write lock" si otro proceso tenía la ISO abierta, y con "Block node is read-only" en modo solo lectura. Como CD-ROM es de solo lectura por diseño, la prueba ya no depende de bloqueos de archivo.

## Novedades de cubicclean26

- **Corregido "Failed to get write lock" en la prueba**: QEMU abre ahora la ISO en modo solo lectura (`read-only=on`). Antes la pedía en lectura-escritura, así que si la ISO estaba abierta por otro proceso (un QEMU colgado, un montaje, etc.), la prueba fallaba con "Unable to test the generated disk image".

## Novedades de cubicclean25

- **Corregido "Unable to test the generated disk image"**: la prueba con QEMU ya no usa `-enable-kvm` cuando `/dev/kvm` no es accesible por el usuario (antes bastaba que el CPU soportara virtualización para usar KVM, y si el usuario no estaba en el grupo `kvm`, QEMU terminaba con error). Y cuando no hay soporte GTK, QEMU arranca ahora con `-display none` en lugar de fallar al intentar abrir su pantalla gráfica por defecto.

## Novedades de cubicclean24

- **Fix definitivo de la página Snaps**: al desinstalar un snap ya **no se edita el `state.json` de snapd** (era la causa de que el instalador dejara de arrancar tras quitar Firefox/Thunderbird). Snapd no tolera ediciones manuales de su registro interno; en cambio, mantener referencias a snaps sin archivos es inofensivo (la ISO de fábrica ya lo hace). Para quitar un snap basta borrar sus archivos y su entrada en `seed.yaml`, que es lo único que hace la página ahora.

## Novedades de cubicclean23

- **Página Snaps corregida** (causa de ISOs sin instalador): ya no reescribe `state.json` ni `seed.yaml` si no se selecciona ningún snap (antes bastaba pasar por la página para reescribir el registro de snapd); solo guarda los archivos realmente modificados; borra sus archivos temporales `*.tmp` al salir; y al borrar un snap ya no arrastra los archivos de snaps con nombre más largo (p. ej. quitar `snapd` también borraba archivos de `snapd-desktop-integration`).

## Novedades de cubicclean22

- **Bloque 9 (snaps) endurecido**: solo borra revisiones antiguas (`*.snap.old*`) y la caché, nunca los `.snap` activos; y cuando detecta el semillero de la ISO (`/var/lib/snapd/seed`), avisa de que está protegido porque de él dependen el instalador y los snaps del sistema (quitarlos a mano rompe la ISO).

## Novedades de cubicclean21

- **Corregida la causa de las ISOs que no arrancan** ("file does not fit into a 512-byte sector" en casper): Cubic continuaba con la generación de la ISO en cuanto mksquashfs mostraba el 100 %, sin esperar a que terminara de escribir el squashfs en disco; con los checksums rápidos de cubicclean19 ya no había margen y xorriso copiaba un archivo truncado. Ahora el asistente espera a que el proceso termine de verdad (y sincronice el disco) antes de seguir.

## Novedades de cubicclean20

- **Corregido el error intermitente "Unable to get the size of the custom disk"**: pkexec innecesario eliminado en la medición de tamaños del custom-disk y de la ISO (podía colgarse esperando un diálogo de contraseña oculto y fallar tras 5 minutos).

## Novedades de cubicclean19

- **Corregida la posición** de la barra de progreso del checksum de la ISO en la página Generate.
- **"Update checksums" mucho más rápido**: un único proceso `md5sum` por lotes, con fallback automático al método original si hace falta.

## Novedades de cubicclean18

- **Traducción del CLI `cubic-clean`** (terminal de la página Customize): gettext nativo de bash (`$"..."`), español como idioma fuente y catálogos instalados junto al script para que funcionen dentro del entorno virtual sin tocar el rootfs.
- Sin catálogo o con locale C, la salida del CLI es idéntica a la anterior; el regex del asistente (`aprox. N MB`) no cambia.
- La GUI traducida en cubicclean17 se mantiene (dominio `cubic-clean`, inglés fuente, `po/es.po`).
- Para probarlo en otro idioma: `LANG=es_ES.UTF-8` (o el locale que toque) en la terminal de Customize.

## Instalación

```bash
sudo apt install ./cubic_2026.09.110-release~202609120048~ubuntu24.04.1+cubicclean29_all.deb
```

## Qué incluye

- Página del asistente "Clean up" con limpieza **síncrona** (pkexec + chroot): el asistente espera a que termine, garantizando un squashfs consistente.
- cubic-clean v3 con modos `--bloques`, `--todos`, `--informe` y `--ayuda`.
- Bloque 8 restringido a kernels **huérfanos** (sin imagen en /boot): los kernels de arranque nunca se eliminan.
- Checksum rápido de la ISO (`md5sum` en subproceso) con barra de progreso.
- Barras de progreso de la página Generate ocultas hasta su paso.

Para volver al Cubic original:

```bash
sudo apt install --allow-downgrades cubic=2026.09.110-release~202609120048~ubuntu24.04.1
```

Licencia: GPLv3, con los créditos de PJ Singh conservados.