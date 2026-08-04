# Hostear la animación en tu propio servidor

El banner por defecto vive en este repo (`assets/banner.svg`) y GitHub lo renderiza con
ruta relativa. Eso es lo más liviano: cero procesos, cero latencia, cero mantenimiento.

Sirve desde tu servidor **solo si quieres datos vivos** (uptime real, carga del edge,
último commit, estado del túnel). Aquí está cómo.

---

## Cómo está hecho el banner

No lo edites a mano — se genera:

```bash
cd assets/src && python3 gen.py ../banner.svg
```

- `src/font.py` — dos bitmaps hechos a mano: una fuente **5×7** para el texto y ~31
  glifos **8×8** de la tabla ASCII extendida (♥ ♦ ♣ ♠ ☺ ♪ ☼ ► ░ ▒ ▓ █ ┌ ┐ └ ┘ …).
  Cada glifo es una matriz de `#` y `.`.
- `src/gen.py` — convierte cada bitmap en un `<path>` (fusiona runs horizontales y
  apila filas idénticas, así no quedan costuras de antialiasing), lo registra una sola
  vez en `<defs>` y lo instancia con `<use>`.

Resultado: **ni un `<text>`, ni una `font-family`, ni un `<script>`** en todo el SVG.
Se ve idéntico en cualquier navegador y sistema, que es justo lo que GitHub necesita.

El nombre `ASCCI` son las letras 5×7 escaladas ×24: cada píxel de la letra es un
carácter de la tabla ASCII. Entran dispersos como iconos, vuelan a su sitio y se
convierten en bloque sólido `█`.

### El render corre una sola vez

La secuencia dura **6 s** y **no se repite**: cada animación usa `fill="freeze"` sin
`repeatCount`, así que al terminar cada elemento se queda con su último valor. Vuelve a
correr solo cuando el navegador carga la imagen de nuevo — es decir, al recargar o al
volver a entrar al perfil.

Lo único que sigue vivo después son cuatro animaciones en bucle, todas ambientales:

| Bucle | Qué hace |
|---|---|
| `#bloom` | Copia estática y desenfocada del nombre, en `mix-blend-mode: screen`, respirando cada 3.6 s. Entra al 86 % de la secuencia con `begin="6s"`. |
| scanlines | Deriva vertical de 1.1 s |
| halo de fósforo | Latido de 5 s detrás del nombre |
| parpadeo CRT | Destello muy tenue cada 7 s |
| cursor | Parpadeo por CSS (`@keyframes`), 1.06 s |

Para cambiar la velocidad: `DUR` en `gen.py`. Todas las marcas de tiempo son fracciones
de esa duración, así que se reescalan solas.

> ⚠️ Si añades una animación con `begin=`, recuerda que `fill="freeze"` y `begin` se
> pisan entre sí cuando dos `<animate>` tocan el mismo atributo: gana el que arrancó
> después. El bloom se apoya justo en eso — la de entrada congela en `.55` y la de
> respiración toma el control a los 6 s.

Para cambiar el texto: edita `NAME`, `PROMPT` y las llamadas a `line()` en `gen.py`.
Si usas un carácter que no está en `F5x7`, añádelo al bitmap — el generador lo ignora
en silencio si falta.

---

## Lo que GitHub permite y lo que no

GitHub pasa **toda** imagen externa por su proxy `camo.githubusercontent.com` y la sirve
dentro de un `<img>` con CSP restrictivo. En la práctica:

| | ¿Funciona? |
|---|---|
| SMIL (`<animate>`, `<animateTransform>`) | ✅ |
| CSS `@keyframes` en `<style>` embebido | ✅ |
| Filtros SVG, gradientes, `clipPath`, `mask` | ✅ |
| GIF / WebP animado | ✅ |
| `<script>` dentro del SVG | ❌ nunca ejecuta |
| Fuentes externas (Google Fonts, `@import`) | ❌ — usa familias del sistema o incrusta el WOFF en base64 |
| Imágenes externas referenciadas desde el SVG | ❌ — incrústalas como `data:` URI |
| Hover / click / cualquier interacción | ❌ es un `<img>` |

**Todo el diseño tiene que ser autocontenido en un solo archivo.**

---

## Opción A — SVG estático servido por Caddy (recomendada)

Ningún proceso nuevo. Caddy ya está corriendo; solo le agregas una ruta.

### 1. Ruta en el Caddyfile de Oracle

`/etc/caddy/Caddyfile`, dentro del bloque de `asccilabs.com`:

```caddyfile
asccilabs.com, www.asccilabs.com {
    # --- assets para el README de GitHub ---
    handle /gh/* {
        root * /var/www/gh
        header {
            Access-Control-Allow-Origin "*"
            # camo cachea agresivamente; esto le pide revalidar
            Cache-Control "public, max-age=300, must-revalidate"
            X-Content-Type-Options "nosniff"
        }
        file_server
    }

    # tu app sigue igual
    reverse_proxy 127.0.0.1:3000
}
```

`handle` va **antes** del `reverse_proxy` para que gane la ruta específica.

### 2. Crear el directorio y desplegar

```bash
ssh oracle-a1 'sudo mkdir -p /var/www/gh && sudo chown -R $USER:$USER /var/www/gh'
```

```bash
rsync -avz assets/banner.svg oracle-a1:/var/www/gh/banner.svg
```

```bash
ssh oracle-a1 'sudo caddy validate --config /etc/caddy/Caddyfile && sudo systemctl reload caddy'
```

### 3. Verificar antes de tocar el README

```bash
curl -sI https://asccilabs.com/gh/banner.svg | head -5
```

Debe responder `200` y `content-type: image/svg+xml`. Si dice `text/plain`, GitHub lo
mostrará como imagen rota — Caddy lo detecta bien por extensión, así que eso solo pasa
si renombras el archivo.

### 4. Apuntar el README

```html
<img src="https://asccilabs.com/gh/banner.svg?v=1" width="100%"/>
```

El `?v=1` es tu cache-buster: súbele el número cada vez que cambies el diseño y camo
vuelve a bajarlo de inmediato en vez de esperar el TTL.

---

## Opción B — SVG regenerado con datos vivos

Sigue siendo un archivo estático servido por Caddy — solo que un timer lo reescribe.
Cero daemons extra, que es lo que quieres.

**Ojo con el método.** Con una fuente pixel no sirve un `sed` sobre una plantilla: en
este SVG no hay ningún `<text>` que sustituir, cada letra es un `<use>` colocado en
coordenadas calculadas. Cambiar el texto significa **volver a generar**.

Por suerte eso es trivial: `gen.py` es Python puro sin dependencias, corre en cualquier
sitio con Python 3, y tarda milisegundos. Sube `assets/src/` al servidor y llámalo.

Primero, en `gen.py` añade la línea de estado leyendo variables de entorno:

```python
import os
estado = os.environ.get('BANNER_STATUS', '')
if estado:
    line(estado, 444, 1.5, DIM, .82)
```

### `/opt/gh-banner/render.sh`

```bash
#!/usr/bin/env bash
set -euo pipefail

OUT=/var/www/gh/banner.svg

# --- datos vivos (ajusta a gusto) ---
UPTIME=$(uptime -p | sed 's/^up //')
CARGA=$(cut -d' ' -f1 /proc/loadavg)
FECHA=$(date -u '+%Y-%m-%d %H:%M UTC')

# Solo A-Z 0-9 y la puntuación que exista en la fuente 5x7: el generador
# ignora en silencio cualquier otro carácter.
export BANNER_STATUS=$(printf 'EDGE UP %s . LOAD %s . %s' \
    "$UPTIME" "$CARGA" "$FECHA" | tr -cd 'A-Za-z0-9 .:&-')

cd /opt/gh-banner/src
python3 gen.py "${OUT}.tmp"
mv "${OUT}.tmp" "$OUT"   # atómico: nadie ve un archivo a medias
```

> ⚠️ El `tr -cd` no es cosmético: un `&` o un `<` crudo rompe el XML y el SVG deja de
> renderizar por completo. Filtra siempre lo que venga de una fuente externa.

### Timer de systemd

`/etc/systemd/system/gh-banner.service`:

```ini
[Unit]
Description=Render GitHub profile banner
After=network-online.target

[Service]
Type=oneshot
ExecStart=/opt/gh-banner/render.sh
```

`/etc/systemd/system/gh-banner.timer`:

```ini
[Unit]
Description=Render GitHub profile banner cada 15 min

[Timer]
OnBootSec=2min
OnUnitActiveSec=15min
Persistent=true

[Install]
WantedBy=timers.target
```

```bash
sudo systemctl daemon-reload && sudo systemctl enable --now gh-banner.timer
```

Con datos vivos baja el `max-age` en Caddy a `60` para esa ruta.

---

## Opción C — endpoint dinámico

Solo si necesitas parámetros por request (`?theme=dark`, `?repo=x`). Es un proceso más
corriendo permanentemente para algo que un `sed` cada 15 min ya resuelve. Si aun así lo
quieres, móntalo en el CT `app-noticias` y proxéalo:

```caddyfile
handle /gh/* {
    reverse_proxy 10.10.10.2:8081
}
```

Y en el handler devuelve siempre:

```
Content-Type: image/svg+xml; charset=utf-8
Cache-Control: max-age=60
```

---

## Notas de operación

- **camo cachea.** Si cambias el SVG y GitHub sigue mostrando el viejo, sube el `?v=N`.
- **Si tu servidor se cae, el README muestra una imagen rota.** Es el costo real de la
  Opción A/B frente a tener el SVG en el repo. Para un banner puramente decorativo, la
  ruta relativa del repo es estrictamente mejor.
- **Sirve el banner desde `asccilabs.com`, no desde un subdominio de una app** — así no
  acoplas tu perfil al uptime de un proyecto concreto.
- El banner pesa ~83 KB (420 `<use>` + 53 glifos en `<defs>`). Comprimido con gzip son
  **8.5 KB** (todo son `<use>` repetidos, comprime muy bien) y camo lo cachea: el
  tráfico es despreciable.
- Si alguna vez necesitas adelgazarlo, lo que más pesa son las 74 celdas animadas del
  nombre más sus 74 copias de la capa de bloom. Bajar `NAME` a menos letras o quitar la
  fase de dispersión lo reduce a la mitad.
