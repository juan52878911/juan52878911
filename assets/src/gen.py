# -*- coding: utf-8 -*-
"""Genera banner.svg. Todo pixel: ni un <text>, ni una font-family."""
import random
from font import F5x7, G8, lit

random.seed(1337)

W, H = 1000, 480
BG    = '#0a0e0a'
GREEN = '#00cd00'
BGRN  = '#23d18b'
AMBER = '#e5e510'
CYAN  = '#00cdcd'
MAG   = '#bc3fbc'
RED   = '#cd3131'
WHITE = '#e5e5e5'
DIM   = '#2d5a2d'
GREY  = '#54665a'

# El render corre UNA vez y se congela (fill="freeze"). Solo vuelve a correr si
# se recarga la pagina. Lo unico que sigue en bucle es el bloom y el ambiente CRT.
DUR = '6s'
ONCE = f'dur="{DUR}" fill="freeze"'
LOOP = 'repeatCount="indefinite"'

defs, body = [], []
_seen = {}


def glyph_path(spec):
    """Bitmap -> path de 1 unidad por pixel.

    Fusiona runs horizontales y luego apila filas identicas en un solo rectangulo:
    menos nodos y, sobre todo, sin costuras de antialiasing entre filas.
    """
    rows = spec.split('|')
    runs = []                       # por fila: [(x, ancho), ...]
    for r in rows:
        row, x = [], 0
        while x < len(r):
            if r[x] == '#':
                n = 0
                while x + n < len(r) and r[x + n] == '#':
                    n += 1
                row.append((x, n))
                x += n
            else:
                x += 1
        runs.append(row)

    d, y = [], 0
    while y < len(runs):
        h = 1
        while y + h < len(runs) and runs[y + h] == runs[y]:
            h += 1
        for (x, n) in runs[y]:
            d.append(f'M{x} {y}h{n}v{h}h-{n}z')
        y += h
    return ''.join(d)


def gid(key, spec):
    """Registra el glifo en <defs> una sola vez y devuelve su id."""
    if key not in _seen:
        _id = 'g%d' % len(_seen)
        _seen[key] = _id
        defs.append(f'<path id="{_id}" d="{glyph_path(spec)}"/>')
    return _seen[key]


def use(key, spec, x, y, s, extra=''):
    return f'<use href="#{gid(key,spec)}" transform="translate({x} {y}) scale({s})"{extra}/>'


def use_anim(key, spec, x, y, s, children, attrs=''):
    return (f'<use href="#{gid(key,spec)}" transform="translate({x} {y}) scale({s})"'
            f'{attrs}>{children}</use>')


def mix(c1, c2, k):
    a = [int(c1[i:i+2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i+2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(a[i] + (b[i] - a[i]) * k) for i in range(3))


def ramp(k):
    """Rampa de fosforo a traves del nombre: verde -> verde brillante -> cian."""
    return mix(GREEN, BGRN, k / 0.55) if k < 0.55 else mix(BGRN, CYAN, (k - 0.55) / 0.45)


def text(txt, x, y, s, fill, extra='', cls=''):
    """Una linea de texto = un <g> de <use>, uno por caracter."""
    out = []
    for i, ch in enumerate(txt.upper()):
        if ch == ' ' or ch not in F5x7:
            continue
        out.append(use('t' + ch, F5x7[ch], x + i * 6 * s, y, s))
    c = f' class="{cls}"' if cls else ''
    return f'<g fill="{fill}"{c}{extra}>' + ''.join(out) + '</g>'


def twidth(txt, s):
    return (len(txt) * 6 - 1) * s


# ============================================================ marco terminal
# Los tramos rectos de - y | son rectangulos (identicos pixel a pixel a repetir
# el glifo); solo las esquinas usan el glifo real de la tabla.
FX, FY, FW, FH, C = 8, 8, 984, 464, 12
P = C / 8.0                      # 1 pixel de glifo = 1.5 unidades
body.append(f'<g fill="{DIM}" opacity=".9">')
body.append(f'<rect x="{FX+C}" y="{FY+3*P}" width="{FW-2*C}" height="{2*P}"/>')
body.append(f'<rect x="{FX+C}" y="{FY+FH-C+3*P}" width="{FW-2*C}" height="{2*P}"/>')
body.append(f'<rect x="{FX+3*P}" y="{FY+C}" width="{2*P}" height="{FH-2*C}"/>')
body.append(f'<rect x="{FX+FW-C+3*P}" y="{FY+C}" width="{2*P}" height="{FH-2*C}"/>')
body.append(use('tl', G8['tl'], FX, FY, P))
body.append(use('tr', G8['tr'], FX+FW-C, FY, P))
body.append(use('bl', G8['bl'], FX, FY+FH-C, P))
body.append(use('br', G8['br'], FX+FW-C, FY+FH-C, P))
body.append('</g>')

# etiqueta incrustada en el borde superior
lbl = 'ASCCI.SYS'
lw = twidth(lbl, 2)
body.append(f'<rect x="{FX+34}" y="{FY}" width="{lw+16}" height="14" fill="{BG}"/>')
body.append(text(lbl, FX+42, FY+1, 2, BGRN))


# ================================================== linea de prompt + cursor
PROMPT = 'ASCCI@LABS:~$ ./RENDER --NAME'
py = 44
body.append(f'<g clip-path="url(#clipPrompt)">')
body.append(text('ASCCI@LABS', 40, py, 2, BGRN))
body.append(text(':', 40 + 10*12, py, 2, GREY))
body.append(text('~', 40 + 11*12, py, 2, CYAN))
body.append(text('$ ./RENDER --NAME', 40 + 12*12, py, 2, GREY))
body.append('</g>')
defs.append(
    f'<clipPath id="clipPrompt"><rect x="40" y="{py-2}" width="0" height="18">'
    f'<animate attributeName="width" values="0;{twidth(PROMPT,2)};{twidth(PROMPT,2)}"'
    f' keyTimes="0;.08;1" {ONCE}/></rect></clipPath>')
# cursor: bloque solido que sigue al tipeo y se queda parpadeando al final
body.append(f'<g fill="{BGRN}"><rect x="0" y="{py}" width="10" height="14" class="blink">'
            f'<animate attributeName="x" values="40;{40+twidth(PROMPT,2)+4};{40+twidth(PROMPT,2)+4}"'
            f' keyTimes="0;.08;1" {ONCE}/></rect></g>')


# ============================== NOMBRE EN CODIGO ASCII (el bloque principal)
# Cada pixel de la letra 5x7 se dibuja como un caracter de la tabla ASCII.
# Los caracteres entran dispersos como iconos y se transforman en bloque solido.
NAME = 'ASCCI'
PA = 3.0                          # 1 pixel de glifo = 3 unidades -> celda 24
CELL = 8 * PA
cols = len(NAME) * 5 + (len(NAME) - 1)
AX = (W - cols * CELL) / 2
AY = 76

NOISE = ['heart', 'diamond', 'club', 'spade', 'bullet', 'circle',
         'note', 'lightsh', 'medsh', 'darksh', 'sun', 'updown']
HUES = [GREEN, BGRN, CYAN, AMBER, MAG]

cells = []
for li, ch in enumerate(NAME):
    for (px, py_) in lit(F5x7[ch]):
        cells.append((li * 6 + px, py_))
random.shuffle(cells)

body.append('<g>')
for i, (cx, cy) in enumerate(cells):
    hx = AX + cx * CELL
    hy = AY + cy * CELL
    dx = random.uniform(-460, 460)
    dy = random.uniform(-190, 210)
    a = 0.10 + (i / len(cells)) * 0.22        # aparece (disperso)
    b = a + 0.11                              # llega a su sitio
    nz = random.choice(NOISE)
    body.append(f'<g opacity="0">')
    body.append(
        f'<animate attributeName="opacity" values="0;0;1;1"'
        f' keyTimes="0;{a:.3f};{a+0.02:.3f};1" {ONCE}/>')
    body.append(
        f'<g transform="translate({dx:.1f} {dy:.1f})">'
        f'<animateTransform attributeName="transform" type="translate"'
        f' values="{dx:.1f},{dy:.1f};{dx:.1f},{dy:.1f};0,0;0,0"'
        f' keyTimes="0;{a:.3f};{b:.3f};1" calcMode="spline"'
        f' keySplines="0 0 1 1;.16 .9 .3 1;0 0 1 1" {ONCE}/>')
    fade = (f'<animate attributeName="opacity" values="1;1;0;0"'
            f' keyTimes="0;{b-0.03:.3f};{b+0.01:.3f};1" {ONCE}/>')
    rise = (f'<animate attributeName="opacity" values="0;0;1;1"'
            f' keyTimes="0;{b-0.03:.3f};{b+0.01:.3f};1" {ONCE}/>')
    # icono de la tabla, color ANSI al azar -> se disuelve
    body.append(use_anim(nz, G8[nz], hx, hy, PA, fade,
                         f' fill="{random.choice(HUES)}"'))
    # bloque solido, color por columna -> aparece
    body.append(use_anim('full', G8['full'], hx, hy, PA, rise,
                         f' fill="{ramp(cx / (cols - 1))}"'))
    body.append('</g></g>')
body.append('</g>')

# --- capa de bloom -------------------------------------------------------
# Copia estatica del nombre ya ensamblado, desenfocada y en modo aditivo.
# Aparece cuando el render termina y se queda respirando en bucle: es lo unico
# que sigue vivo una vez congelada la animacion.
BL_IN = 0.86
body.append(f'<g filter="url(#bloom)" opacity="0" style="mix-blend-mode:screen">')
body.append(f'<animate attributeName="opacity" values="0;0;.55"'
            f' keyTimes="0;{BL_IN};1" {ONCE}/>')
body.append(f'<animate attributeName="opacity" values=".55;.95;.55" dur="3.6s"'
            f' begin="{DUR}" {LOOP}/>')
for (cx, cy) in cells:
    body.append(use('full', G8['full'], AX + cx * CELL, AY + cy * CELL, PA,
                    f' fill="{ramp(cx / (cols - 1))}"'))
body.append('</g>')


# ======================================================= bloque inferior
def line(txt, y, s, fill, t0):
    """Linea que se revela con un clip animado (efecto de tipeo) y se queda."""
    x = (W - twidth(txt, s)) / 2
    cid = 'cl%d' % len(defs)
    defs.append(
        f'<clipPath id="{cid}"><rect x="{x-2}" y="{y-2}" width="0" height="{7*s+4}">'
        f'<animate attributeName="width" values="0;0;{twidth(txt,s)+4};{twidth(txt,s)+4}"'
        f' keyTimes="0;{t0:.2f};{t0+0.05:.2f};1" {ONCE}/></rect></clipPath>')
    body.append(f'<g clip-path="url(#{cid})">{text(txt, x, y, s, fill)}</g>')
    return x


line('JUAN PABLO BEDOYA', 272, 3, WHITE, .46)
line('SENIOR BACKEND & AI SYSTEMS ENGINEER', 306, 2, CYAN, .53)

# fila de iconos de la tabla ASCII
ICONS = [('heart', RED), ('diamond', MAG), ('club', GREEN), ('spade', CYAN),
         ('smiley', AMBER), ('note', MAG), ('sun', AMBER), ('right', GREEN),
         ('updown', CYAN), ('bullet', WHITE), ('circle', GREEN), ('darksh', DIM)]
IS = 2.5
IW = 8 * IS + 10
ix0 = (W - (len(ICONS) * IW - 10)) / 2
for k, (name, col) in enumerate(ICONS):
    t = .60 + k * 0.008
    body.append(
        f'<g fill="{col}" opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1"'
        f' keyTimes="0;{t:.3f};{t+0.02:.3f};1" {ONCE}/>'
        + use(name, G8[name], ix0 + k * IW, 340, IS) + '</g>')

line('JAVA  PYTHON  RUST  GRPC  PROXMOX  K3S  QISKIT', 378, 2, GREEN, .71)
line('OWN THE METAL. SHIP THE SYSTEM.', 412, 2, AMBER, .78)

# barra de estado inferior, hecha con medio-bloque
body.append(f'<g fill="{DIM}" opacity=".55">')
for k in range(0, 40):
    body.append(use('half_b', G8['half_b'], 320 + k * 9, 444, 1.125))
body.append('</g>')


# ============================================================== ensamblado
extra_defs = f'''
<radialGradient id="phos" cx=".5" cy=".42" r=".62">
  <stop offset="0%" stop-color="#0e2a14"/>
  <stop offset="100%" stop-color="{BG}"/>
</radialGradient>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
  <rect width="4" height="2" fill="#000" fill-opacity=".15"/>
</pattern>
<radialGradient id="halo">
  <stop offset="0%" stop-color="{GREEN}" stop-opacity=".30"/>
  <stop offset="60%" stop-color="{GREEN}" stop-opacity=".08"/>
  <stop offset="100%" stop-color="{GREEN}" stop-opacity="0"/>
</radialGradient>
<radialGradient id="vig" cx=".5" cy=".5" r=".75">
  <stop offset="55%" stop-color="#000" stop-opacity="0"/>
  <stop offset="100%" stop-color="#000" stop-opacity=".55"/>
</radialGradient>
<filter id="bloom" x="-25%" y="-60%" width="150%" height="220%">
  <feGaussianBlur stdDeviation="7" result="b1"/>
  <feGaussianBlur in="SourceGraphic" stdDeviation="18" result="b2"/>
  <feMerge><feMergeNode in="b2"/><feMergeNode in="b1"/><feMergeNode in="b1"/></feMerge>
</filter>
<clipPath id="scr"><rect width="{W}" height="{H}" rx="10"/></clipPath>
<style>
  @keyframes blink {{ 0%,49% {{opacity:1}} 50%,100% {{opacity:0}} }}
  .blink {{ animation: blink 1.06s steps(1) infinite }}
</style>'''

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
       f'viewBox="0 0 {W} {H}" role="img" shape-rendering="crispEdges" '
       f'aria-label="ASCCI - Juan Pablo Bedoya - Senior Backend and AI Systems Engineer">']
svg.append('<defs>' + extra_defs + ''.join(defs) + '</defs>')
svg.append(f'<g clip-path="url(#scr)">')
svg.append(f'<rect width="{W}" height="{H}" fill="url(#phos)"/>')
# resplandor de fosforo detras del nombre
svg.append(f'<ellipse cx="{W/2}" cy="162" rx="440" ry="150" fill="url(#halo)" opacity=".8">'
           f'<animate attributeName="opacity" values=".5;1;.5" dur="5s"'
           f' repeatCount="indefinite"/></ellipse>')
svg.extend(body)
# scanlines a la deriva + vineta + parpadeo CRT
svg.append(f'<g><animateTransform attributeName="transform" type="translate"'
           f' values="0,0;0,4" dur="1.1s" repeatCount="indefinite"/>'
           f'<rect x="0" y="-4" width="{W}" height="{H+8}" fill="url(#scan)"/></g>')
svg.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
svg.append(f'<rect width="{W}" height="{H}" fill="{GREEN}" opacity="0">'
           f'<animate attributeName="opacity" values="0;.035;0;0;.02;0;0"'
           f' keyTimes="0;.03;.06;.55;.58;.61;1" dur="7s" {LOOP}/></rect>')
svg.append('</g></svg>')

out = '\n'.join(svg)
import sys, pathlib
dest = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'banner.svg')
dest.write_text(out, encoding='utf-8')
print(f'{dest}  {len(out)/1024:.1f} KB  |  {len(_seen)} glifos  |  {out.count("<use")} usos')
