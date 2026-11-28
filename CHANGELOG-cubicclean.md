# Changelog cubic-clean

Historial de versiones del paquete modificado `cubic+cubicclean<N>`.

## cubicclean16 (actual)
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