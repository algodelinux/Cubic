# Cubic + cubic-clean 16

Paquete .deb de Cubic (Custom Ubuntu ISO Creator) con la integración completa de cubic-clean, basado en la versión 2026.09.110 del PPA oficial.

## Novedades de cubicclean16

- La opción de documentación (bloque 3) ya **no aparece marcada** por defecto en la página de limpieza; solo quedan marcadas las opciones recomendadas (bloques 1, 2, 4-7).

## Instalación

```bash
sudo apt install ./cubic_2026.09.110+cubicclean16_all.deb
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
