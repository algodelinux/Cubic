# Cubic + cubic-clean

Fork personal de [Cubic (Custom Ubuntu ISO Creator)](https://github.com/PJ-Singh-001/Cubic)
de PJ Singh, con la integración completa de **cubic-clean**, una utilidad de
limpieza del sistema de archivos personalizado que reduce el tamaño de la ISO
final.

Basado en la versión **2026.09.110** del PPA oficial (`ppa:cubic-wizard/release`).

> **Nota**: el código fuente oficial de Cubic se mantiene en Launchpad; el
> repositorio de GitHub de upstream solo contiene el README. Este repositorio
> contiene la **capa de archivos modificados y añadidos** (`overlay/`) y un
> script que la aplica sobre el paquete oficial para construir el `.deb`
> resultante.

## Mejoras integradas (cubic-clean)

### Nueva página del asistente "Clean up"
- Al pulsar **Next** en la página *Customize* se abre una nueva página de
  limpieza, integrada en el flujo del asistente (Customize → **Clean up** →
  Prepare).
- Una casilla por bloque de limpieza, con las opciones **recomendadas
  marcadas por defecto** (bloques 1, 2, 4-7). La eliminación de documentación
  (bloque 3), kernels huérfanos (8) y snaps (9) queda **sin marcar**.
- La limpieza se ejecuta de forma **síncrona** (`pkexec` + `clean-root` +
  `chroot`): el asistente no continúa hasta que termina, garantizando que el
  squashfs se genera con el sistema de archivos estable (evita ISOs
  inconsistentes con kernel panic).
- La página informa del resultado y de los MB liberados.

### cubic-clean v3 (script de limpieza)
- Bloques: caché de APT, logs/temporales, documentación, locales, cachés de
  Python, cachés de pip/npm, apport/whoopsie, kernels huérfanos, snaps,
  firmware y temas.
- Modos: interactivo, `--bloques=LISTA`, `--todos`, `--informe`, `--ayuda`.
- El bloque de kernels solo purga kernels **huérfanos** (sin imagen
  `vmlinuz-*`/`initrd.img-*` en `/boot`); los kernels con imagen de arranque
  **nunca** se eliminan.
- Accesible también desde el menú contextual del terminal de la página
  *Customize* y manualmente dentro del entorno virtual.

### Mejoras de rendimiento en la página Generate
- Cálculo del checksum de la ISO con `md5sum` en subproceso (más rápido que
  el método en Python), con barra de progreso basada en los contadores de
  E/S del proceso (`/proc/<pid>/io`, alternativa `/proc/<pid>/fdinfo`) y
  respaldo en Python con búfer de 4 MiB.
- Todas las barras de progreso permanecen **ocultas hasta que comienza su
  paso**, y se ocultan al terminar (OK o error).

### Soporte de traducciones
- Las cadenas añadidas por cubic-clean (página "Clean up" y checksum de la
  ISO) usan el dominio gettext **`cubic-clean`**, separado del dominio de
  Cubic original, con el **inglés como idioma fuente**.
- La página del asistente aplica las traducciones al mostrarse: con el
  sistema en español, los textos de la página de limpieza aparecen en
  español; en cualquier otro idioma sin traducir se muestran en inglés.
- Las traducciones viven en `po/` (`cubic-clean.pot` es la plantilla;
  `es.po` la traducción al español) y se compilan a
  `/usr/share/locale/<idioma>/LC_MESSAGES/cubic-clean.mo` durante la
  construcción del paquete.
- Para añadir un idioma: copia `po/cubic-clean.pot` a `po/<idioma>.po`,
  traduce los `msgstr` y vuelve a construir el paquete. No hace falta
  tocar el código.
- El CLI `cubic-clean` (terminal de la página *Customize*) también es
  traducible: gettext nativo de bash (`$"..."`) con **español como
  idioma fuente**. Los catálogos se instalan junto al script
  (`commands/locale/`), que el entorno virtual ya monta, así que no se
  toca el rootfs. Sin catálogo o con locale `C`, la salida es la de
  siempre en español. Diseño y detalles en
  [docs/estudio-traduccion-cli.md](docs/estudio-traduccion-cli.md).

## Construcción del paquete

```bash
bash scripts/build-deb.sh            # cubic_...+cubicclean16_all.deb
bash scripts/build-deb.sh +miversion # sufijo personalizado
sudo apt install ./cubic_*_all.deb
```

El script descarga el paquete oficial del PPA, superpone `overlay/`,
regenera los metadatos (versión, md5sums, Installed-Size) y construye el
`.deb`. Los archivos binarios no modificados (iconos, etc.) provienen del
paquete oficial.

## Documentación de cubic-clean

Ver [`overlay/usr/share/doc/cubic/cubic-clean.ES.md`](overlay/usr/share/doc/cubic/cubic-clean.ES.md).

## Volver al Cubic original

```bash
sudo apt install --allow-downgrades cubic=2026.09.110-release~202609120048~ubuntu24.04.1
```

## Licencia

Cubic está licenciado bajo la **GPLv3**. Esta modificación se distribuye
bajo la misma licencia, con los créditos y el copyright originales
conservados en los archivos modificados. Véase
[LICENSE](https://www.gnu.org/licenses/gpl-3.0.html) y el copyright de
PJ Singh <psingh.cubic@gmail.com> en los archivos fuente.
## Contribuir

- **Añadir un idioma** es la contribución más fácil y útil: copia
  `po/cubic-clean.pot` a `po/<idioma>.po`, traduce y envía un PR. Todas
  las instrucciones están en [CONTRIBUTING.md](CONTRIBUTING.md).
- Estudio sobre la traducción del CLI (terminal):
  [docs/estudio-traduccion-cli.md](docs/estudio-traduccion-cli.md).