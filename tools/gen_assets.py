#!/usr/bin/env python3
"""Genera todos los assets/datos del mod (modelos, texturas, blockstates, recetas, loot, lang)
y el archivo Content.java. Ejecutar desde la raiz del repo:  python3 tools/gen_assets.py
Todas las texturas y modelos son ORIGINALES (voxel art propio)."""
import json, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'src/main/resources')
ASSETS = os.path.join(RES, 'assets/navidadmod')
DATA = os.path.join(RES, 'data/navidadmod')
JAVA = os.path.join(ROOT, 'src/main/java/com/ashbis/navidadmod/Content.java')
MOD = 'navidadmod'


def wj(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)


# ----------------------------------------------------------------- colores
BASE = dict(
    red='c8282b', green='2f8f46', blue='2f66c9', gold='e8b923', silver='c9cfd6', purple='7a3fc0',
    pink='f27fb0', white='f4f6f8', snow='e8eef2', gray='9aa0a6', dark_gray='3a3d42', black='17181a',
    leaf='3a9d4f', leaf_dark='24602f', orange='e8832a', brown='6b4423', tan='c9a36b', skin='f1c7a1',
    yellow='f7e23b', lime='7ed957', cyan='40d9e6', wood='8a5a2b', wood_dark='5a3a1a', flame='ffb52e',
    tabby='b5601a', glass='9fd8ff', light_blue='7fb7ff', carrot='f08a1c',
)
USED = set()


def rgb(name):
    if name.endswith('_d'):
        r, g, b = rgb(name[:-2])[:3]
        return (int(r * .72), int(g * .72), int(b * .72), 255)
    if name.endswith('_l'):
        r, g, b = rgb(name[:-2])[:3]
        return (min(255, int(r * 1.2 + 25)), min(255, int(g * 1.2 + 25)), min(255, int(b * 1.2 + 25)), 255)
    h = BASE[name]
    a = 120 if name == 'glass' else 255
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


class M:
    """Constructor de modelos de cajas con color solido."""

    def __init__(s):
        s.e = []

    def b(s, x1, y1, z1, x2, y2, z2, c, rot=None):
        s.e.append(dict(a=(x1, y1, z1), b=(x2, y2, z2), c=c, rot=rot))
        USED.add(c if not c.endswith('_d') else c)
        USED.add(c)
        return s

    def js(s, particle=None):
        tex, els = {}, []
        for e in s.e:
            k = 'c_' + e['c']
            tex[k] = f'{MOD}:block/c/{e["c"]}'
            el = {'from': list(e['a']), 'to': list(e['b']),
                  'faces': {d: {'texture': '#' + k, 'uv': [0, 0, 16, 16]} for d in
                            ('north', 'east', 'south', 'west', 'up', 'down')}}
            if e['rot']:
                o, ax, an = e['rot']
                el['rotation'] = {'origin': list(o), 'axis': ax, 'angle': an}
            els.append(el)
        first = next(k for k in tex)
        tex['particle'] = tex[particle] if particle else tex[first]
        out = {'parent': 'minecraft:block/block', 'textures': tex, 'elements': els}
        if any(e['c'] == 'glass' for e in s.e):
            out['render_type'] = 'minecraft:translucent'
        return out

    def bounds(s):
        xs1 = min(e['a'][0] for e in s.e); xs2 = max(e['b'][0] for e in s.e)
        ys1 = min(e['a'][1] for e in s.e); ys2 = max(e['b'][1] for e in s.e)
        zs1 = min(e['a'][2] for e in s.e); zs2 = max(e['b'][2] for e in s.e)
        cl = lambda v: max(0.0, min(16.0, v))
        return [cl(xs1), cl(ys1), cl(zs1), cl(xs2), cl(ys2), cl(zs2)]


# ----------------------------------------------------------------- arbol
# Perfil global del arbol (y0, y1, radio en px) sobre 64 px de alto: faldas finas y anchas + cuerpos mas angostos
GT = [(6, 9, 24), (9, 17, 20), (17, 20, 19), (20, 29, 15), (29, 32, 14), (32, 42, 11),
      (42, 45, 10), (45, 54, 7), (54, 57, 7), (57, 64, 3)]
TIERS = []
for _l in range(4):
    _t = [(0, 6, 3)] if _l == 0 else []  # tronco visible
    for (a_, b_, r_) in GT:
        lo, hi = max(a_, 16 * _l), min(b_, 16 * _l + 16)
        if lo < hi:
            _t.append((lo - 16 * _l, hi - 16 * _l, r_))
    TIERS.append(_t)


def _chunks(r):
    n = -(-2 * r // 16)
    return n, 2.0 * r / n


def leaf_elements(x_off, y0, y1, r, k=1.0, yb=0.0):
    """Hojas de abeto vanilla (tintadas) en cajas <=16 px para que el UV no se salga de la textura."""
    els = []
    n, w = _chunks(r) if k == 1.0 else (1, 2.0 * r)
    for i in range(n):
        for j in range(n):
            x1 = 8 - r + i * w; x2 = x1 + w
            z1 = 8 - r + j * w; z2 = z1 + w
            h = (y1 - y0)
            faces = {'up': [0, 0, round(w, 3), round(w, 3)], 'down': [0, 0, round(w, 3), round(w, 3)]}
            if j == 0: faces['north'] = [0, 0, round(w, 3), h]
            if j == n - 1: faces['south'] = [0, 0, round(w, 3), h]
            if i == 0: faces['west'] = [0, 0, round(w, 3), h]
            if i == n - 1: faces['east'] = [0, 0, round(w, 3), h]
            els.append({'from': [x1, y0 * k + yb, z1], 'to': [x2, y1 * k + yb, z2],
                        'faces': {f: {'texture': '#leaves', 'uv': uv, 'tintindex': 0} for f, uv in faces.items()}})
    return els


def log_box(x1, y0, z1, x2, y1, z2):
    w, d, h = x2 - x1, z2 - z1, y1 - y0
    f = lambda t, uv: {'texture': t, 'uv': uv}
    return {'from': [x1, y0, z1], 'to': [x2, y1, z2], 'faces': {
        'north': f('#log', [5, 0, 5 + w, h]), 'south': f('#log', [5, 0, 5 + w, h]),
        'east': f('#log', [5, 0, 5 + d, h]), 'west': f('#log', [5, 0, 5 + d, h]),
        'up': f('#log_top', [5, 5, 5 + w, 5 + d]), 'down': f('#log_top', [5, 5, 5 + w, 5 + d])}}


TREE_TEX = {'leaves': 'minecraft:block/spruce_leaves', 'log': 'minecraft:block/spruce_log',
            'log_top': 'minecraft:block/spruce_log_top', 'planks': 'minecraft:block/dark_oak_planks',
            'particle': 'minecraft:block/spruce_log'}


def tree_layer(l):
    els = [log_box(5, 0, 5, 11, 16, 11)]
    if l == 0:
        els.append({'from': [3.5, 0, 3.5], 'to': [12.5, 1.5, 12.5], 'faces': {
            d: {'texture': '#planks', 'uv': [0, 0, 9, 1.5] if d not in ('up', 'down') else [0, 0, 9, 9]}
            for d in ('north', 'south', 'east', 'west', 'up', 'down')}})
    for (y0, y1, r) in TIERS[l]:
        if r == 3 and y0 == 0 and l == 0:
            continue
        els += leaf_elements(0, y0, y1, r)
    return {'parent': 'minecraft:block/block', 'render_type': 'minecraft:cutout_mipped', 'textures': TREE_TEX, 'elements': els}


def tree_item_model():
    k = 0.25
    els = [log_box(6.5, 0, 6.5, 9.5, 14, 9.5)]
    # tronco a escala: reutiliza log_box con uv pequeño
    for e in els:
        for f in e['faces'].values():
            f['uv'] = [6, 0, 9, 3] if f['texture'] == '#log_top' else [6, 0, 9, 14]
    for (a_, b_, r_) in GT:
        els += leaf_elements(0, a_, b_, r_ * k, k=k)
    return {'parent': 'minecraft:block/block', 'render_type': 'minecraft:cutout_mipped', 'textures': TREE_TEX, 'elements': els}


def star_model():
    m = M()
    m.b(5, 3, 6.5, 11, 9, 9.5, 'gold')
    m.b(6.5, 9, 6.5, 9.5, 13, 9.5, 'gold')
    m.b(2, 6, 6.5, 5, 9, 9.5, 'gold')
    m.b(11, 6, 6.5, 14, 9, 9.5, 'gold')
    m.b(4.5, 0, 6.5, 7, 3, 9.5, 'gold')
    m.b(9, 0, 6.5, 11.5, 3, 9.5, 'gold')
    m.b(6.5, 4.5, 6.4, 9.5, 8.5, 6.5, 'yellow')
    m.b(6.5, 4.5, 9.5, 9.5, 8.5, 9.6, 'yellow')
    return m


# ----------------------------------------------------------------- regalos
GIFTS = [('red', 'red', 'gold', 'white', 'Rojo', 'Red'), ('green', 'green', 'red', 'gold', 'Verde', 'Green'),
         ('blue', 'blue', 'silver', 'white', 'Azul', 'Blue'), ('gold', 'gold', 'red', 'white', 'Dorado', 'Golden'),
         ('purple', 'purple', 'gold', 'pink', 'Morado', 'Purple'), ('pink', 'pink', 'white', 'purple', 'Rosa', 'Pink')]


def gift_model(wrap, rib, acc, opened):
    m = M()
    # --- base
    m.b(2, 0, 2, 14, 8.5, 14, wrap)
    m.b(1.9, 8.5, 1.9, 14.1, 9.1, 14.1, wrap + '_d')          # borde / costura
    m.b(1.8, 0, 1.8, 14.2, 0.6, 14.2, wrap + '_d')             # zocalo
    # puntos de adorno en las 4 caras
    for (u, v) in ((3.6, 2.4), (11.4, 2.4), (3.6, 5.8), (11.4, 5.8)):
        m.b(u - .6, v - .6, 1.93, u + .6, v + .6, 2.0, acc)    # norte
        m.b(u - .6, v - .6, 14.0, u + .6, v + .6, 14.07, acc)  # sur
        m.b(1.93, v - .6, u - .6, 2.0, v + .6, u + .6, acc)    # oeste
        m.b(14.0, v - .6, u - .6, 14.07, v + .6, u + .6, acc)  # este
    # cinta de la base
    m.b(6.9, 0, 1.85, 9.1, 8.5, 14.15, rib)
    m.b(1.85, 0, 6.9, 14.15, 8.5, 9.1, rib)
    if not opened:
        m.b(1, 9.1, 1, 15, 12, 15, wrap)
        m.b(0.9, 9.1, 0.9, 15.1, 9.7, 15.1, wrap + '_d')
        m.b(6.9, 9.1, 0.8, 9.1, 12.05, 15.2, rib)
        m.b(0.8, 9.1, 6.9, 15.2, 12.1, 9.1, rib)
        m.b(1.8, 11.95, 1.8, 6.4, 12.02, 6.4, wrap + '_l')      # brillo de la tapa
        # lazo con bucles
        m.b(6.3, 12.1, 6.3, 9.7, 13.6, 9.7, rib + '_d')
        m.b(3.2, 12.1, 6.9, 7.1, 15.4, 9.1, rib, rot=((7, 12.1, 8), 'z', 22.5))
        m.b(8.9, 12.1, 6.9, 12.8, 15.4, 9.1, rib, rot=((9, 12.1, 8), 'z', -22.5))
        m.b(4.4, 13.1, 7.05, 6.2, 14.6, 8.95, rib + '_d', rot=((7, 12.1, 8), 'z', 22.5))
        m.b(9.8, 13.1, 7.05, 11.6, 14.6, 8.95, rib + '_d', rot=((9, 12.1, 8), 'z', -22.5))
        # colas
        m.b(6.2, 9.1, 0.5, 7.6, 12, 1.0, rib + '_d')
        m.b(8.4, 9.1, 0.5, 9.8, 12, 1.0, rib + '_d')
    else:
        m.b(2.5, 8.6, 2.5, 13.5, 8.8, 13.5, 'yellow')
        m.b(3, 8.8, 3, 13, 10, 13, 'white')
        # tapa levantada y ladeada con su lazo
        rot = ((8, 16, 8), 'z', 22.5)
        m.b(1, 14, 1, 15, 17, 15, wrap, rot=rot)
        m.b(0.9, 13.6, 0.9, 15.1, 14.2, 15.1, wrap + '_d', rot=rot)
        m.b(6.9, 14, 0.8, 9.1, 17.05, 15.2, rib, rot=rot)
        m.b(0.8, 14, 6.9, 15.2, 17.1, 9.1, rib, rot=rot)
        m.b(6.3, 17.1, 6.3, 9.7, 18.6, 9.7, rib + '_d', rot=rot)
        m.b(3.2, 17.1, 6.9, 7.1, 20.4, 9.1, rib, rot=rot)
        m.b(8.9, 17.1, 6.9, 12.8, 20.4, 9.1, rib, rot=rot)
        # destellos
        for (x, y, z) in ((3, 12, 3), (12, 13, 4), (8, 14, 12), (5, 15, 8)):
            m.b(x, y, z, x + 1, y + 1, z + 1, 'yellow')
    return m


# ----------------------------------------------------------------- adornos
BALLS = [('red', 'red', 'Roja', 'Red'), ('blue', 'blue', 'Azul', 'Blue'), ('green', 'green', 'Verde', 'Green'),
         ('purple', 'purple', 'Morada', 'Purple'), ('pink', 'pink', 'Rosa', 'Pink'),
         ('white', 'white', 'Blanca', 'White'), ('gold', 'gold', 'Dorada', 'Golden'),
         ('silver', 'silver', 'Plateada', 'Silver')]
BALL_DYE = dict(red='red_dye', blue='blue_dye', green='green_dye', purple='purple_dye', pink='pink_dye',
                white='white_dye', gold='gold_nugget', silver='iron_nugget')


def ball_model(c):
    m = M()
    m.b(5, 2, 5, 11, 10, 11, c)
    m.b(4, 3, 4, 12, 9, 12, c)
    m.b(6, 1, 6, 10, 11, 10, c)
    m.b(4.1, 6, 3.95, 6.1, 8.5, 4, 'white')
    m.b(7, 10.5, 7, 9, 12, 9, 'gold_d')
    m.b(7.5, 12, 7.5, 8.5, 13.5, 8.5, 'gold')
    return m


def sprite(rows, legend):
    img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    h = len(rows)
    wd = max(len(r) for r in rows)
    ox, oy = (16 - wd) // 2, (16 - h) // 2
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.' and ch in legend:
                img.putpixel((ox + x, oy + y), legend[ch])
    return img


def C(name):
    return rgb(name)


SPRITES = {}
# Navidad tradicional
SPRITES['candy_cane'] = sprite([
    '...rwrw...', '..wr..rw..', '..rw...wr.', '..w.....r.', '..r.......', '..w.......', '..r.......',
    '..w.......', '..r.......', '..w.......', '..r.......', '..w.......'],
    {'r': C('red'), 'w': C('white')})
SPRITES['bell'] = sprite([
    '....dd....', '...gggg...', '..gghggg..', '..gghggg..', '.ggghgggg.', '.gggggggg.', 'gggggggggg',
    'dddddddddd', '....dd....'],
    {'g': C('gold'), 'h': (255, 245, 170, 255), 'd': C('gold_d')})
SPRITES['snowflake'] = sprite([
    '.....w.....', '.w...w...w.', '..w..w..w..', '...w.w.w...', '....www....', 'wwwwwbwwwww',
    '....www....', '...w.w.w...', '..w..w..w..', '.w...w...w.', '.....w.....'],
    {'w': C('white'), 'b': C('light_blue')})
SPRITES['gingerbread'] = sprite([
    '...bbbb...', '..bbbbbb..', '..bkbbkb..', '..bbwwbb..', '...bbbb...', '.bbbrrbbb.', 'bbbbwwbbbb',
    'bbbbbbbbbb', '.bbb..bbb.', '.bb....bb.'],
    {'b': (176, 108, 52, 255), 'k': C('black'), 'w': C('white'), 'r': C('red')})
SPRITES['holly'] = sprite([
    '.gg....gg.', 'gGGg..gGGg', 'gGGGggGGGg', '.gGGGGGGg.', '..ggRRgg..', '....RR....', '...RRRR...',
    '....RR....'],
    {'g': C('leaf_dark'), 'G': C('leaf'), 'R': C('red')})
# Personajes ORIGINALES genericos (no son personajes de ninguna franquicia)
SPRITES['cat'] = sprite([
    'oo........oo', 'ooo......ooo', 'oooooooooooo', 'oooooooooooo', 'ooKooooooKoo', 'ooKooooooKoo',
    'oooooppooooo', 'kooowwwwooook', 'oooowwwwoooo', '.oooooooooo.', '..oooooooo..'],
    {'o': C('orange'), 'K': C('black'), 'p': C('pink'), 'w': C('white'), 'k': C('black')})
img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
for yy in range(16):
    for xx in range(16):
        if (xx - 7.5) ** 2 + (yy - 8.5) ** 2 <= 6.2 ** 2:
            img.putpixel((xx, yy), C('red') if ((xx + yy) // 3) % 2 == 0 else C('white'))
for xx in (7, 8):
    for yy in (1, 2):
        img.putpixel((xx, yy), C('green'))
SPRITES['capsule'] = img
SPRITES['bat'] = sprite([
    '.b........b.', '.bb......bb.', 'bbbb.bb.bbbb', 'bbbbbbbbbbbb', 'bbbbyybyybbb', '.bbbbbbbbbb.',
    '..bbbbbbbb..', '...b.bb.b...'],
    {'b': C('dark_gray'), 'y': C('yellow')})
SPRITES['monster'] = sprite([
    '.l......l.', '.ll....ll.', '.llllllll.', 'llllWWllll', 'llllWKllll', 'llllWWllll', 'llllllllll',
    'lllKKKKlll', '.lllWWlll.', '.llllllll.'],
    {'l': C('lime'), 'W': C('white'), 'K': C('black')})
SPRITES['robot'] = sprite([
    '.....R....', '.....g....', '..gggggg..', '.gggggggg.', '.gCCggCCg.', '.gCCggCCg.', '.gggggggg.',
    '.gKKKKKKg.', '..gggggg..'],
    {'g': C('silver'), 'R': C('red'), 'C': C('cyan'), 'K': C('dark_gray')})


def custom_sprite(n):
    pal = {'g': C('gold'), 'w': (250, 245, 255, 255), 'p': C('purple')}
    rows = ['gggggggggggg', 'gwwwwwwwwwwg', 'gwwwppppwwwg', 'gwwpppppppwg', 'gwwwwwwppwwg', 'gwwwwwpppwwg',
            'gwwwwppwwwwg', 'gwwwwppwwwwg', 'gwwwwwwwwwwg', 'gwwwwppwwwwg', 'gwwwwwwwwwwg', 'gggggggggggg']
    return sprite(rows, pal)


for n in (1, 2, 3):
    SPRITES[f'custom_{n}'] = custom_sprite(n)

ORN_TRAD = [('candy_cane', 'Bastón de Caramelo', 'Candy Cane'), ('bell', 'Campanita', 'Little Bell'),
            ('snowflake', 'Copo de Nieve', 'Snowflake'), ('gingerbread', 'Galleta de Jengibre', 'Gingerbread Man'),
            ('holly', 'Acebo', 'Holly')]
ORN_CARTOON = [('cat', 'Gatito Naranja', 'Orange Kitten'), ('capsule', 'Bola de Caramelo', 'Candy Ball'),
               ('bat', 'Murciélago', 'Little Bat'), ('monster', 'Monstruito Verde', 'Green Monster'),
               ('robot', 'Robotito', 'Little Robot'),
               ('custom_1', 'Adorno Personalizado 1', 'Custom Ornament 1'),
               ('custom_2', 'Adorno Personalizado 2', 'Custom Ornament 2'),
               ('custom_3', 'Adorno Personalizado 3', 'Custom Ornament 3')]

# ----------------------------------------------------------------- decoraciones (bloques)
DECOS = []  # (name, wall, light, es, en, model, recipe)


def deco(name, wall, light, es, en, model, recipe):
    DECOS.append((name, wall, light, es, en, model, recipe))


def shaped(res, n, pat, key):
    return {"type": "minecraft:crafting_shaped", "category": "misc", "pattern": pat,
            "key": {k: {"item": v} for k, v in key.items()}, "result": {"item": res, "count": n}}


def shapeless(res, n, ings):
    return {"type": "minecraft:crafting_shapeless", "category": "misc",
            "ingredients": [{"item": i} for i in ings], "result": {"item": res, "count": n}}


mc = lambda n: 'minecraft:' + n

# --- Snowman
m = M()
m.b(3, 0, 3, 13, 6, 13, 'snow'); m.b(4, 6, 4, 12, 10, 12, 'snow'); m.b(5, 10, 5, 11, 14, 11, 'snow')
m.b(3.5, 9.5, 3.5, 12.5, 10.5, 12.5, 'red'); m.b(3.5, 6, 3.5, 5, 9.5, 5, 'red')
m.b(4.5, 14, 4.5, 11.5, 14.8, 11.5, 'black'); m.b(6, 14.8, 6, 10, 16, 10, 'black')
m.b(7.5, 11, 2.5, 8.5, 12, 5, 'carrot')
m.b(6.3, 12.3, 4.9, 7.3, 13.3, 5, 'black'); m.b(8.7, 12.3, 4.9, 9.7, 13.3, 5, 'black')
m.b(7.5, 6.5, 3.9, 8.5, 7.5, 4, 'black'); m.b(7.5, 8.3, 3.9, 8.5, 9.3, 4, 'black')
m.b(12, 7, 7.5, 15.5, 7.8, 8.5, 'wood_dark'); m.b(0.5, 7, 7.5, 4, 7.8, 8.5, 'wood_dark')
deco('snowman', False, 0, 'Muñeco de Nieve', 'Snowman', m,
     shaped('navidadmod:snowman', 1, ['K', 'B', 'B'], {'K': mc('carrot'), 'B': mc('snow_block')}))
# --- Santa
m = M()
m.b(4.8, 0, 5, 7.6, 2, 9.5, 'black'); m.b(8.4, 0, 5, 11.2, 2, 9.5, 'black')
m.b(5, 2, 5.5, 7.6, 6, 9, 'red_d'); m.b(8.4, 2, 5.5, 11, 6, 9, 'red_d')
m.b(4, 5, 4.5, 12, 11, 10.5, 'red'); m.b(3.9, 7, 4.4, 12.1, 8.5, 10.6, 'black')
m.b(7, 7, 4.3, 9, 8.5, 4.4, 'gold'); m.b(7, 5, 4.4, 9, 7, 4.5, 'white'); m.b(7, 8.5, 4.4, 9, 11, 4.5, 'white')
m.b(2.5, 6, 5.5, 4, 10.5, 9.5, 'red'); m.b(12, 6, 5.5, 13.5, 10.5, 9.5, 'red')
m.b(2.4, 4.8, 5.4, 4.1, 6.2, 9.6, 'white'); m.b(11.9, 4.8, 5.4, 13.6, 6.2, 9.6, 'white')
m.b(5, 11, 5, 11, 14.5, 10, 'skin'); m.b(5, 9, 4.6, 11, 12, 5.4, 'white')
m.b(7.5, 12, 4.7, 8.5, 13, 5, 'pink'); m.b(6.2, 13.3, 4.8, 7, 14, 5, 'black'); m.b(9, 13.3, 4.8, 9.8, 14, 5, 'black')
m.b(4.8, 14.5, 4.8, 11.2, 16, 10.2, 'red'); m.b(4.7, 14.2, 4.7, 11.3, 15, 10.3, 'white')
deco('santa', False, 0, 'Santa Claus', 'Santa Claus', m,
     shaped('navidadmod:santa', 1, [' W ', ' R ', 'RLR'], {'W': mc('white_wool'), 'R': mc('red_wool'), 'L': mc('leather')}))
# --- Reindeer
m = M()
for (x, z, c) in ((4.5, 6.5, 'brown'), (9.5, 6.5, 'brown'), (4.5, 10.8, 'brown_d'), (9.5, 10.8, 'brown_d')):
    m.b(x, 0, z, x + 2, 4.5, z + 2, c)
m.b(4, 4, 6, 12, 9.5, 13, 'brown'); m.b(6, 8, 4.5, 10, 12.5, 8.5, 'brown')
m.b(5.5, 10, 2, 10.5, 14, 6, 'brown'); m.b(7, 10, 0.8, 9, 12.5, 2, 'tan'); m.b(7.2, 10.5, 0.4, 8.8, 11.8, 0.8, 'red')
m.b(6, 12.3, 1.9, 7, 13.3, 2, 'black'); m.b(9, 12.3, 1.9, 10, 13.3, 2, 'black')
m.b(5.9, 14, 3, 6.7, 16, 3.8, 'tan'); m.b(9.3, 14, 3, 10.1, 16, 3.8, 'tan')
m.b(4.9, 15, 3, 5.9, 15.8, 3.8, 'tan'); m.b(10.1, 15, 3, 11.1, 15.8, 3.8, 'tan')
m.b(7.5, 7, 13, 8.5, 8.8, 14, 'white')
deco('reindeer', False, 0, 'Reno', 'Reindeer', m,
     shaped('navidadmod:reindeer', 1, ['S S', 'WWW', 'W W'], {'S': mc('stick'), 'W': mc('brown_wool')}))
# --- Nutcracker
m = M()
m.b(4, 0, 4, 12, 1.5, 12, 'wood_dark'); m.b(5, 1.5, 5, 11, 4.5, 11, 'white')
m.b(4.5, 4.5, 5, 11.5, 11, 11, 'red'); m.b(4.4, 7, 4.9, 11.6, 8, 11.1, 'gold')
m.b(7.3, 4.5, 4.9, 8.7, 6.8, 5, 'gold'); m.b(7.3, 8.3, 4.9, 8.7, 10.5, 5, 'gold')
m.b(3, 6, 6.5, 4.5, 10.5, 9.5, 'red'); m.b(11.5, 6, 6.5, 13, 10.5, 9.5, 'red')
m.b(5.5, 11, 5.5, 10.5, 14, 10.5, 'skin'); m.b(5.5, 10.5, 5.2, 10.5, 12.3, 5.5, 'white')
m.b(6.5, 11.2, 5.1, 9.5, 11.8, 5.2, 'black')
m.b(6.2, 12.8, 5.4, 7.1, 13.5, 5.5, 'black'); m.b(8.9, 12.8, 5.4, 9.8, 13.5, 5.5, 'black')
m.b(5, 14, 5, 11, 16, 11, 'black'); m.b(4.9, 14, 4.9, 11.1, 14.8, 11.1, 'gold')
deco('nutcracker', False, 0, 'Cascanueces', 'Nutcracker', m,
     shaped('navidadmod:nutcracker', 1, ['B', 'R', 'N'], {'B': mc('black_wool'), 'R': mc('red_wool'), 'N': mc('gold_nugget')}))
# --- Wreath (pared)
m = M()
for (a, b2) in (((4, 12, 13), (12, 14, 16)), ((4, 2, 13), (12, 4, 16)), ((2, 4, 13), (4, 12, 16)), ((12, 4, 13), (14, 12, 16)),
                ((3, 3, 13), (4, 4, 16)), ((12, 3, 13), (13, 4, 16)), ((3, 12, 13), (4, 13, 16)), ((12, 12, 13), (13, 13, 16))):
    m.b(*a, *b2, 'leaf_dark')
for (a, b2) in (((4.5, 11.5, 12.6), (11.5, 13.5, 13)), ((4.5, 2.5, 12.6), (11.5, 4.5, 13)),
                ((2.5, 4.5, 12.6), (4.5, 11.5, 13)), ((11.5, 4.5, 12.6), (13.5, 11.5, 13))):
    m.b(*a, *b2, 'leaf')
for (x, y) in ((3, 8), (13, 7), (8, 13), (6, 12.8)):
    m.b(x - .5, y - .5, 12.2, x + .5, y + .5, 12.6, 'red')
m.b(5.5, 1, 12, 8, 3.5, 12.6, 'red'); m.b(8, 1, 12, 10.5, 3.5, 12.6, 'red'); m.b(7.3, 1.7, 11.8, 8.7, 3, 12.2, 'red_d')
m.b(6, 0, 12.2, 7, 1.5, 12.6, 'red_d'); m.b(9, 0, 12.2, 10, 1.5, 12.6, 'red_d')
deco('wreath', True, 0, 'Corona Navideña', 'Christmas Wreath', m,
     shaped('navidadmod:wreath', 1, ['LLL', 'LBL', 'LLL'], {'L': mc('spruce_leaves'), 'B': mc('sweet_berries')}))
# --- Garland (pared)
m = M()
for (x1, y1, x2, y2) in ((0, 12, 3, 14), (3, 10.5, 6, 12.5), (6, 9, 10, 11), (10, 10.5, 13, 12.5), (13, 12, 16, 14)):
    m.b(x1, y1, 13, x2, y2, 16, 'leaf_dark'); m.b(x1 + .3, y1 + .4, 12.6, x2 - .3, y2 - .4, 13, 'leaf')
for (x, y, c) in ((2, 12.7, 'red'), (5, 11.2, 'gold'), (8, 9.7, 'red'), (11.5, 11.2, 'gold'), (14.5, 12.7, 'red')):
    m.b(x - .6, y - .6, 12.1, x + .6, y + .6, 12.7, c)
deco('garland', True, 0, 'Guirnalda', 'Garland', m,
     shaped('navidadmod:garland', 2, ['SSS', 'LLL'], {'S': mc('string'), 'L': mc('spruce_leaves')}))
# --- Stocking (pared)
m = M()
m.b(6, 6, 13, 10, 12, 15, 'red'); m.b(6, 3, 13, 12, 7, 15, 'red'); m.b(10, 3, 13, 12, 6, 15, 'white')
m.b(5.5, 12, 12.8, 10.5, 14.5, 15.2, 'white'); m.b(7.5, 14.5, 13.5, 8.5, 15.5, 14.5, 'gold')
m.b(6, 9, 12.95, 10, 10, 15.05, 'white'); m.b(6, 3, 12.95, 9, 4, 15.05, 'red_d')
deco('stocking', True, 0, 'Calcetín Navideño', 'Christmas Stocking', m,
     shaped('navidadmod:stocking', 1, ['RR', ' R', 'WW'], {'R': mc('red_wool'), 'W': mc('white_wool')}))
# --- Fairy lights (pared)
m = M()
for (x1, y1, x2, y2) in ((0, 13, 4, 13.5), (4, 12, 8, 12.5), (8, 12, 12, 12.5), (12, 13, 16, 13.5)):
    m.b(x1, y1, 15, x2, y2, 15.5, 'black')
for (x, y, c) in ((1.5, 13, 'red'), (5, 12, 'lime'), (8.5, 12, 'light_blue'), (12, 12, 'yellow'), (14.8, 13, 'pink')):
    m.b(x - .8, y - 2.2, 14.4, x + .8, y, 16, c)
deco('fairy_lights', True, 9, 'Luces de Navidad', 'Fairy Lights', m,
     shaped('navidadmod:fairy_lights', 1, ['GGG', 'SSS'], {'G': mc('glowstone_dust'), 'S': mc('string')}))
# --- Snow globe
m = M()
m.b(3, 0, 3, 13, 3, 13, 'wood_dark'); m.b(2.8, 3, 2.8, 13.2, 3.6, 13.2, 'gold')
m.b(4, 3.6, 4, 12, 4.4, 12, 'white'); m.b(7.6, 4.4, 7.6, 8.4, 5.4, 8.4, 'wood')
m.b(6, 5.4, 6, 10, 7.8, 10, 'leaf'); m.b(6.8, 7.8, 6.8, 9.2, 10.3, 9.2, 'leaf'); m.b(7.7, 10.3, 7.7, 8.3, 11, 8.3, 'yellow')
m.b(3.5, 3.6, 3.5, 12.5, 13.6, 12.5, 'glass')
deco('snow_globe', False, 0, 'Globo de Nieve', 'Snow Globe', m,
     shaped('navidadmod:snow_globe', 1, ['GGG', 'GSG', 'III'], {'G': mc('glass'), 'S': mc('snow_block'), 'I': mc('stone_slab')}))
# --- Candle
m = M()
m.b(5, 0, 5, 11, 1.5, 11, 'gold'); m.b(5, 1.5, 5, 11, 2.3, 11, 'leaf_dark')
m.b(6.5, 2.3, 6.5, 9.5, 9, 9.5, 'red'); m.b(6.4, 8, 6.4, 7.6, 9.2, 6.8, 'white')
m.b(7.8, 9, 7.8, 8.2, 10, 8.2, 'black'); m.b(7.3, 10, 7.3, 8.7, 12.5, 8.7, 'flame')
for (x, z) in ((5.5, 5.5), (9.8, 6), (6, 9.8)):
    m.b(x, 2.3, z, x + .9, 3.2, z + .9, 'red')
deco('candle', False, 12, 'Vela Navideña', 'Christmas Candle', m,
     shapeless('navidadmod:candle', 1, [mc('candle'), mc('red_dye'), mc('spruce_leaves')]))
# --- Cat plush (gatito naranja original)
m = M()
m.b(4, 0, 4.5, 12, 7, 11.5, 'orange'); m.b(5.5, 0, 4.3, 10.5, 5.5, 4.5, 'white')
m.b(3, 6, 2.5, 13, 13, 9.5, 'orange'); m.b(3, 13, 3, 6, 15.5, 6, 'orange'); m.b(10, 13, 3, 13, 15.5, 6, 'orange')
m.b(4, 13, 2.8, 5.2, 14.5, 3, 'pink'); m.b(10.8, 13, 2.8, 12, 14.5, 3, 'pink')
for x in (6.4, 7.6, 8.8):
    m.b(x, 12.2, 2.4, x + .6, 13.1, 2.5, 'tabby')
m.b(4.8, 9, 2.4, 6.2, 10.8, 2.5, 'black'); m.b(9.8, 9, 2.4, 11.2, 10.8, 2.5, 'black')
m.b(6, 6.5, 2.4, 10, 8.8, 2.5, 'white'); m.b(7.4, 7.9, 2.3, 8.6, 8.7, 2.4, 'pink')
m.b(1.5, 7.3, 2.4, 4.5, 7.7, 2.5, 'black'); m.b(11.5, 7.3, 2.4, 14.5, 7.7, 2.5, 'black')
m.b(11, 0.5, 10, 13, 9, 12, 'orange'); m.b(11, 8, 10, 13, 9.4, 12, 'white')
m.b(5, 0, 3.5, 7, 1.5, 4.8, 'white'); m.b(9, 0, 3.5, 11, 1.5, 4.8, 'white')
deco('cat_plush', False, 0, 'Peluche Gatito', 'Kitten Plush', m,
     shaped('navidadmod:cat_plush', 1, ['O O', 'OWO'], {'O': mc('orange_wool'), 'W': mc('white_wool')}))
# --- Monster plush (verde, un ojo)
m = M()
m.b(3, 0, 3, 13, 10, 13, 'lime'); m.b(1.5, 3, 6, 3, 7, 10, 'lime_d'); m.b(13, 3, 6, 14.5, 7, 10, 'lime_d')
m.b(4.5, 0, 2.2, 7.5, 1.2, 5, 'lime_d'); m.b(8.5, 0, 2.2, 11.5, 1.2, 5, 'lime_d')
m.b(4, 10, 5, 6, 13, 7, 'white'); m.b(10, 10, 5, 12, 13, 7, 'white')
m.b(5.5, 5.5, 2.4, 10.5, 10, 3, 'white'); m.b(7, 6.5, 2.2, 9, 9, 2.4, 'black')
m.b(5, 1.8, 2.7, 11, 3.5, 3, 'dark_gray'); m.b(6, 3, 2.6, 7, 3.5, 2.7, 'white'); m.b(9, 3, 2.6, 10, 3.5, 2.7, 'white')
deco('monster_plush', False, 0, 'Peluche Monstruito', 'Little Monster Plush', m,
     shaped('navidadmod:monster_plush', 1, ['L L', 'LLL', ' L '], {'L': mc('lime_wool')}))
# --- Robot plush
m = M()
m.b(4.5, 0, 6, 7, 3, 10, 'gray'); m.b(9, 0, 6, 11.5, 3, 10, 'gray')
m.b(3.5, 3, 5, 12.5, 9, 11, 'silver'); m.b(5, 4, 4.9, 11, 8, 5, 'dark_gray')
m.b(6, 6.5, 4.8, 7, 7.5, 4.9, 'red'); m.b(7.5, 6.5, 4.8, 8.5, 7.5, 4.9, 'lime'); m.b(9, 6.5, 4.8, 10, 7.5, 4.9, 'cyan')
m.b(1.5, 4, 6.5, 3.5, 8.5, 9.5, 'gray'); m.b(12.5, 4, 6.5, 14.5, 8.5, 9.5, 'gray')
m.b(4, 9, 5, 12, 15, 11, 'silver'); m.b(5.3, 11.5, 4.9, 7.3, 13.3, 5, 'cyan'); m.b(8.7, 11.5, 4.9, 10.7, 13.3, 5, 'cyan')
m.b(6.5, 9.8, 4.9, 9.5, 10.6, 5, 'dark_gray'); m.b(7.5, 15, 7.5, 8.5, 16, 8.5, 'red')
deco('robot_plush', False, 0, 'Robotito', 'Little Robot', m,
     shaped('navidadmod:robot_plush', 1, ['IRI', 'III', 'I I'], {'I': mc('iron_ingot'), 'R': mc('redstone')}))
# --- Bat figure
m = M()
m.b(6, 1, 6.5, 10, 9, 9.5, 'dark_gray'); m.b(6, 9, 6.2, 10, 12.5, 9.8, 'dark_gray')
m.b(6, 12.5, 6.5, 7.2, 15, 8.5, 'dark_gray'); m.b(8.8, 12.5, 6.5, 10, 15, 8.5, 'dark_gray')
m.b(6.5, 10.3, 6.1, 7.5, 11.2, 6.2, 'yellow'); m.b(8.5, 10.3, 6.1, 9.5, 11.2, 6.2, 'yellow')
m.b(3, 2, 7.5, 6, 10, 8.5, 'black'); m.b(1, 5, 7.5, 3, 11, 8.5, 'black'); m.b(0, 8, 7.5, 1, 12, 8.5, 'black')
m.b(10, 2, 7.5, 13, 10, 8.5, 'black'); m.b(13, 5, 7.5, 15, 11, 8.5, 'black'); m.b(15, 8, 7.5, 16, 12, 8.5, 'black')
m.b(6.5, 0, 6.8, 7.5, 1, 8.2, 'dark_gray'); m.b(8.5, 0, 6.8, 9.5, 1, 8.2, 'dark_gray')
deco('bat_figure', False, 0, 'Murciélago Decorativo', 'Bat Figure', m,
     shaped('navidadmod:bat_figure', 1, ['B B', 'BCB'], {'B': mc('black_wool'), 'C': mc('coal')}))
# --- Bola de caramelo gigante
m = M()
m.b(5, 0, 5, 11, 1.5, 11, 'wood_dark')
for i, (y1, y2, w) in enumerate(((1.5, 3.5, 5), (3.5, 5.5, 6.5), (5.5, 7.5, 7), (7.5, 9.5, 7), (9.5, 11.5, 6.5), (11.5, 13.5, 5))):
    m.b(8 - w, y1, 8 - w, 8 + w, y2, 8 + w, 'red' if i % 2 == 0 else 'white')
m.b(6.5, 13.5, 6.5, 9.5, 14.5, 9.5, 'green'); m.b(5, 14, 7.3, 11, 15, 8.7, 'green_d'); m.b(7.5, 14.5, 7.5, 8.5, 15.5, 8.5, 'red')
deco('capsule', False, 0, 'Bola de Caramelo Gigante', 'Giant Candy Ball', m,
     shaped('navidadmod:capsule', 1, ['GGG', 'WWW'], {'G': mc('green_wool'), 'W': mc('white_wool')}))


# --- Marcos personalizados (la textura block/custom_N.png se puede reemplazar con un resource pack)
def custom_frame(n):
    m = M()
    m.b(4, 0, 6, 12, 1.5, 10, 'wood_dark'); m.b(7.5, 1.5, 7.5, 8.5, 3, 8.5, 'wood_dark')
    m.b(2, 3, 7, 14, 15, 9, 'wood')
    return m


CUSTOM_RECIPES = {1: 'red_dye', 2: 'blue_dye', 3: 'yellow_dye'}
for n in (1, 2, 3):
    deco(f'custom_{n}', False, 0, f'Marco Personalizado {n}', f'Custom Frame {n}', custom_frame(n),
         shapeless(f'navidadmod:custom_{n}', 1, [mc('item_frame'), mc('paper'), mc(CUSTOM_RECIPES[n])]))

# ================================================================= MAS DECORACION NAVIDEÑA
# --- Casita de jengibre
m = M()
m.b(2, 0, 3, 14, 7, 13, 'tabby'); m.b(1, 7, 2, 15, 9, 14, 'white'); m.b(3, 9, 3, 13, 11, 13, 'white'); m.b(5, 11, 4, 11, 12.5, 12, 'white')
m.b(2, 6.5, 2.95, 14, 7, 3, 'white'); m.b(6.5, 0, 2.9, 9.5, 4.5, 3, 'brown'); m.b(7.8, 1.5, 2.8, 8.4, 2.2, 2.9, 'gold')
m.b(3.5, 3.5, 2.9, 5.5, 5.5, 3, 'yellow'); m.b(10.5, 3.5, 2.9, 12.5, 5.5, 3, 'yellow')
for (x, c) in ((2, 'red'), (4.5, 'green'), (7, 'red'), (9.5, 'green'), (12, 'red')):
    m.b(x, 7.2, 1.8, x + 1, 8.2, 2, c)
m.b(10, 11, 8, 12.5, 14, 10.5, 'wood_dark'); m.b(9.8, 14, 7.8, 12.7, 14.8, 10.7, 'snow')
m.b(1, 0, 2, 15, 0.4, 14, 'snow')
deco('gingerbread_house', False, 6, 'Casita de Jengibre', 'Gingerbread House', m,
     shaped('navidadmod:gingerbread_house', 1, ['CCC', 'CSC', 'C C'], {'C': mc('cookie'), 'S': mc('sugar')}))
# --- Baston gigante
m = M()
for i in range(6):
    m.b(6, i * 2, 6.5, 9, i * 2 + 2, 9.5, 'red' if i % 2 == 0 else 'white')
m.b(6, 12, 6.5, 9, 14, 9.5, 'white'); m.b(9, 12, 6.5, 12, 14, 9.5, 'red'); m.b(12, 10, 6.5, 15, 14, 9.5, 'white')
deco('candy_cane_big', False, 0, 'Bastón de Caramelo Gigante', 'Giant Candy Cane', m,
     shaped('navidadmod:candy_cane_big', 1, ['SR', 'RS', 'SR'], {'S': mc('sugar'), 'R': mc('red_dye')}))
# --- Trineo
m = M()
m.b(2.5, 0, 2, 4, 1.5, 14, 'wood_dark'); m.b(12, 0, 2, 13.5, 1.5, 14, 'wood_dark')
m.b(1.5, 1, 1.2, 4.5, 3, 2, 'wood_dark'); m.b(11.5, 1, 1.2, 14.5, 3, 2, 'wood_dark')
m.b(3, 1.5, 3.5, 13, 5, 12.5, 'red'); m.b(3, 4, 2, 13, 7, 3.5, 'red_d'); m.b(3, 5, 11, 13, 8.5, 12.5, 'red_d')
m.b(2.9, 4.6, 3.5, 13.1, 5.2, 12.5, 'gold')
m.b(4.5, 5, 5, 8, 8.5, 8.5, 'green'); m.b(5.9, 5, 4.9, 6.6, 8.6, 8.6, 'gold'); m.b(4.4, 5, 6.4, 8.1, 5.9, 7.1, 'gold')
m.b(8.8, 5, 7, 11.8, 7.5, 10, 'blue'); m.b(9.9, 5, 6.9, 10.6, 7.6, 10.1, 'white')
deco('sleigh', False, 0, 'Trineo Navideño', 'Christmas Sleigh', m,
     shaped('navidadmod:sleigh', 1, ['P  ', 'PPP', 'S S'], {'P': mc('spruce_planks'), 'S': mc('stick')}))
# --- Pinguino (original) con gorro
m = M()
m.b(4, 0, 4, 12, 9, 11, 'black'); m.b(5.5, 0.5, 3.9, 10.5, 8, 4, 'white')
m.b(4.5, 9, 4.5, 11.5, 13, 10.5, 'black'); m.b(5.8, 10.8, 4.4, 7, 12, 4.5, 'white'); m.b(9, 10.8, 4.4, 10.2, 12, 4.5, 'white')
m.b(6.2, 11.1, 4.3, 6.8, 11.7, 4.4, 'black'); m.b(9.4, 11.1, 4.3, 10, 11.7, 4.4, 'black')
m.b(7, 9.8, 3, 9, 11, 4.5, 'orange')
m.b(4.5, 0, 3, 7.5, 1, 5.2, 'orange'); m.b(8.5, 0, 3, 11.5, 1, 5.2, 'orange')
m.b(2.8, 2, 5, 4, 8, 9.5, 'dark_gray'); m.b(12, 2, 5, 13.2, 8, 9.5, 'dark_gray')
m.b(3.9, 8, 3.9, 12.1, 9.4, 11.1, 'red'); m.b(4, 6.5, 3.9, 6, 8, 4.8, 'red')
m.b(5, 13, 5, 11, 15, 10, 'red'); m.b(4.8, 12.7, 4.8, 11.2, 13.5, 10.2, 'white'); m.b(7, 15, 6.5, 9, 16, 8.5, 'white')
deco('penguin', False, 0, 'Pingüino con Gorro', 'Penguin with Hat', m,
     shaped('navidadmod:penguin', 1, ['K', 'W', 'O'], {'K': mc('black_wool'), 'W': mc('white_wool'), 'O': mc('orange_dye')}))
# --- Oso polar con bufanda
m = M()
for (x, z) in ((4, 4.5), (9.5, 4.5), (4, 10.5), (9.5, 10.5)):
    m.b(x, 0, z, x + 2.5, 3, z + 2.5, 'white')
m.b(4, 2.5, 4, 12, 8.5, 13, 'white'); m.b(5, 6, 1.5, 11, 12, 7.5, 'white')
m.b(5, 12, 2.5, 6.5, 13.5, 4, 'white'); m.b(9.5, 12, 2.5, 11, 13.5, 4, 'white')
m.b(6.5, 6.5, 0.5, 9.5, 9, 1.5, 'snow'); m.b(7.5, 8, 0.3, 8.5, 9, 0.5, 'black')
m.b(6, 9.8, 1.4, 7, 10.8, 1.5, 'black'); m.b(9, 9.8, 1.4, 10, 10.8, 1.5, 'black')
m.b(4.8, 5.3, 1.3, 11.2, 7, 7.7, 'red'); m.b(4.8, 5.3, 3.5, 11.2, 7, 4.3, 'green'); m.b(9.5, 1.5, 3, 11.2, 5.3, 4.5, 'red')
m.b(7.5, 6, 13, 8.5, 7.5, 14, 'white')
deco('polar_bear', False, 0, 'Oso Polar con Bufanda', 'Polar Bear with Scarf', m,
     shaped('navidadmod:polar_bear', 1, ['W W', 'WWW', ' K '], {'W': mc('white_wool'), 'K': mc('coal')}))
# --- Elfo
m = M()
m.b(5, 0, 5.5, 7.5, 1.5, 9.5, 'red'); m.b(8.5, 0, 5.5, 11, 1.5, 9.5, 'red')
m.b(5.3, 1.5, 6, 7.5, 4, 9, 'white'); m.b(8.5, 1.5, 6, 10.7, 4, 9, 'white')
m.b(4.5, 4, 5, 11.5, 9, 10.5, 'green'); m.b(4.4, 6, 4.9, 11.6, 7, 11.1, 'black'); m.b(7.2, 6, 4.8, 8.8, 7, 4.9, 'gold')
m.b(4.5, 9, 4.9, 11.5, 9.8, 10.6, 'red')
m.b(3, 5, 6, 4.5, 8.5, 9, 'green'); m.b(11.5, 5, 6, 13, 8.5, 9, 'green')
m.b(3, 4, 6.5, 4.5, 5, 8.5, 'skin'); m.b(11.5, 4, 6.5, 13, 5, 8.5, 'skin')
m.b(5, 9.5, 5.2, 11, 13.5, 10.2, 'skin'); m.b(3.8, 11, 6.5, 5, 12.5, 8.5, 'skin'); m.b(11, 11, 6.5, 12.2, 12.5, 8.5, 'skin')
m.b(6.1, 11.4, 5.1, 7, 12.2, 5.2, 'black'); m.b(9, 11.4, 5.1, 9.9, 12.2, 5.2, 'black'); m.b(7, 10, 5.1, 9, 10.5, 5.2, 'red')
m.b(4.8, 13.5, 5, 11.2, 15, 10.4, 'green'); m.b(6, 15, 6.2, 10, 16, 9.2, 'green_d'); m.b(7.5, 15.8, 7.3, 8.5, 16, 8.3, 'red')
deco('elf', False, 0, 'Elfo de Navidad', 'Christmas Elf', m,
     shaped('navidadmod:elf', 1, ['G', 'G', 'L'], {'G': mc('green_wool'), 'L': mc('leather')}))
# --- Angel
m = M()
m.b(4.5, 0, 5, 11.5, 8, 11, 'white'); m.b(5, 8, 5.5, 11, 11, 10.5, 'white')
m.b(3.5, 5, 6, 5, 9, 9.5, 'white'); m.b(11, 5, 6, 12.5, 9, 9.5, 'white')
m.b(3.5, 4, 6.5, 5, 5, 8.5, 'skin'); m.b(11, 4, 6.5, 12.5, 5, 8.5, 'skin')
m.b(5.5, 11, 5.8, 10.5, 14.5, 10.2, 'skin'); m.b(5.3, 13.4, 5.6, 10.7, 14.8, 10.4, 'yellow')
m.b(6.3, 12, 5.7, 7.2, 12.8, 5.8, 'black'); m.b(8.8, 12, 5.7, 9.7, 12.8, 5.8, 'black')
m.b(5.5, 15, 6, 10.5, 15.8, 10, 'gold')
m.b(1.5, 5, 10.8, 5, 14, 11.8, 'white'); m.b(11, 5, 10.8, 14.5, 14, 11.8, 'white')
m.b(0.5, 8, 10.8, 1.5, 12, 11.8, 'snow'); m.b(14.5, 8, 10.8, 15.5, 12, 11.8, 'snow')
m.b(3, 3, 10.8, 5, 5, 11.8, 'snow'); m.b(11, 3, 10.8, 13, 5, 11.8, 'snow')
deco('angel', False, 6, 'Ángel de Navidad', 'Christmas Angel', m,
     shaped('navidadmod:angel', 1, [' W ', 'WGW', ' W '], {'W': mc('white_wool'), 'G': mc('gold_nugget')}))
# --- Muerdago (pared)
m = M()
m.b(4, 4.5, 13, 12, 7.5, 16, 'leaf_dark'); m.b(5, 7.5, 13.5, 11, 10, 15.5, 'leaf'); m.b(3.5, 6, 13.2, 6, 8, 15.8, 'leaf'); m.b(10, 6, 13.2, 12.5, 8, 15.8, 'leaf')
for (x, y) in ((6, 4), (8, 3.5), (10, 4.2), (7, 5), (9, 5.3)):
    m.b(x - .6, y - .6, 12.4, x + .6, y + .6, 13.4, 'white')
m.b(5.5, 9.5, 12.8, 8, 12, 13.6, 'red'); m.b(8, 9.5, 12.8, 10.5, 12, 13.6, 'red'); m.b(7.3, 10, 12.4, 8.7, 11.5, 12.8, 'red_d')
m.b(6.5, 8, 13, 7.2, 9.5, 13.5, 'red_d'); m.b(8.8, 8, 13, 9.5, 9.5, 13.5, 'red_d')
deco('mistletoe', True, 0, 'Muérdago', 'Mistletoe', m,
     shapeless('navidadmod:mistletoe', 1, [mc('spruce_leaves'), mc('sweet_berries'), mc('string')]))
# --- Farol navideño
m = M()
m.b(4.5, 0, 4.5, 11.5, 1, 11.5, 'dark_gray'); m.b(5, 1, 5, 11, 2, 11, 'leaf_dark'); m.b(5, 9, 5, 11, 10, 11, 'dark_gray')
for (x, z) in ((5, 5), (10.2, 5), (5, 10.2), (10.2, 10.2)):
    m.b(x, 1, z, x + .8, 9, z + .8, 'dark_gray')
m.b(6, 2, 6, 10, 9, 10, 'yellow'); m.b(7.2, 2, 7.2, 8.8, 7, 8.8, 'flame')
m.b(7, 10, 7, 9, 11.5, 9, 'dark_gray'); m.b(7.2, 11.5, 7.2, 8.8, 13.5, 8.8, 'gold'); m.b(6, 13, 7.2, 10, 14, 8.8, 'gold_d')
m.b(5.5, 1.8, 5.5, 6.5, 2.8, 6.5, 'red'); m.b(9.5, 1.8, 9.5, 10.5, 2.8, 10.5, 'red')
deco('lantern', False, 14, 'Farol Navideño', 'Christmas Lantern', m,
     shapeless('navidadmod:lantern', 1, [mc('lantern'), mc('red_dye'), mc('spruce_leaves')]))
# --- Copo gigante (pared)
m = M()
m.b(1, 7.5, 14, 15, 8.5, 16, 'white'); m.b(7.5, 1, 14, 8.5, 15, 16, 'white')
for (x, y) in ((3, 3), (4.5, 4.5), (10, 10), (11.5, 11.5), (3, 11.5), (4.5, 10), (10, 4.5), (11.5, 3)):
    m.b(x, y, 14, x + 1.5, y + 1.5, 16, 'white')
for (x, y) in ((3.5, 7), (12, 7), (7, 3.5), (7, 12)):
    m.b(x, y, 14, x + 1, y + 2, 16, 'light_blue') if x in (3.5, 12) else m.b(x - .5, y, 14, x + 1.5, y + 1, 16, 'light_blue')
m.b(7, 7, 13.8, 9, 9, 16, 'light_blue')
deco('wall_snowflake', True, 6, 'Copo de Nieve Gigante', 'Giant Snowflake', m,
     shaped('navidadmod:wall_snowflake', 1, ['S S', ' Q ', 'S S'], {'S': mc('snowball'), 'Q': mc('quartz')}))
# --- Taza de chocolate caliente
m = M()
m.b(5.5, 0, 5.5, 10.5, 1, 10.5, 'red'); m.b(5.5, 1, 5.5, 10.5, 5, 6.5, 'red'); m.b(5.5, 1, 9.5, 10.5, 5, 10.5, 'red')
m.b(5.5, 1, 6.5, 6.5, 5, 9.5, 'red'); m.b(9.5, 1, 6.5, 10.5, 5, 9.5, 'red'); m.b(10.5, 1.5, 7.5, 12, 4, 8.5, 'red')
m.b(6.5, 1, 6.5, 9.5, 4, 9.5, 'wood_dark'); m.b(5.4, 3, 5.4, 10.6, 3.8, 10.6, 'white')
m.b(7, 4, 7, 8, 4.8, 8, 'white'); m.b(8.3, 4, 8.2, 9.2, 4.7, 9.1, 'white'); m.b(9, 4, 6.8, 9.6, 7, 7.4, 'red')
deco('cocoa_mug', False, 0, 'Chocolate Caliente', 'Hot Cocoa Mug', m,
     shapeless('navidadmod:cocoa_mug', 1, [mc('cocoa_beans'), mc('sugar'), mc('bowl')]))
# --- Plato de galletas
m = M()
m.b(3, 0, 3, 13, 1, 13, 'white'); m.b(2.5, 0.7, 2.5, 13.5, 1, 13.5, 'silver')
m.b(4, 1, 4, 7, 1.8, 7, 'tabby'); m.b(8.5, 1, 4.5, 11.5, 1.8, 7.5, 'brown'); m.b(5, 1, 8.5, 8, 1.8, 11.5, 'brown'); m.b(9.5, 1, 9, 12, 1.8, 11.5, 'tabby')
m.b(4.5, 1.8, 4.5, 6.5, 2, 6.5, 'red'); m.b(9.3, 1.8, 5.3, 10.7, 2, 6.7, 'green'); m.b(5.5, 1.8, 9.5, 7.5, 2, 10.5, 'white')
for (x, z) in ((9.5, 9.8), (11, 10.4), (10.2, 10.8)):
    m.b(x, 1.8, z, x + .5, 2.1, z + .5, 'wood_dark')
deco('cookie_plate', False, 0, 'Plato de Galletas', 'Plate of Cookies', m,
     shaped('navidadmod:cookie_plate', 1, ['CCC', 'QQQ'], {'C': mc('cookie'), 'Q': mc('quartz_slab')}))
# --- Tren de juguete
m = M()
for x in (1.5, 5.5, 11):
    m.b(x, 0, 4.8, x + 2, 2, 5.5, 'dark_gray'); m.b(x, 0, 10.5, x + 2, 2, 11.2, 'dark_gray')
m.b(0.5, 1.5, 5.5, 15.5, 2.5, 10.5, 'black')
m.b(9, 2.5, 6, 15.5, 6.5, 10, 'blue'); m.b(13, 6.5, 7, 15, 9.5, 9, 'black'); m.b(12.5, 9.5, 6.5, 15.5, 10.3, 9.5, 'gray')
m.b(5.5, 2.5, 5.5, 9, 8, 10.5, 'red'); m.b(5.3, 8, 5.3, 9.2, 8.8, 10.7, 'red_d'); m.b(8.9, 4.5, 5.4, 9.1, 6.5, 6.4, 'yellow')
m.b(0.5, 2.5, 6, 5, 5.5, 10, 'yellow'); m.b(1.5, 5.5, 7, 3.5, 7.5, 9, 'green'); m.b(2.2, 5.5, 6.9, 2.8, 7.6, 9.1, 'gold')
m.b(15.5, 2.5, 7.5, 16, 4, 8.5, 'gold')
deco('toy_train', False, 0, 'Tren de Juguete', 'Toy Train', m,
     shaped('navidadmod:toy_train', 1, ['RBY', 'III'], {'R': mc('red_wool'), 'B': mc('blue_wool'), 'Y': mc('yellow_wool'), 'I': mc('iron_nugget')}))
# --- Pila de regalos decorativa (NO se abre)
m = M()
m.b(1.5, 0, 1.5, 10.5, 6, 10.5, 'red'); m.b(5.5, 0, 1.45, 6.6, 6, 10.55, 'gold'); m.b(1.45, 0, 5.5, 10.55, 6, 6.6, 'gold')
m.b(8.5, 0, 8, 15, 5, 14.5, 'blue'); m.b(11.2, 0, 7.95, 12.3, 5, 14.55, 'white'); m.b(8.45, 0, 10.7, 15.05, 5, 11.8, 'white')
m.b(3.5, 6, 3.5, 8.5, 10, 8.5, 'green'); m.b(5.5, 6, 3.45, 6.6, 10, 8.55, 'red'); m.b(3.45, 6, 5.5, 8.55, 10, 6.6, 'red')
m.b(4, 10, 5.3, 6, 12, 6.7, 'gold'); m.b(6, 10, 5.3, 8, 12, 6.7, 'gold'); m.b(5.4, 10, 5.4, 6.6, 11, 6.6, 'gold_d')
deco('gift_stack', False, 0, 'Pila de Regalos (decorativa)', 'Gift Stack (decorative)', m,
     shapeless('navidadmod:gift_stack', 1, [mc('paper'), mc('paper'), mc('red_dye'), mc('green_dye')]))
# --- Campanas colgantes (pared)
m = M()
m.b(3.5, 12, 14, 12.5, 13.5, 16, 'wood_dark')
m.b(5, 6.5, 13.5, 7.7, 12, 15.5, 'gold'); m.b(4.5, 5.5, 13.2, 8.2, 6.8, 15.8, 'gold_d'); m.b(5.9, 4.8, 14, 6.8, 5.6, 15, 'gold_d')
m.b(8.5, 6.5, 13.5, 11.2, 12, 15.5, 'gold'); m.b(8, 5.5, 13.2, 11.7, 6.8, 15.8, 'gold_d'); m.b(9.4, 4.8, 14, 10.3, 5.6, 15, 'gold_d')
m.b(6.3, 12.5, 12.6, 8, 14.5, 13.8, 'red'); m.b(8, 12.5, 12.6, 9.7, 14.5, 13.8, 'red'); m.b(7.5, 12.8, 12.3, 8.5, 14, 12.7, 'red_d')
m.b(4.5, 11.5, 12.8, 6, 12.3, 14.2, 'leaf'); m.b(10, 11.5, 12.8, 11.5, 12.3, 14.2, 'leaf')
deco('bells_wall', True, 0, 'Campanas Colgantes', 'Hanging Bells', m,
     shapeless('navidadmod:bells_wall', 1, [mc('bell'), mc('red_dye'), mc('string')]))
# ----------------------------------------------------------------- loot de regalos
def tier(entries):
    pools = []
    es = []
    for e in entries:
        item, wgt = e[0], e[1]
        ent = {"type": "minecraft:item", "name": item, "weight": wgt}
        if len(e) > 2:
            ent["functions"] = [{"function": "minecraft:set_count",
                                 "count": {"type": "minecraft:uniform", "min": e[2], "max": e[3]}}]
        es.append(ent)
    return {"type": "minecraft:chest", "pools": [{"rolls": 1, "entries": es}]}


N = lambda n: 'navidadmod:' + n
LOOT = {
    'red': [(mc('cookie'), 8, 2, 8), (mc('bread'), 6, 1, 4), (mc('apple'), 6, 1, 3), (mc('sweet_berries'), 5, 3, 8),
            (mc('snowball'), 4, 4, 12), (mc('coal'), 4, 2, 6), (mc('iron_nugget'), 4, 3, 9), (mc('cake'), 2),
            (N('ornament_candy_cane'), 6, 1, 3), (N('ornament_gingerbread'), 6, 1, 3), (N('ornament_ball_red'), 4, 1, 3),
            (N('ornament_bell'), 4, 1, 2)],
    'green': [(mc('cooked_beef'), 6, 2, 5), (mc('golden_carrot'), 5, 2, 5), (mc('emerald'), 4, 1, 3),
              (mc('experience_bottle'), 4, 2, 5), (mc('firework_rocket'), 6, 3, 8), (mc('ender_pearl'), 2, 1, 2),
              (mc('lapis_lazuli'), 5, 4, 10), (N('snowman'), 2), (N('wreath'), 2), (N('ornament_holly'), 5, 1, 3),
              (N('ornament_ball_green'), 4, 1, 3)],
    'blue': [(mc('diamond'), 3, 1, 2), (mc('emerald'), 6, 2, 5), (mc('gold_ingot'), 8, 2, 6), (mc('iron_ingot'), 8, 3, 8),
             (mc('golden_apple'), 2), (mc('ender_pearl'), 3, 1, 3), (N('santa'), 2), (N('reindeer'), 2),
             (N('snow_globe'), 2), (N('ornament_snowflake'), 6, 2, 4), (N('ornament_ball_silver'), 4, 1, 3),
             (N('ornament_ball_blue'), 4, 1, 3)],
    'gold': [(mc('netherite_scrap'), 3, 1, 3), (mc('diamond'), 8, 2, 5), (mc('totem_of_undying'), 3),
             (mc('enchanted_golden_apple'), 3), (mc('elytra'), 1), (mc('nether_star'), 1), (mc('diamond_block'), 1),
             (mc('emerald_block'), 3, 1, 2), (mc('gold_block'), 4, 1, 3), (N('christmas_star'), 4),
             (N('ornament_ball_gold'), 6, 2, 5), (N('nutcracker'), 3)],
    'purple': [(mc(f'music_disc_{d}'), 4) for d in ('cat', 'blocks', 'chirp', 'far', 'mall', 'mellohi', 'stal', 'strad', 'ward', 'wait')]
              + [(mc('jukebox'), 3), (mc('note_block'), 4, 1, 4), (N('candle'), 3), (N('fairy_lights'), 4, 1, 3),
                 (N('ornament_ball_purple'), 4, 1, 3)],
    'pink': [(mc('cake'), 4), (mc('pumpkin_pie'), 6, 1, 4), (mc('cookie'), 8, 4, 12), (mc('honey_bottle'), 4, 1, 3),
             (mc('golden_apple'), 2), (N('cat_plush'), 3), (N('monster_plush'), 3), (N('robot_plush'), 3),
             (N('bat_figure'), 3), (N('capsule'), 3), (N('ornament_cat'), 4), (N('ornament_monster'), 4),
             (N('ornament_robot'), 4), (N('ornament_bat'), 4), (N('ornament_capsule'), 4), (N('ornament_ball_pink'), 4, 1, 3)],
}



_n = lambda n: 'navidadmod:' + n
for _t, _l in (('green', [('gingerbread_house', 2), ('lantern', 3), ('mistletoe', 3)]),
               ('blue', [('sleigh', 2), ('penguin', 2), ('polar_bear', 2), ('angel', 2)]),
               ('red', [('cocoa_mug', 3), ('cookie_plate', 3), ('bells_wall', 2)]),
               ('pink', [('elf', 3), ('toy_train', 3), ('gift_stack', 3), ('candy_cane_big', 3), ('wall_snowflake', 3)])):
    LOOT[_t] += [(_n(a_), b_) for a_, b_ in _l]

# ----------------------------------------------------------------- ESCRIBIR TODO
def main():
    lang_es, lang_en = {}, {}
    both = lambda k, es, en: (lang_es.__setitem__(k, es), lang_en.__setitem__(k, en))
    both('itemGroup.navidadmod', 'Navidad', 'Christmas')
    both('container.navidadmod.gift', 'Contenido del regalo (staff)', 'Gift contents (staff)')
    both('message.navidadmod.gift_opened', '¡Abriste un regalo y encontraste: %s!', 'You opened a gift and found: %s!')
    both('message.navidadmod.tree_star_full', 'La punta del árbol está ocupada.', 'The top of the tree is occupied.')
    both('message.navidadmod.tree_full', 'Esta parte del árbol ya no tiene espacio para más adornos.',
         'This part of the tree has no more room for ornaments.')
    both('block.navidadmod.christmas_tree', 'Árbol de Navidad', 'Christmas Tree')
    both('block.navidadmod.christmas_star', 'Estrella de Navidad', 'Christmas Star')

    bs = os.path.join(ASSETS, 'blockstates'); bm = os.path.join(ASSETS, 'models/block'); im = os.path.join(ASSETS, 'models/item')
    tdir = os.path.join(ASSETS, 'textures')

    # --- arbol
    empty = {"elements": [], "textures": {"particle": "navidadmod:block/c/leaf"}}
    wj(os.path.join(bm, 'empty.json'), empty)
    variants = {}
    for l in range(4):
        wj(os.path.join(bm, f'christmas_tree_{l}.json'), tree_layer(l))
        for dx in range(3):
            for dz in range(3):
                key = f'dx={dx},dz={dz},layer={l}'
                variants[key] = {'model': f'{MOD}:block/christmas_tree_{l}' if (dx == 1 and dz == 1) else f'{MOD}:block/empty'}
    wj(os.path.join(bs, 'christmas_tree.json'), {'variants': variants})
    wj(os.path.join(im, 'christmas_tree.json'), tree_item_model())
    # --- estrella
    wj(os.path.join(bm, 'christmas_star.json'), star_model().js())
    wj(os.path.join(bs, 'christmas_star.json'), {'variants': {'': {'model': f'{MOD}:block/christmas_star'}}})
    wj(os.path.join(im, 'christmas_star.json'), {'parent': f'{MOD}:block/christmas_star'})
    # --- regalos
    for (t, wrap, rib, acc, es, en) in GIFTS:
        wj(os.path.join(bm, f'gift_{t}.json'), gift_model(wrap, rib, acc, False).js())
        wj(os.path.join(bm, f'gift_{t}_open.json'), gift_model(wrap, rib, acc, True).js())
        v = {}
        for f, y in (('north', 0), ('east', 90), ('south', 180), ('west', 270)):
            v[f'facing={f},opening=false'] = {'model': f'{MOD}:block/gift_{t}', 'y': y}
            v[f'facing={f},opening=true'] = {'model': f'{MOD}:block/gift_{t}_open', 'y': y}
        wj(os.path.join(bs, f'gift_{t}.json'), {'variants': v})
        wj(os.path.join(im, f'gift_{t}.json'), {'parent': f'{MOD}:block/gift_{t}'})
        both(f'block.{MOD}.gift_{t}', f'Regalo {es} (Caja Sorpresa)', f'{en} Gift (Blind Box)')
        wj(os.path.join(DATA, 'loot_tables/blocks', f'gift_{t}.json'), {
            "type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{
                "type": "minecraft:item", "name": f'{MOD}:gift_{t}',
                "functions": [{"function": "minecraft:copy_nbt", "source": "block_entity", "ops": [
                    {"source": k, "target": "BlockEntityTag." + k, "op": "replace"} for k in
                    ("Items", "LootTable", "LootTableSeed", "GiveAll")]}]}]}]})
        wj(os.path.join(DATA, 'loot_tables/gifts', f'{t}.json'), tier(LOOT[t]))
    # --- decoraciones
    for (name, wall, light, es, en, model, recipe) in DECOS:
        j = model.js()
        wj(os.path.join(bm, f'{name}.json'), j)
        wj(os.path.join(bs, f'{name}.json'), {'variants': {f'facing={f}': {'model': f'{MOD}:block/{name}', 'y': y}
                                                          for f, y in (('north', 0), ('east', 90), ('south', 180), ('west', 270))}})
        wj(os.path.join(im, f'{name}.json'), {'parent': f'{MOD}:block/{name}'})
        both(f'block.{MOD}.{name}', es, en)
        wj(os.path.join(DATA, 'recipes', f'{name}.json'), recipe)
    # modelos de marcos con textura reemplazable
    for n in (1, 2, 3):
        name = f'custom_{n}'
        j = json.load(open(os.path.join(bm, f'{name}.json'), encoding='utf-8'))
        j['textures']['pic'] = f'{MOD}:block/{name}'
        j['elements'].append({'from': [3, 4, 6.9], 'to': [13, 14, 7], 'faces': {'north': {'texture': '#pic', 'uv': [0, 0, 16, 16]}}})
        j['elements'].append({'from': [3, 4, 9], 'to': [13, 14, 9.1], 'faces': {'south': {'texture': '#pic', 'uv': [0, 0, 16, 16]}}})
        wj(os.path.join(bm, f'{name}.json'), j)
        os.makedirs(os.path.join(tdir, 'block'), exist_ok=True)
        SPRITES[f'custom_{n}'].save(os.path.join(tdir, 'block', f'{name}.png'))
    # loot de bloques simples
    simple = ['christmas_star'] + [d[0] for d in DECOS]
    for name in simple:
        wj(os.path.join(DATA, 'loot_tables/blocks', f'{name}.json'), {
            "type": "minecraft:block", "pools": [{"rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
                                                   "entries": [{"type": "minecraft:item", "name": f'{MOD}:{name}'}]}]})
    # --- adornos
    os.makedirs(os.path.join(tdir, 'item'), exist_ok=True)
    for (c, col, es, en) in BALLS:
        wj(os.path.join(im, f'ornament_ball_{c}.json'), ball_model(col).js())
        both(f'item.{MOD}.ornament_ball_{c}', f'Bola Navideña {es}', f'{en} Bauble')
        wj(os.path.join(DATA, 'recipes', f'ornament_ball_{c}.json'),
           shapeless(f'{MOD}:ornament_ball_{c}', 2, [mc('glass_pane'), mc(BALL_DYE[c])]))
    for (n, es, en) in ORN_TRAD + ORN_CARTOON:
        SPRITES[n].save(os.path.join(tdir, 'item', f'ornament_{n}.png'))
        wj(os.path.join(im, f'ornament_{n}.json'), {'parent': 'minecraft:item/generated',
                                                     'textures': {'layer0': f'{MOD}:item/ornament_{n}'}})
        both(f'item.{MOD}.ornament_{n}', f'Adorno: {es}' if not n.startswith('custom') else es,
             f'Ornament: {en}' if not n.startswith('custom') else en)
    orn_rec = {
        'candy_cane': (1, ['sugar', 'red_dye', 'stick']), 'bell': (1, ['gold_nugget', 'gold_nugget', 'string']),
        'snowflake': (1, ['snowball', 'snowball', 'string']), 'gingerbread': (2, ['wheat', 'cocoa_beans', 'sugar']),
        'holly': (2, ['spruce_leaves', 'sweet_berries']),
        'cat': (1, ['paper', 'orange_dye', 'string']), 'capsule': (1, ['paper', 'lime_dye', 'snowball']),
        'bat': (1, ['paper', 'black_dye', 'coal']), 'monster': (1, ['paper', 'lime_dye', 'slime_ball']),
        'robot': (1, ['paper', 'light_gray_dye', 'iron_nugget']),
        'custom_1': (1, ['paper', 'paper', 'white_dye']), 'custom_2': (1, ['paper', 'paper', 'black_dye']),
        'custom_3': (1, ['paper', 'paper', 'glowstone_dust']),
    }
    for n, (cnt, ings) in orn_rec.items():
        wj(os.path.join(DATA, 'recipes', f'ornament_{n}.json'), shapeless(f'{MOD}:ornament_{n}', cnt, [mc(i) for i in ings]))
    # --- recetas arbol/estrella
    wj(os.path.join(DATA, 'recipes', 'christmas_tree.json'),
       shaped(f'{MOD}:christmas_tree', 1, ['LLL', 'LLL', ' S '], {'L': mc('spruce_leaves'), 'S': mc('spruce_log')}))
    wj(os.path.join(DATA, 'recipes', 'christmas_star.json'),
       shaped(f'{MOD}:christmas_star', 1, [' N ', 'NGN', ' N '], {'N': mc('gold_nugget'), 'G': mc('glowstone_dust')}))
    # colores (al final: ya se registraron todos los usados)
    for c in sorted(USED):
        os.makedirs(os.path.join(tdir, 'block/c'), exist_ok=True)
        Image.new('RGBA', (16, 16), rgb(c)).save(os.path.join(tdir, 'block/c', c + '.png'))
    # --- lang
    wj(os.path.join(ASSETS, 'lang/es_es.json'), lang_es)
    wj(os.path.join(ASSETS, 'lang/en_us.json'), lang_en)
    wj(os.path.join(ASSETS, 'lang/es_mx.json'), lang_es)
    wj(os.path.join(ASSETS, 'lang/es_cl.json'), lang_es)
    wj(os.path.join(ASSETS, 'lang/es_ar.json'), lang_es)
    # --- Content.java
    lines = ['package com.ashbis.navidadmod;', '', '// ARCHIVO GENERADO por tools/gen_assets.py - no editar a mano', '',
             'public final class Content {', '    private Content() {}', '',
             '    public static final String[] GIFTS = {' + ', '.join(f'"{g[0]}"' for g in GIFTS) + '};',
             '    public static final String[] ORNAMENTS = {' +
             ', '.join([f'"ball_{b[0]}"' for b in BALLS] + [f'"{o[0]}"' for o in ORN_TRAD + ORN_CARTOON]) + '};', '',
             '    public static final DecoSpec[] DECOS = {']
    for (name, wall, light, es, en, model, recipe) in DECOS:
        b = model.bounds()
        if b[3] - b[0] < 0.5: b[3] = b[0] + 0.5
        if b[5] - b[2] < 0.5: b[5] = b[2] + 0.5
        lines.append(f'        new DecoSpec("{name}", {str(wall).lower()}, {light}, {b[0]}, {b[1]}, {b[2]}, {b[3]}, {b[4]}, {b[5]}),')
    lines += ['    };', '', '    public static final int[][][] TIERS = {']
    for t in TIERS:
        lines.append('        {' + ', '.join('{%d, %d, %d}' % x for x in t) + '},')
    lines += ['    };', '}', '']
    os.makedirs(os.path.dirname(JAVA), exist_ok=True)
    open(JAVA, 'w', encoding='utf-8').write('\n'.join(lines))
    # tags: adornos
    print('OK', len(USED), 'colores,', len(DECOS), 'decoraciones')


main()
