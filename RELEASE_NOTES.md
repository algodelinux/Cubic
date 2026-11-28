# Cubic + cubic-clean 17

Paquete .deb de Cubic (Custom Ubuntu ISO Creator) con la integración completa de cubic-clean, basado en la versión 2026.09.110 del PPA oficial.

## Novedades de cubicclean17

- **Soporte de traducciones** en la página "Clean up" y en el checksum de la ISO: dominio gettext `cubic-clean` con inglés como idioma fuente y **traducción al español incluida**.
- Nuevos idiomas se añaden copiando `po/cubic-clean.pot` a `po/<idioma>.po` sin tocar el código.

## Instalación

```bash
sudo apt install ./cubic_2026.09.110+cubicclean17_all.deb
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