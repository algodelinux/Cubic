# Contribuir a Cubic + cubic-clean

¡Gracias por tu interés! Este fork acepta contribuciones de dos tipos:
**traducciones** (la vía más sencilla y la que más se agradece) y
**mejoras de código**.

## Cómo contribuir una traducción (GUI)

La interfaz del asistente usa el dominio gettext **`cubic-clean`**, con el
**inglés como idioma fuente**: un idioma sin traducción se muestra en inglés.

### 1. Crea tu fichero `.po`

```bash
# Clona el repositorio y copia la plantilla
cp po/cubic-clean.pot po/fr.po    # ejemplo: francés (código ISO 639-1)
```

Edita la cabecera de `po/fr.po`:

```po
"PO-Revision-Date: 2026-11-28 15:30+0100\n"
"Last-Translator: Tu Nombre <tu@correo>\n"
"Language: fr\n"
```

### 2. Traduce

Rellena cada `msgstr` (lo que va entre comillas tras `msgstr`) dejando el
`msgid` **intacto**: es la clave de búsqueda. Reglas importantes:

- **No traduzcas los placeholders**: cadenas como `{}` dentro de un mensaje
  (por ejemplo `Cleanup complete. Approximately {} MB freed.`) se sustituyen
  por números en tiempo de ejecución; deben aparecer también en tu
  traducción, en el lugar correcto.
- **No traduzcas términos técnicos**: `APT`, `snap`, `pkexec`, `__pycache__`,
  `*.pyc`, `cubic-clean`, nombres de paquetes (`apport`, `whoopsie`)…
- **Mensajes en varias líneas**: se traducen en el bloque multilínea
  completo; puedes redistribuir los saltos de línea a tu gusto.
- **Tono**: tratamiento de *tú* (así está traducido `es.po`), frases claras
  y concisas, sin jerga innecesaria.

### 3. Valida

```bash
msgfmt --check po/fr.po
```

Si no hay errores, listo. `msgfmt` viene en el paquete `gettext`
(`sudo apt install gettext`).

### 4. Prueba (opcional pero recomendado)

Construye el paquete y comprueba tus cadenas:

```bash
bash scripts/build-deb.sh
sudo apt install ./cubic_*_all.deb
LANGUAGE=fr cubic   # y navega hasta la página "Clean up"
```

Más rápido, sin instalar nada, probando solo el catálogo:

```bash
msgfmt -o /usr/share/locale/fr/LC_MESSAGES/cubic-clean.mo po/fr.po
LANGUAGE=fr python3 -c "from cubic.utilities import i18n; print(i18n._('Cleanup complete.'))"
```

### 5. Envía tu contribución

1. Haz un fork del repositorio.
2. Sube tu `po/<idioma>.po` en una rama.
3. Abre un Pull Request con un título tipo `i18n: add French (fr)`.
4. El CI construye el paquete automáticamente en cada PR: si pasa, la
   traducción se integra y se compila en la siguiente versión.

No hace falta tocar código Python ni el `.deb`: `build-deb.sh` detecta y
compila **todos** los `po/*.po` automáticamente.

### Si cambian las cadenas del código

`po/cubic-clean.pot` es la plantilla. Si añades o cambias cadenas en
`src/`, regenera la plantilla y avisa en el PR para que quien tenga
`po/<idioma>.po` pueda actualizarlo:

```bash
xgettext --language=Python --keyword=_ --output=po/cubic-clean.pot \
  src/usr/share/cubic/cubic/pages/clean_page.py \
  src/usr/share/cubic/cubic/pages/generate_page.py \
  src/usr/share/cubic/cubic/utilities/i18n.py
```

## Traducción del CLI `cubic-clean`

El script de terminal **también es traducible** desde cubicclean18, con dos
diferencias importantes respecto a la GUI:

- El idioma fuente del CLI es el **español**: los msgid de la sección CLI
  del `.pot` son los literales del script bash. Para traducirlos, rellena
  sus `msgstr` igual que en la GUI.
- Cada línea de la ayuda (`--ayuda`) es un msgid completo (incluye la
  numeración y el espaciado): tradúcela como una pieza y conserva el
  número inicial (`  1  ...`) al principio del msgstr.

Al compilar, `build-deb.sh` instala los catálogos en los dos sitios (GUI y
CLI) automáticamente. El diseño completo está en
[`docs/estudio-traduccion-cli.md`](docs/estudio-traduccion-cli.md).

## Contribuir código

1. Fork y rama con nombre descriptivo.
2. Los cambios al paquete van en `src/` (el árbol fuente completo que se empaqueta; ya no hay capa overlay sobre
   el Cubic oficial); los scripts de build en `scripts/`.
3. `bash scripts/build-deb.sh` debe terminar sin errores (requiere `curl`,
   `dpkg-deb`, `rsync` y `msgfmt`).
4. Los archivos ejecutables de `src/usr/share/cubic/commands/` deben
   conservar permisos `755`.
5. Abre el PR describiendo qué cambia y por qué. El CI verifica la
   construcción.

## Convenciones

- Idioma de commits: libre (español o inglés), prefijo sugerido:
  `i18n:`, `fix:`, `feat:`, `docs:`.
- Licencia: GPLv3, con créditos de PJ Singh (upstream) conservados.
- Sé amable en los PR; esto es un proyecto personal mantenido con cariño.