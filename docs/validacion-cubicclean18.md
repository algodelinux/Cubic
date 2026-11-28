# Validación de cubicclean18 en Ubuntu real

Guía paso a paso para comprobar en tu equipo que la traducción del CLI
(`cubic-clean`) y de la GUI funcionan correctamente. La sección de
traducción del CLI usa gettext nativo de bash, que no se pudo validar de
punta a punta en el sandbox de desarrollo por falta de infraestructura de
locales; estas pruebas lo confirman en 10 minutos.

Si algo falla, abre un issue en
https://github.com/algodelinux/Cubic/issues indicando qué punto y pegando
la salida del comando.

## 0. Instalar el paquete

Descarga el `.deb` de
https://github.com/algodelinux/Cubic/releases/tag/cubicclean18 e instala:

```bash
sudo apt install ./cubic_2026.09.110-release~202609120048~ubuntu24.04.1+cubicclean18_all.deb
```

## 1. Comprobaciones previas (2 minutos)

```bash
# El bash del sistema tiene NLS (si existe este archivo, bash traduce
# sus propios mensajes y $"..." funciona):
ls /usr/share/locale/es/LC_MESSAGES/bash.mo

# msgfmt disponible (para la prueba del catálogo en inglés):
which msgfmt || sudo apt install gettext
```

Si el primer comando no encuentra nada, tu bash puede estar compilado
sin NLS: anótalo, porque invalidaría la vía del CLI (la GUI no se ve
afectada).

## 2. CLI: salida normal en español (sin catálogo activo)

```bash
bash /usr/share/cubic/commands/cubic-clean --ayuda
```

Debe mostrar la ayuda completa en español, idéntica a versiones
anteriores. Prueba también:

```bash
bash /usr/share/cubic/commands/cubic-clean --bloques=99   # "Bloque desconocido: 99 (usa --ayuda)"
```

## 3. CLI: activación real de una traducción (la prueba clave)

Creamos un catálogo **en inglés de prueba** con dos mensajes y comprobamos
que bash lo usa:

```bash
cat > /tmp/test-en.po << 'EOF'
msgid ""
msgstr "Content-Type: text/plain; charset=UTF-8\n"

msgid "Uso:"
msgstr "Usage:"

msgid "Bloques:"
msgstr "Blocks:"
EOF

sudo msgfmt -o /usr/share/cubic/commands/locale/en/LC_MESSAGES/cubic-clean.mo /tmp/test-en.po

LANG=en_US.UTF-8 LANGUAGE=en bash /usr/share/cubic/commands/cubic-clean --ayuda
```

**Resultado esperado:** las líneas "Usage:" y "Blocks:" en inglés; el
resto en español (solo tradujimos dos mensajes).

Prueba también el fallback sin catálogo:

```bash
LANG=C LANGUAGE= bash /usr/share/cubic/commands/cubic-clean --ayuda
```

Debe salir todo en español (literal).

**Limpieza** (importante: deja el sistema como estaba):

```bash
sudo rm /usr/share/cubic/commands/locale/en/LC_MESSAGES/cubic-clean.mo
```

## 4. CLI dentro del entorno virtual de Cubic

Abre Cubic con un proyecto existente, ve a la página *Customize* y en la
terminal escribe:

```bash
cubic-clean --ayuda
```

Debe salir la ayuda en español. Si tu sistema está en otro idioma y has
generado un catálogo para él, puedes forzar el locale dentro de la
terminal con:

```bash
export LANG=es_ES.UTF-8
cubic-clean --ayuda
```

Aquí el script lee el catálogo de `/usr/local/share/cubic-commands/locale`
(el directorio de comandos del host montado por `start-console`). Puedes
comprobarlo con:

```bash
ls /usr/local/share/cubic-commands/locale/es/LC_MESSAGES/
```

## 5. GUI: página "Clean up"

Con el sistema en español (`Configuración → Región e idioma`), abre el
asistente de Cubic hasta la página "Clean up": los títulos, los nueve
bloques y los mensajes de estado deben estar en español (cubicclean17+).

Prueba una limpieza pequeña (por ejemplo, solo el bloque 1) y confirma:

- El mensaje "Limpiando el sistema de archivos personalizado..." aparece.
- Al terminar: "Limpieza completada. Liberados aproximadamente N MB."
- El asistente no continúa hasta que la limpieza acaba.

## 6. Resumen de resultados

Con estos seis pasos cubres: instalación, bash con NLS, salida en
español sin catálogo, activación real de traducción (y su limpieza),
lectura del catálogo dentro del entorno virtual y GUI en español.

| Prueba | Comando/paso | ¿OK? |
|---|---|---|
| bash con NLS | `ls /usr/share/locale/es/LC_MESSAGES/bash.mo` | ☐ |
| Ayuda en español | `cubic-clean --ayuda` | ☐ |
| Traducción activa | catálogo `en` de prueba + `LANGUAGE=en` | ☐ |
| Fallback sin catálogo | `LANG=C` | ☐ |
| Entorno virtual | terminal de Customize | ☐ |
| GUI en español | página "Clean up" | ☐ |

Gracias por validar. Cualquier resultado (verde o rojo) es útil: abre un
issue con la tabla cumplimentada.