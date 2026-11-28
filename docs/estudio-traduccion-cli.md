# Estudio: traducción del CLI `cubic-clean`

Estado del estudio: **completado**. Traducción del CLI: **IMPLEMENTADA en
cubicclean18** siguiendo la Opción A de este documento (validación en
Ubuntu real pendiente: sigue la guía paso a paso en
[docs/validacion-cubicclean18.md](validacion-cubicclean18.md)).
Este documento resume el análisis técnico, las opciones y el plan recomendado
para añadir traducciones al script de terminal `cubic-clean` (bash).

---

## 1. Contextos de ejecución de `cubic-clean`

El script se ejecuta en tres contextos distintos, y eso condiciona todo:

| Contexto | Mecanismo | ¿Ve el usuario los mensajes? | ¿`.mo` del host visible? |
|---|---|---|---|
| A. Terminal de la página *Customize* | `systemd-nspawn` (vía `start-console`), que monta en **solo lectura** el directorio de comandos del host en `/usr/local/share/cubic-commands` | **Sí** (interactivo) | **Sí**, a través de ese montaje |
| B. Asistente (página "Clean up") | `pkexec clean-root` → `chroot` limpio, con el script inyectado por stdin | **No**: el asistente solo busca el patrón `aprox. (\d+) MB` con una regex independiente del idioma | No |
| C. Manual en el host | Directo, sin chroot (pruebas/desarrollo) | Sí | Sí |

**Consecuencias clave:**

- Solo el **contexto A** necesita traducción: es el único en el que una persona
  lee los mensajes.
- En el contexto A, todo el directorio `/usr/share/cubic/commands/` del host
  ya está montado dentro del entorno virtual. Si el `.mo` viaja **junto al
  script** (por ejemplo en `commands/locale/`), el entorno virtual lo ve
  automáticamente en `/usr/local/share/cubic-commands/locale/`. **No hace
  falta tocar `start-console` ni modificar el rootfs.**
- La GUI (dominio `cubic-clean` de Python/gettext) ya está traducida desde
  cubicclean17 y es independiente de este estudio.

## 2. Restricciones de diseño

1. **Sin dependencias dentro del rootfs**: el sistema de archivos que se está
   limpiando puede no tener `gettext`, ni locales generados, ni siquiera un
   locale que no sea `C`. La solución no puede exigir nada del rootfs.
2. **Fallback seguro**: si no hay traducción disponible (locale `C`, idioma
   sin `.po`, bash sin NLS), el script debe funcionar exactamente igual que
   ahora, mostrando los literales.
3. **El bloque 4 no interfiere**: nuestro propio bloque 4 purga los locales
   del *rootfs* que no sean `es*`/`en*`, pero el `.mo` propuesto vive en el
   host (viaja con el paquete `cubic`), no en el rootfs, así que sobrevive.
4. **Variables fuera del msgid**: en bash, `$"..."` traduce la cadena literal;
   cualquier `$variable` debe quedar fuera del msgid. El script actual tiene
   **16 interpolaciones** (`$(peso_ahorrado)`, `$TOTAL`, prompts de `read -p`,
   nombres de paquete...), que obligarían a partir los mensajes en fragmentos
   (`$"OK. Ahorrado aprox: " "$MB" $" MB"`).

## 3. Opciones analizadas

### Opción A: gettext nativo de bash (`$"..."`) — **recomendada**

Bash incorpora su propia implementación de gettext (intl): las cadenas
`$"texto"` se buscan en el catálogo indicado por `TEXTDOMAIN` y
`TEXTDOMAINDIR`, usando el locale del entorno. No requiere el binario
`gettext` ni ningún paquete extra dentro del rootfs: el catálogo se lee desde
el directorio montado del host.

Diseño propuesto:

- Idioma fuente: **español** (mantener los literales actuales como msgid:
  cero cambio visible para usuarios en español; otros idiomas se traducen
  desde el español). La alternativa (inglés fuente + `es.po`) obligaría a
  reescribir los ~30 mensajes y añadir el `.po` español desde el día 1.
- Envolver los mensajes visibles en `$"..."` y separar las 16 interpolaciones.
- Al inicio del script: exportar `TEXTDOMAIN=cubic-clean` y
  `TEXTDOMAINDIR` con detección: `/usr/local/share/cubic-commands/locale`
  (contexto A) o `/usr/share/cubic/commands/locale` (host).
- Compilar `po/*.po` también a `overlay/usr/share/cubic/commands/locale/`
  durante `build-deb.sh` (además de `/usr/share/locale` para la GUI).
- Detalle importante: bash lee el catálogo **al arrancar**, con el locale del
  entorno. En el entorno virtual de Cubic, el locale procede del rootfs;
  si es `C`, no habrá traducción (comportamiento seguro). Si se quiere
  forzar, el usuario puede hacer `export LANG=es_ES.UTF-8` en la terminal de
  *Customize*; se puede documentar.

Pros: estándar gettext (reutiliza `po/` y el flujo de contribución), sin
dependencias, fallback trivial (si no hay catálogo, `$"x"` devuelve `x`).
Contras: bash debe compilarse con NLS (es lo habitual en Ubuntu, que incluye
sus propias traducciones de bash, pero no todos los bash del mundo); los
mensajes con variables quedan fragmentados.

### Opción B: binario `gettext` / `eval_gettext` — descartada

`eval_gettext` resuelve elegantemente las variables, pero exige el paquete
`gettext` instalado **dentro del rootfs**, y no podemos garantizarlo.
Rompe la restricción 1.

### Opción C: tabla propia de mensajes — alternativa viable

Función `msg()` que busca el texto en un fichero sourced
(`commands/translations/es.sh` con `msg_['OK. Ahorrado aprox: ']='…'`).
Ventajas: funciona incluso con locale `C` y con bash sin NLS; control total;
el fichero viaja con el script igual que en la opción A. Desventajas: no es
gettext estándar (aunque se puede *generar* el `.sh` desde `po/*.po` en
`build-deb.sh`), y habría que mantener un mecanismo propio.

**Recomendación:** Opción A como diseño principal, documentando la opción C
como plan B si al validar en Ubuntu real apareciera algún bash problemático.

## 4. Resultados del experimento en sandbox

Se construyó un `.mo` de prueba y se intentó validar `$"..."` con
`TEXTDOMAIN`/`TEXTDOMAINDIR` en el sandbox:

- El sandbox **no tiene infraestructura de i18n** (sin charmaps, sin locales
  `es`, `localedef` no funcional), y su bash parece compilado sin NLS: la
  traducción no llegó a activarse, **no por un fallo del diseño sino del
  entorno de pruebas**.
- Sí se validó de punta a punta el formato `.mo` y el pipeline
  `po → mo → gettext` con el dominio `cubic-clean` (GUI), incluido el
  fallback a inglés.
- La validación de `$"..."` debe hacerse **en un Ubuntu real**; la checklist
  está en la sección 6.

## 5. Plan de implementación (ejecutado en cubicclean18)

1. Envolver los mensajes visibles de `cubic-clean` en `$"..."` (español
   fuente), separando las 16 interpolaciones.
2. Añadir al inicio del script la detección de `TEXTDOMAINDIR` (contexto A
   vs host).
3. `build-deb.sh`: compilar también a
   `overlay/usr/share/cubic/commands/locale/<lang>/LC_MESSAGES/cubic-clean.mo`.
4. Actualizar `po/cubic-clean.pot` con los msgid nuevos del CLI (los msgid
   serían españoles; documentarlo en `CONTRIBUTING.md`).
5. Documentar en `README.md` que el CLI se traduce solo en el contexto
   interactivo y que puede requerir `LANG=es_ES.UTF-8` en la terminal.
6. Probar en Ubuntu real (checklist siguiente) y publicar cubicclean18.

## 6. Checklist de validación en Ubuntu real

- [ ] `dpkg -s gettext | grep Status` en el host (solo para `msgfmt`, no para
      el runtime del script).
- [ ] Confirmar que el bash del host tiene NLS:
      `ls /usr/share/locale/es/LC_MESSAGES/bash.mo` (si existe, bash traduce
      sus propios mensajes y `$"..."` funciona).
- [ ] Con el paquete instalado, abrir la terminal de *Customize* y ejecutar
      `cubic-clean --ayuda`: debe salir en español (literal) siempre.
- [ ] `TEXTDOMAIN=cubic-clean TEXTDOMAINDIR=/usr/share/cubic/commands/locale
      LANG=es_ES.UTF-8 bash /usr/share/cubic/commands/cubic-clean --informe`
      con un `.mo` de otro idioma de prueba: debe salir traducido.
- [ ] Repetir dentro del entorno virtual (`/usr/local/bin/cubic-clean`).
- [ ] Sin `.mo` y con locale `C`: salida idéntica a la actual.
- [ ] La página "Clean up" del asistente sigue funcionando (la regex
      `aprox. (\d+) MB` no cambia) y la versión cubicclean17 de la GUI sigue
      traduciéndose.