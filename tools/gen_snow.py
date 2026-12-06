"""Genera texturas 'nevadas' para el pasto, hojas y plantas vanilla (sobrescriben minecraft:block/*).
Fuente: tools/vanilla_src/*.png (texturas vanilla 1.20.1). Salida: assets/minecraft/textures/block."""
import os, hashlib
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'vanilla_src')
OUT = os.path.join(HERE, '..', 'src/main/resources/assets/minecraft/textures/block')
os.makedirs(OUT, exist_ok=True)


def h(name, x, y):
    return hashlib.md5(f'{name}{x},{y}'.encode()).digest()[0] / 255.0


def snow(l, name, x, y):
    v = 232 + (l - 140) * 0.3 + (h(name, x, y) - .5) * 14
    v = max(205, min(255, v))
    return (int(v - 8), int(v - 3), int(min(255, v + 8)))


def is_gray(r, g, b):
    return max(r, g, b) - min(r, g, b) < 14


def green_from_lum(l, d=1.0):
    k = l / 140.0
    return (int(52 * k * d), int(112 * k * d), int(60 * k * d))


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def frost(name, cover, base_dark=1.0):
    im = Image.open(os.path.join(SRC, name + '.png')).convert('RGBA')
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            l = (r + g + b) / 3
            base = green_from_lum(l, base_dark) if is_gray(r, g, b) else (r, g, b)
            n = h(name, x, y)
            # nieve con manchas: mas cobertura en pixeles claros (parte superior de las hojas)
            if n < cover:
                s = snow(l, name, x, y)
                base = mix(base, s, 0.92)
            px[x, y] = (*base, a)
    im.save(os.path.join(OUT, name + '.png'))


def snowy_top():
    im = Image.open(os.path.join(SRC, 'grass_block_top.png')).convert('RGBA')
    px = im.load()
    for y in range(16):
        for x in range(16):
            l = sum(px[x, y][:3]) / 3
            px[x, y] = (*snow(l, 'top', x, y), 255)
    im.save(os.path.join(OUT, 'grass_block_top.png'))


def snowy_side():
    im = Image.open(os.path.join(SRC, 'grass_block_side.png')).convert('RGBA')
    px = im.load()
    for y in range(16):
        for x in range(16):
            r, g, b, a = px[x, y]
            if g > r + 6 and g > b + 6:
                px[x, y] = (*snow(150, 'side', x, y), a)
    im.save(os.path.join(OUT, 'grass_block_side.png'))
    ov = Image.open(os.path.join(SRC, 'grass_block_side_overlay.png')).convert('RGBA')
    po = ov.load()
    for y in range(16):
        for x in range(16):
            r, g, b, a = po[x, y]
            if a:
                po[x, y] = (*snow(150, 'ov', x, y), a)
    ov.save(os.path.join(OUT, 'grass_block_side_overlay.png'))


snowy_top()
snowy_side()
for n in ('oak_leaves', 'jungle_leaves', 'acacia_leaves', 'dark_oak_leaves', 'mangrove_leaves'):
    frost(n, 0.5)
for n in ('spruce_leaves', 'birch_leaves', 'azalea_leaves', 'flowering_azalea_leaves', 'cherry_leaves'):
    frost(n, 0.45)
for n in ('grass', 'fern', 'tall_grass_top', 'tall_grass_bottom', 'large_fern_top', 'large_fern_bottom', 'vine'):
    frost(n, 0.4)
print('ok')


def icy_water(name, size):
    """Agua con aspecto helado (solo visual): azul claro translucido, con escarcha blanca en el borde de cada bloque
    (asi, donde el agua toca tierra se forma una orilla blanca) y grietas blancas."""
    im = Image.new('RGBA', (size, size))
    px = im.load()
    rim = max(2, size // 8)
    for y in range(size):
        for x in range(size):
            n = h(name, x, y)
            base = (168 + int(n * 20), 215 + int(n * 18), 247 + int(n * 8))
            a = 195 + int(n * 25)
            d = min(x, y, size - 1 - x, size - 1 - y)
            if d < rim:
                t = (rim - d) / rim            # 1 en el borde, 0 hacia dentro
                if n < 0.35 + 0.6 * t:
                    w = 238 + int(n * 17)
                    base, a = (w - 4, w, 255), 245
            elif (x * 3 + y * 2 + int(h(name + 'c', x // 4, y // 4) * 9)) % 17 == 0:
                base, a = (240, 250, 255), 235
            elif n > 0.8:
                base, a = (225, 243, 255), 225
            px[x, y] = (*base, a)
    im.save(os.path.join(OUT, name + '.png'))


icy_water('water_still', 16)
icy_water('water_flow', 32)
print('water ok')
