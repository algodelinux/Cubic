# Changelog cubic-clean

Historial de versiones del paquete modificado `cubic+cubicclean<N>`.

## cubicclean29
- Conversión del repositorio en proyecto independiente: se vendoriza el
  árbol COMPLETO de fuentes (texto) del asistente en `overlay/` (~100
  archivos: Python, UI, comandos, policy, docs), con los parches 22-28 ya
  integrados. Los binarios inmutables (PNG, changelog.gz, empty.squashfs)
  se excluyen y siguen viniendo de la base anclada del PPA
  (ASSET_BASE_VERSION en scripts/build-deb.sh). README reescrito con el
  posicionamiento y modelo del proyecto.

## cubicclean28
- Página Snaps: al seleccionar snaps para su eliminación, se instala en
  la capa live `etc/systemd/system/cubic-remove-snaps.service`
  (habilitado para multi-user.target) más el guion
  `usr/local/sbin/cubic-remove-snaps.sh`, que espera a que snapd esté
  listo y ejecuta `snap remove --purge` sobre los snaps seleccionados
  en cada arranque de la sesión viva. Es la única vía segura para que
  los snaps eliminados desaparezcan también del `snap list` vivo:
  el state.json solo puede modificarlo el propio snapd.

## cubicclean27
- Prueba de la ISO (emulator.py): la imagen se adjunta como CD-ROM
  (`media=cdrom`) en lugar de disco duro. El ide-hd original exigía abrir
  la ISO en escritura ("Failed to get write lock") y con `read-only=on`
  fallaba de raíz ("Initialization of device ide-hd failed: Block node
  is read-only"). Se retira `read-only=on` (implícito en media=cdrom).

## cubicclean26
- Prueba de la ISO (emulator.py): QEMU abre la imagen con
  `read-only=on`. Antes pedía bloqueo de escritura sobre la ISO y
  fallaba ("Failed to get write lock", mostrado como "Unable to test
  the generated disk image") si otro proceso tenía el archivo abierto.

## cubicclean25
- Corregido «Unable to test the generated disk image» en la página Test:
  - `host_has_virtualization_support()` ahora exige además que `/dev/kvm`
    sea accesible (lectura/escritura) por el usuario; si no, la prueba se
    ejecuta sin `-enable-kvm` en vez de fallar (antes solo comprobaba los
    flags vmx/svm del CPU, y sin permiso sobre /dev/kvm QEMU salía con
    error y la página mostraba el mensaje genérico).
  - Las variantes de comando sin soporte GTK añaden `-display none`
    (antes QEMU intentaba abrir su pantalla por defecto y terminaba con
    error cuando `qemu-system-gui` no estaba instalado).

## cubicclean24
- Fix definitivo de la página Snaps: `remove_snaps()` ya no invoca
  `remove_snap_state()`, de modo que el `state.json` de snapd nunca se
  reescribe al desinstalar snaps (reproducido: quitar firefox y
  thunderbird dejaba sin montar el instalador en la sesión viva). Las
  referencias residuales en state.json son inofensivas; los archivos y
  las entradas de seed.yaml sí se eliminan.

## cubicclean23
- Página Snaps (snaps_page.py, código upstream) corregida:
  - `leave('next')` ya no ejecuta load/remove/update si `total_picks == 0`;
    antes, pasar por la página sin seleccionar nada reescribía y reformateaba
    `state.json` y `seed.yaml` de snapd (posible corrupción del arranque de
    snaps en la ISO generada, instalador inaccesible).
  - `update_snap_configurations()` solo guarda las configuraciones
    realmente modificadas (seguimiento por `id()`).
  - Limpieza de `state.json.tmp` y `seed.yaml.tmp` al salir de la página
    (antes acababan dentro del squashfs).
  - Al mover archivos de un snap seleccionado se excluyen los que
    coinciden con un nombre de snap más largo (quitar `snapd` ya no
    arrastra archivos de `snapd-desktop-integration`).

## cubicclean22
- Bloque 9 endurecido: `find` limitado a `*.snap.old*` con `-maxdepth 1`
  (nunca borra `.snap` activos ni nada del semillero `/var/lib/snapd/seed`),
  y aviso explícito cuando existe el semillero (capa live de la ISO),
  explicando que de él depende el instalador. Revisión tras el incidente
  de la ISO sin instalador: cubic-clean nunca elimina snaps activos ni
  edita `seed.yaml`; el daño vino de la eliminación manual de
  Firefox/Thunderbird en el semillero.

## cubicclean21
- Fix condición de carrera en `progressor.py`: `track_progress()` devolvía
  el control al llegar la barra al 100 %, antes de que mksquashfs
  terminara de escribir el squashfs. Ahora se hace `process_thread.join()`
  antes de volver, garantizando que el proceso terminó y se ejecutó
  `os.sync()`. Causa de ISOs con `minimal.standard.live.squashfs` truncado
  (arranque en BusyBox con "file does not fit into a 512-byte sector").

## cubicclean20 (actual)
- **Corregido el error intermitente "Unable to get the size of the
  custom disk"**: eliminado el `pkexec` innecesario en la medición del
  tamaño del custom-disk y de la ISO (el propio código de Cubic
  anota "Pkexec is not required", pero lo usaba igualmente). Lanzado
  desde un pseudo-terminal, ese pkexec podía quedar esperando un
  diálogo de polkit oculto y caducar a los 5 minutos con el error
  genérico. La medición (`du --summarize` de una sola ruta) no
  necesita root. Los pkexec legítimos (chroot, compresión, etc.) se
  conservan.

## cubicclean19
- **Corregida la posición de la barra de progreso** del checksum de la
  ISO en la página Generate (aparecía por debajo de su mensaje; ahora
  va justo bajo el título, igual que la barra del paso anterior).
- **Update checksums mucho más rápido**: el md5sum.txt del disco se
  calcula con un único proceso `md5sum` por lotes (antes: archivo a
  archivo en Python). Fallback automático al método original si el
  lote no es posible (rutas con caracteres especiales, archivos que
  desaparecen, etc.).

## cubicclean18
- **Traducción del CLI `cubic-clean`**: mensajes del script de terminal
  traducibles con gettext nativo de bash (`$"..."`), dominio
  `cubic-clean` y **español como idioma fuente** (sin catálogo o con
  locale C, la salida es idéntica a la anterior).
- Los catálogos `.mo` se instalan también junto al script
  (`commands/locale/`): en el entorno virtual de Cubic ese directorio
  ya está montado y el CLI los lee sin tocar el rootfs.
- Variables siempre fuera de los msgid (16 interpolaciones separadas);
  ayuda reescrita línea a línea (bash no procesa `$"..."` en heredocs).

## cubicclean17
- Soporte de **traducciones** en la interfaz del asistente: dominio
  gettext `cubic-clean` independiente, inglés como idioma fuente y
  traducción al español incluida (`po/es.po`).
- `build-deb.sh` compila las traducciones `po/*.po` a
  `/usr/share/locale/<idioma>/LC_MESSAGES/cubic-clean.mo`.

## cubicclean16
- La opción de documentación (bloque 3) ya **no aparece marcada** por
  defecto en la página de limpieza.

## cubicclean15
- Opciones no agresivas (bloques 1-7) marcadas por defecto en la página
  de limpieza.

## cubicclean14
- Limpieza **síncrona** desde el asistente (nuevo comando `clean-root` +
  regla de polkit `cubic.policy`): evita generar el squashfs mientras
  la limpieza sigue borrando archivos (causa de kernel panic en ISOs
  generadas con cubicclean13).
- Bloque 8 restringido a kernels **huérfanos** (sin imagen en /boot).
- El modo `--bloques` omite los `du` intermedios (más rápido).
- Checksum rápido de la ISO vía `md5sum` en subproceso con progreso leído
  de `/proc/<pid>/io` y alternativa `/proc/<pid>/fdinfo`; respaldo en
  Python con búfer de 4 MiB.
- Barras de progreso de la página Generate ocultas hasta su paso.

## cubicclean13 y anteriores
- Página del asistente con casillas por bloque, menú contextual en la
  terminal, script cubic-clean con bloques e informe, documentación en
  español y empaquetado del .deb con sufijo de versión `+cubicclean<N>`.

## Base
- Cubic 2026.09.110-release~202609120048~ubuntu24.04.1 (PPA oficial
  `ppa:cubic-wizard/release`).