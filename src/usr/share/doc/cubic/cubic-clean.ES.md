# cubic-clean: limpieza del sistema de archivos personalizado

`cubic-clean` es una utilidad integrada en Cubic que limpia el sistema de
archivos del entorno virtual para reducir el tamaño de la ISO final.
Elimina cachés de APT, logs, documentación, locales, kernels huérfanos,
revisiones antiguas de snaps y otros archivos residuales.

## Formas de usarlo

1. **Ventana del asistente "Clean up"**: al pulsar Next en la página
   "Customize" se muestra la página de limpieza, con las opciones
   **recomendadas ya marcadas por defecto** (bloques 1, 2, 4, 5, 6 y 7).
   La opción de documentación (bloque 3) **no aparece marcada** por
   defecto, porque eliminarla es irreversible en el sistema instalado;
   los bloques 8 y 9 también quedan sin marcar. Al pulsar Next, la
   limpieza se ejecuta de forma **síncrona** (el asistente espera a que
   termine) mediante `pkexec` y el comando auxiliar `clean-root`, que
   aplica los bloques con `chroot` al sistema de archivos del proyecto.
   La página muestra el resultado y los MB liberados.

2. **Menú contextual de Cubic**: en la página "Customize", con la consola
   del entorno virtual en marcha, clic derecho en el terminal y elegir
   "Clean up the customized file system (cubic-clean)". Ejecuta el modo
   interactivo dentro del entorno virtual.

3. **Manualmente, dentro del terminal de Cubic**:

   ```
   bash /usr/local/share/cubic-commands/cubic-clean [opciones]
   ```

## Modos de ejecución

| Comando | Descripción |
|---|---|
| `cubic-clean` | Interactivo: pregunta antes de cada bloque |
| `cubic-clean --bloques=LISTA` | Ejecuta solo los bloques indicados (ej: `1,2,5`) |
| `cubic-clean --todos` | Ejecuta los bloques 1-9 sin preguntar |
| `cubic-clean --informe` | No borra nada: analiza y muestra dónde está el peso |
| `cubic-clean --ayuda` | Muestra la ayuda |

## Bloques

**Recomendados (1, 2, 4-7, marcados por defecto en el asistente):**

1. Caché de APT, listas de paquetes y `apt autoremove`.
2. Logs antiguos y archivos temporales de `/tmp` y `/var/tmp`.
4. Locales excepto `es*` y `en*`.
5. Cachés de Python (`__pycache__`, `*.pyc`): se regeneran solas.
6. Cachés de pip y npm.
7. Purga de apport y whoopsie (informes de error de Ubuntu).

**Sin marcar por defecto:**

3. Documentación: `/usr/share/doc`, `man`, `groff` e `info` (se pierde
   `man`; irreversible en el sistema instalado).
8. Kernels **huérfanos**: solo se purgan kernels cuya versión **no tiene**
   imagen (`vmlinuz-*` o `initrd.img-*`) en `/boot`. Los kernels con
   imagen de arranque **nunca** se eliminan, de modo que la ISO siempre
   conserva el kernel con el que arranca.
9. Revisiones antiguas de snaps y caché de snapd (agresivo).

**Solo modo interactivo (10 y 11):**

10. Firmware de hardware no usado (requiere decisión manual).
11. Iconos, temas y fondos no usados (con revisión manual).

## Advertencias importantes

- La limpieza del asistente es síncrona: el asistente no continúa hasta
  que termina, lo que garantiza que el squashfs se genera con el
  sistema de archivos ya limpio y consistente.
- El bloque 8 no elimina ningún kernel con imagen en `/boot`.
- El bloque 9 puede afectar a instaladores que dependan de los snaps del
  seed de Ubuntu (Ubuntu Desktop los usa).
- La documentación eliminada (bloque 3) no se recupera en el sistema
  instalado: se pierde la ayuda `man`.

## Mejoras de rendimiento en la página Generate

- El cálculo del checksum de la ISO usa `md5sum` en un subproceso y reporta
  el progreso leyendo los contadores de E/S del proceso (`/proc/<pid>/io`,
  con alternativa vía `/proc/<pid>/fdinfo`); si no está disponible, usa el
  método en Python con búfer de 4 MiB.
- Todas las barras de progreso de la página Generate permanecen ocultas
  hasta que comienza su paso correspondiente, y se ocultan al terminar
  (correctamente o con error).

## Recomendación final

En la página "Generate" de Cubic, elige compresión **XZ** para maximizar
el ahorro de tamaño en la ISO final.

## Restaurar Cubic a su estado original

Para eliminar esta integración, reinstala el paquete original del PPA
`ppa:cubic-wizard/release`:

```
sudo apt install --allow-downgrades cubic=2026.09.110-release~202609120048~ubuntu24.04.1
```