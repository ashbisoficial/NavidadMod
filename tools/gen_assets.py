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
    yellow='f7e23b', tint='ffffff', lime='7ed957', cyan='40d9e6', wood='8a5a2b', wood_dark='5a3a1a', flame='ffb52e',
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
        USED.add(c)
        return s

    def t(s, x1, y1, z1, x2, y2, z2, tex, faces):
        """Plano con textura propia (p.ej. nieve animada) solo en las caras indicadas."""
        s.e.append(dict(a=(x1, y1, z1), b=(x2, y2, z2), c=None, tex=tex, faces=faces, rot=None))
        return s

    def fix_zfight(s):
        """Si dos cajas comparten un plano de cara (mismo lado) y se solapan, la posterior se
        adelanta 0.02 para evitar el parpadeo (z-fighting)."""
        els = [dict(e, a=list(e['a']), b=list(e['b'])) for e in s.e]
        eps = 0.02
        for j in range(len(els)):
            ej = els[j]
            if ej['rot']:
                continue
            for i in range(j):
                ei = els[i]
                if ei['rot']:
                    continue
                for ax in range(3):
                    o = [k for k in range(3) if k != ax]
                    ov = all(min(ei['b'][k], ej['b'][k]) - max(ei['a'][k], ej['a'][k]) > 0.01 for k in o)
                    if not ov:
                        continue
                    if abs(ei['b'][ax] - ej['b'][ax]) < 0.011 and ei is not ej:
                        ej['b'][ax] += eps
                    if abs(ei['a'][ax] - ej['a'][ax]) < 0.011:
                        ej['a'][ax] -= eps
        return els

    def js(s, particle=None):
        tex, els = {}, []
        for e in s.fix_zfight():
            if e['c'] is None:
                k = 't_' + e['tex']
                tex[k] = f'{MOD}:block/{e["tex"]}'
                els.append({'from': list(e['a']), 'to': list(e['b']),
                            'faces': {d: {'texture': '#' + k, 'uv': [0, 0, 16, 16]} for d in e['faces']}})
                continue
            k = 'c_' + e['c']
            tex[k] = f'{MOD}:block/c/{e["c"]}'
            el = {'from': list(e['a']), 'to': list(e['b']),
                  'faces': {d: ({'texture': '#' + k, 'uv': [0, 0, 16, 16], 'tintindex': 0} if e['c'] == 'tint'
                                else {'texture': '#' + k, 'uv': [0, 0, 16, 16]}) for d in
                            ('north', 'east', 'south', 'west', 'up', 'down')}}
            if e['rot']:
                o, ax, an = e['rot']
                el['rotation'] = {'origin': list(o), 'axis': ax, 'angle': an}
            els.append(el)
        first = next(k for k in tex)
        tex['particle'] = tex[particle] if particle else tex[first]
        if 'c_tint' in tex and particle is None:
            tex['particle'] = tex.get('c_dark_gray', tex['c_tint'])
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
# Perfil base del arbol (y0, y1, radio en px) sobre 64 px de alto: faldas finas y anchas + cuerpos mas angostos
GT = [(6, 9, 24), (9, 17, 20), (17, 20, 19), (20, 29, 15), (29, 32, 14), (32, 42, 11),
      (42, 45, 10), (45, 54, 7), (54, 57, 7), (57, 64, 3)]
SIZES = [('small', 3, 4, 'Pequeño', 'Small'), ('big', 5, 7, 'Grande', 'Big'), ('giant', 7, 10, 'Gigante', 'Giant')]
TREE_COLORS = [('green', 'Verde', 'Green', 'v'), ('snow', 'Nevado', 'Snowy', 'vs'), ('white', 'Blanco', 'White', 'w'),
               ('pink', 'Rosa', 'Pink', 'w'), ('light_blue', 'Celeste', 'Light Blue', 'w'), ('black', 'Negro', 'Black', 'w')]
TREE_DYE = {'snow': 'snow_block', 'white': 'white_dye', 'pink': 'pink_dye', 'light_blue': 'light_blue_dye', 'black': 'black_dye'}


def tree_name(size, color):
    return 'christmas_tree' if (size == 'small' and color == 'green') else f'christmas_tree_{size}_{color}'


def profile(W, H):
    rf, yf = 8 * W / 24.0, H / 4.0
    tiers = [(round(a_ * yf), round(b_ * yf), max(1, round(r_ * rf))) for (a_, b_, r_) in GT]
    trunk = (round(6 * yf), max(2, round(3 * rf)))  # altura visible, radio
    return tiers, trunk


PROFILES = {sz[0]: profile(sz[1], sz[2]) for sz in SIZES}
TREE_TEX = {
    'v': {'leaves': 'navidadmod:block/tree_leaves_g'},
    'vs': {'leaves': 'navidadmod:block/tree_leaves_g', 'snow': 'minecraft:block/snow'},
    'w': {'leaves': 'navidadmod:block/tree_leaves_w'},
}
for _k in TREE_TEX.values():
    _k.update({'log': 'minecraft:block/spruce_log', 'log_top': 'minecraft:block/spruce_log_top',
               'particle': 'minecraft:block/spruce_log'})


def _f(tex, uv, tint=False):
    d = {'texture': tex, 'uv': [round(v, 3) for v in uv]}
    if tint:
        d['tintindex'] = 0
    return d


def cell_model(size, kind, l, ox, oz):
    """Modelo de UNA celda del arbol: la parte del follaje que cae dentro de ese bloque (todo cabe en 0..16)."""
    W, Hh = next((s_[1], s_[2]) for s_ in SIZES if s_[0] == size)
    tiers, (th, tr) = PROFILES[size]
    els = []
    for (a_, b_, r_) in tiers:
        lo, hi = max(a_, 16 * l), min(b_, 16 * l + 16)
        if lo >= hi:
            continue
        x0, x1, z0, z1 = 8 - r_ - 16 * ox, 8 + r_ - 16 * ox, 8 - r_ - 16 * oz, 8 + r_ - 16 * oz
        cx0, cx1, cz0, cz1 = max(0, x0), min(16, x1), max(0, z0), min(16, z1)
        if cx0 >= cx1 or cz0 >= cz1:
            continue
        y0, y1 = lo - 16 * l, hi - 16 * l
        w_, d_, h_ = cx1 - cx0, cz1 - cz0, y1 - y0
        faces = {}
        if z0 >= 0: faces['north'] = _f('#leaves', [0, 0, w_, h_], True)
        if z1 <= 16: faces['south'] = _f('#leaves', [0, 0, w_, h_], True)
        if x0 >= 0: faces['west'] = _f('#leaves', [0, 0, d_, h_], True)
        if x1 <= 16: faces['east'] = _f('#leaves', [0, 0, d_, h_], True)
        if b_ <= 16 * l + 16: faces['up'] = _f('#leaves', [0, 0, w_, d_], True)
        if a_ >= 16 * l: faces['down'] = _f('#leaves', [0, 0, w_, d_], True)
        els.append({'from': [cx0, y0, cz0], 'to': [cx1, y1, cz1], 'faces': faces})
        if kind == 'vs' and b_ < 16 * l + 16:  # nieve sobre la parte alta
            sy1 = min(16, y1 + 1.3)
            sf = {'up': _f('#snow', [0, 0, w_, d_])}
            if z0 >= 0: sf['north'] = _f('#snow', [0, 0, w_, sy1 - y1])
            if z1 <= 16: sf['south'] = _f('#snow', [0, 0, w_, sy1 - y1])
            if x0 >= 0: sf['west'] = _f('#snow', [0, 0, d_, sy1 - y1])
            if x1 <= 16: sf['east'] = _f('#snow', [0, 0, d_, sy1 - y1])
            els.append({'from': [cx0, y1, cz0], 'to': [cx1, sy1, cz1], 'faces': sf})
    if ox == 0 and oz == 0:  # tronco
        top = min(16, 16 * Hh - 4 - 16 * l)
        if top > 0:
            w_ = 2 * tr
            els.insert(0, {'from': [8 - tr, 0, 8 - tr], 'to': [8 + tr, top, 8 + tr], 'faces': {
                **{d: _f('#log', [0, 0, w_, top]) for d in ('north', 'south', 'east', 'west')},
                **{d: _f('#log_top', [0, 0, w_, w_]) for d in ('up', 'down')}}})
        if l == 0:
            sr = min(8, tr + 2)
            els.append({'from': [8 - sr, 0, 8 - sr], 'to': [8 + sr, 1.5, 8 + sr], 'faces': {
                d: _f('#planks', [0, 0, 2 * sr, 1.5 if d not in ('up', 'down') else 2 * sr])
                for d in ('north', 'south', 'east', 'west', 'up', 'down')}})
    if not els:
        return None
    return {'parent': 'minecraft:block/block', 'render_type': 'minecraft:cutout_mipped', 'textures': {**TREE_TEX[kind], 'planks': 'minecraft:block/dark_oak_planks'}, 'elements': els}


def tree_item_model(size, kind):
    W, Hh = next((s_[1], s_[2]) for s_ in SIZES if s_[0] == size)
    tiers, (th, tr) = PROFILES[size]
    k = 1.0 / Hh
    els = [{'from': [8 - tr * k, 0, 8 - tr * k], 'to': [8 + tr * k, 14, 8 + tr * k],
            'faces': {d: _f('#log', [0, 0, 2 * tr * k, 14]) for d in ('north', 'south', 'east', 'west')}}]
    for (a_, b_, r_) in tiers:
        rr = r_ * k
        h_ = (b_ - a_) * k
        els.append({'from': [8 - rr, a_ * k, 8 - rr], 'to': [8 + rr, b_ * k, 8 + rr], 'faces': {
            **{d: _f('#leaves', [0, 0, 2 * rr, h_], True) for d in ('north', 'south', 'east', 'west')},
            **{d: _f('#leaves', [0, 0, 2 * rr, 2 * rr], True) for d in ('up', 'down')}}})
    return {'parent': 'minecraft:block/block', 'render_type': 'minecraft:cutout_mipped', 'textures': TREE_TEX[kind], 'elements': els}


def make_leaf_texture():
    import random
    rnd = random.Random(42)
    img = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(16):
            if rnd.random() < 0.2:
                continue
            v = rnd.randint(200, 255)
            if (x + y) % 5 == 0:
                v = max(150, v - 60)
            img.putpixel((x, y), (v, v, v, 255))
    os.makedirs(os.path.join(ASSETS, 'textures/block'), exist_ok=True)
    img.save(os.path.join(ASSETS, 'textures/block/tree_leaves_w.png'))


make_leaf_texture()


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


def light_ornament(cols):
    m = M()
    pts = [(2, 9), (5, 6.5), (8, 9), (11, 6.5), (14, 9)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        m.b(min(x1, x2), min(y1, y2), 7.7, max(x1, x2) + .4, max(y1, y2) + .4, 8.3, 'black')
    for (x, y), c in zip(pts, cols):
        m.b(x - 1.2, y - 3.2, 6.8, x + 1.2, y - .4, 9.2, c)
        m.b(x - .5, y - .4, 7.4, x + .5, y + .6, 8.6, 'dark_gray')
    return m


LIGHT_ORN = [('lights_warm', 'Luces para Árbol Cálidas', 'Warm Tree Lights', ['flame', 'yellow', 'flame', 'yellow', 'flame'],
              ['string', 'glowstone_dust', 'orange_dye', 'gold_nugget']),
             ('lights_cool', 'Luces para Árbol Frías', 'Cool Tree Lights', ['white', 'light_blue', 'white', 'cyan', 'light_blue'],
              ['string', 'glowstone_dust', 'light_blue_dye', 'iron_nugget']),
             ('lights_multi', 'Luces para Árbol de Colores', 'Multicolor Tree Lights', ['red', 'lime', 'light_blue', 'yellow', 'pink'],
              ['string', 'glowstone_dust', 'red_dye', 'green_dye', 'blue_dye'])]

_LC = [('red', 'Rojas', 'Red', 'red', 'red_dye'), ('green', 'Verdes', 'Green', 'lime', 'green_dye'),
       ('blue', 'Azules', 'Blue', 'blue', 'blue_dye'), ('purple', 'Moradas', 'Purple', 'purple', 'purple_dye'),
       ('pink', 'Rosas', 'Pink', 'pink', 'pink_dye'), ('white', 'Blancas', 'White', 'white', 'white_dye'),
       ('orange', 'Naranjas', 'Orange', 'orange', 'orange_dye')]
for (k, es, en, col, dye) in _LC:
    LIGHT_ORN.append((f'lights_{k}', f'Luces para Árbol {es}', f'{en} Tree Lights', [col] * 5,
                      ['string', 'glowstone_dust', dye]))


def garland_ornament(kind):
    m = M()
    pts = [(1, 12), (4, 9.5), (8, 8.2), (12, 9.5), (15, 12)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        m.b(min(x1, x2), min(y1, y2) - 1, 7.2, max(x1, x2) + .6, max(y1, y2) + 1, 8.8, 'leaf_dark' if kind != 'tinsel' else 'silver')
        m.b(min(x1, x2) + .3, min(y1, y2) - .6, 6.9, max(x1, x2) + .3, max(y1, y2) + .6, 7.2, 'leaf' if kind != 'tinsel' else 'white')
    if kind == 'berries':
        for (x, y) in ((3, 10.2), (6, 8.7), (10, 8.7), (13, 10.7)):
            m.b(x - .6, y - .6, 6.2, x + .6, y + .6, 7, 'red')
    elif kind == 'gold':
        for (x, y) in ((3, 10.2), (6, 8.7), (10, 8.7), (13, 10.7)):
            m.b(x - .7, y - .7, 6.2, x + .7, y + .7, 7, 'gold')
    elif kind == 'snow':
        for (x1, y1, x2, y2) in ((2, 11.3, 4.5, 12), (5, 9.6, 8, 10.2), (8.5, 9.4, 11.5, 10), (12, 10.8, 14.5, 11.5)):
            m.b(x1, y1, 6.8, x2, y2, 9.2, 'white')
    elif kind == 'tinsel':
        for (x, y) in ((3, 10.2), (8, 8), (12.5, 10.2)):
            m.b(x - .6, y - .6, 6.2, x + .6, y + .6, 7, 'red')
    return m


GARL_ORN = [('garland_berries', 'Guirnalda con Bayas', 'Berry Garland', 'berries', ['string', 'spruce_leaves', 'sweet_berries']),
            ('garland_gold', 'Guirnalda Dorada', 'Golden Garland', 'gold', ['string', 'spruce_leaves', 'gold_nugget']),
            ('garland_snow', 'Guirnalda Nevada', 'Snowy Garland', 'snow', ['string', 'spruce_leaves', 'snowball']),
            ('garland_tinsel', 'Guirnalda Plateada', 'Tinsel Garland', 'tinsel', ['string', 'paper', 'iron_nugget'])]

ORN_TRAD = [('candy_cane', 'Bastón de Caramelo', 'Candy Cane'), ('bell', 'Campanita', 'Little Bell'),
            ('snowflake', 'Copo de Nieve', 'Snowflake'), ('gingerbread', 'Galleta de Jengibre', 'Gingerbread Man'),
            ('holly', 'Acebo', 'Holly')]
ORN_CARTOON = [('cat', 'Gatito Naranja', 'Orange Kitten'), ('capsule', 'Bola de Caramelo', 'Candy Ball'),
               ('bat', 'Murciélago', 'Little Bat'), ('monster', 'Monstruito Verde', 'Green Monster'),
               ('robot', 'Robotito', 'Little Robot')]

LEAF_DECO = [('leaf_deco_green', 'Hojas Decorables (Guirnalda de Bloque)', 'Decorable Leaves (Block Garland)', None, None, 4),
             ('leaf_deco_snow', 'Hojas Decorables Nevadas', 'Snowy Decorable Leaves', None, 'snowball', 1),
             ('leaf_deco_white', 'Hojas Decorables Blancas', 'White Decorable Leaves', (255, 255, 255), 'white_dye', 1),
             ('leaf_deco_pink', 'Hojas Decorables Rosadas', 'Pink Decorable Leaves', (255, 168, 208), 'pink_dye', 1),
             ('leaf_deco_light_blue', 'Hojas Decorables Celestes', 'Light Blue Decorable Leaves', (154, 219, 255), 'light_blue_dye', 1),
             ('leaf_deco_black', 'Hojas Decorables Negras', 'Black Decorable Leaves', (43, 43, 48), 'black_dye', 1)]
# (la receta verde es 2x2 de hojas de abeto; la nevada es sin forma: bloque verde + bola de nieve)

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
# --- Wreath (pared) en 6 acabados: normal, nevado, blanco, rosado, celeste, negro
WREATH_PAL = [
    ('wreath', 'Corona Navideña', 'Christmas Wreath', ('leaf_dark', 'leaf', 'red', 'red', 'red_d'), False, None),
    ('wreath_snow', 'Corona Navideña Nevada', 'Snowy Christmas Wreath', ('leaf_dark', 'leaf', 'red', 'red', 'red_d'), True, 'snowball'),
    ('wreath_white', 'Corona Navideña Blanca', 'White Christmas Wreath', ('silver', 'white', 'red', 'red', 'red_d'), False, 'white_dye'),
    ('wreath_pink', 'Corona Navideña Rosada', 'Pink Christmas Wreath', ('pink_d', 'pink', 'white', 'white', 'silver'), False, 'pink_dye'),
    ('wreath_light_blue', 'Corona Navideña Celeste', 'Light Blue Christmas Wreath', ('light_blue_d', 'light_blue', 'white', 'white', 'silver'), False, 'light_blue_dye'),
    ('wreath_black', 'Corona Navideña Negra', 'Black Christmas Wreath', ('dark_gray', 'black', 'gold', 'gold', 'gold_d'), False, 'black_dye'),
]


def wreath_wall(pal, snowy):
    dk, lf, bry, bow, bowd = pal
    m = M()
    for (a, b2) in (((4, 12, 13), (12, 14, 16)), ((4, 2, 13), (12, 4, 16)), ((2, 4, 13), (4, 12, 16)), ((12, 4, 13), (14, 12, 16)),
                    ((3, 3, 13), (4, 4, 16)), ((12, 3, 13), (13, 4, 16)), ((3, 12, 13), (4, 13, 16)), ((12, 12, 13), (13, 13, 16))):
        m.b(*a, *b2, dk)
    for (a, b2) in (((4.5, 11.5, 12.6), (11.5, 13.5, 13)), ((4.5, 2.5, 12.6), (11.5, 4.5, 13)),
                    ((2.5, 4.5, 12.6), (4.5, 11.5, 13)), ((11.5, 4.5, 12.6), (13.5, 11.5, 13))):
        m.b(*a, *b2, lf)
    if snowy:
        for (a, b2) in (((4.5, 13.3, 12.4), (8, 14.2, 13)), ((9, 13.3, 12.4), (12, 14.2, 13)), ((2.3, 10, 12.4), (3.2, 12, 13)),
                        ((12.8, 9, 12.4), (13.7, 11, 13)), ((5, 4.2, 12.4), (7, 4.8, 13))):
            m.b(*a, *b2, 'white')
    for (x, y) in ((3, 8), (13, 7), (8, 13), (6, 12.8)):
        m.b(x - .5, y - .5, 12.2, x + .5, y + .5, 12.6, bry)
    m.b(5.5, 1, 12, 8, 3.5, 12.6, bow); m.b(8, 1, 12, 10.5, 3.5, 12.6, bow); m.b(7.3, 1.7, 11.8, 8.7, 3, 12.2, bowd)
    m.b(6, 0, 12.2, 7, 1.5, 12.6, bowd); m.b(9, 0, 12.2, 10, 1.5, 12.6, bowd)
    return m


for (wn, wes, wen, wpal, wsn, wdye) in WREATH_PAL:
    deco(wn, True, 0, wes, wen, wreath_wall(wpal, wsn),
         shaped('navidadmod:wreath', 1, ['LLL', 'LBL', 'LLL'], {'L': mc('spruce_leaves'), 'B': mc('sweet_berries')}) if wdye is None else
         shapeless(f'navidadmod:{wn}', 1, ['navidadmod:wreath', mc(wdye)]))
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
# --- Calcetin colgando de una guirnalda (cuerda hasta la guirnalda de la celda de arriba)
STOCKING_HANG = M()
STOCKING_HANG.e = list(m.e)
STOCKING_HANG.b(7.6, 15.5, 14, 8.4, 26.5, 14.8, 'gold')
STOCKING_HANG.b(7.2, 25, 13.6, 8.8, 27, 15.2, 'gold_d')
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

# ================================================================= CORONA PARA PUERTAS
DOORS = ['oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'bamboo', 'crimson', 'warped', 'iron']
DOOR_ES = dict(oak='Roble', spruce='Abeto', birch='Abedul', jungle='Jungla', acacia='Acacia', dark_oak='Roble Oscuro',
               mangrove='Manglar', cherry='Cerezo', bamboo='Bambú', crimson='Carmesí', warped='Distorsionada', iron='Hierro')
DOOR_EN = dict(oak='Oak', spruce='Spruce', birch='Birch', jungle='Jungle', acacia='Acacia', dark_oak='Dark Oak',
               mangrove='Mangrove', cherry='Cherry', bamboo='Bamboo', crimson='Crimson', warped='Warped', iron='Iron')


def wreath_door_model(pal=('leaf_dark', 'leaf', 'red', 'red', 'red_d'), snowy=False):
    """Corona a ambos lados del panel de la puerta (panel base en x 0..3; se rota con la misma 'y' que la puerta)."""
    dk, lf, bry, bow_c, bowd = pal
    m = M()
    for side in ('in', 'out'):
        if side == 'in':
            base = (3.0, 4.0); over = (4.0, 4.4); berry = (4.4, 4.9); bow = (4.4, 5.0)
        else:
            base = (-1.0, 0.0); over = (-1.4, -1.0); berry = (-1.9, -1.4); bow = (-2.0, -1.4)
        rects = ((4, 12, 12, 14), (4, 2, 12, 4), (2, 4, 4, 12), (12, 4, 14, 12), (3, 3, 4, 4), (12, 3, 13, 4), (3, 12, 4, 13), (12, 12, 13, 13))
        for (z1, y1, z2, y2) in rects:
            m.b(base[0], y1, z1, base[1], y2, z2, dk)
        for (z1, y1, z2, y2) in ((4.5, 11.5, 11.5, 13.5), (4.5, 2.5, 11.5, 4.5), (2.5, 4.5, 4.5, 11.5), (11.5, 4.5, 13.5, 11.5)):
            m.b(over[0], y1, z1, over[1], y2, z2, lf)
        for (z, y) in ((3, 8), (13, 7), (8, 13), (6, 12.8), (10.5, 3.2), (4.5, 3.8)):
            m.b(berry[0], y - .5, z - .5, berry[1], y + .5, z + .5, bry)
        m.b(bow[0], 0.8, 5.5, bow[1], 3.4, 8, bow_c); m.b(bow[0], 0.8, 8, bow[1], 3.4, 10.5, bow_c)
        m.b(bow[0], 1.5, 7.3, bow[1], 2.8, 8.7, bowd)
        m.b(bow[0], 0, 6, bow[1], 1.2, 7, bowd); m.b(bow[0], 0, 9, bow[1], 1.2, 10, bowd)
        if snowy:
            for (z1, y1, z2, y2) in ((4.5, 13.3, 8, 14.2), (9, 13.3, 12, 14.2), (2.3, 10, 3.2, 12), (12.8, 9, 13.7, 11)):
                m.b(over[0] - .1 if side == 'out' else over[0], y1, z1, over[1] + .1 if side == 'in' else over[1], y2, z2, 'white')
    return m





def wreath_trap_model(pal, snowy, kind):
    """Corona para trampilla: se deriva del modelo de puerta (panel x 0..3). kind: open | bottom | top."""
    src = wreath_door_model(pal, snowy)
    m = M()
    for e in src.e:
        (x1, y1, z1), (x2, y2, z2) = e['a'], e['b']
        is_in = min(x1, x2) >= 3.0
        if kind == 'open':
            if not is_in:
                continue
            na = (z1, y1, 16 - x1); nb = (z2, y2, 16 - x2)
        elif kind == 'bottom':
            na = (z1, x1, y1); nb = (z2, x2, y2)
        else:
            na = (z1, 16 - x1, y1); nb = (z2, 16 - x2, y2)
        a = tuple(min(na[i], nb[i]) for i in range(3)); b = tuple(max(na[i], nb[i]) for i in range(3))
        m.b(*a, *b, e['c'])
    return m


# ================================================================= LUCES (calidas, frias, tintables)
TINTS = set()
warm = ['flame', 'yellow', 'flame', 'yellow', 'orange']
cool = ['white', 'light_blue', 'white', 'cyan', 'light_blue']
tintc = ['tint'] * 5


def lights_wall(cols):
    m = M()
    for (x1, y1, x2, y2) in ((0, 13, 4, 13.5), (4, 12, 8, 12.5), (8, 12, 12, 12.5), (12, 13, 16, 13.5)):
        m.b(x1, y1, 15, x2, y2, 15.5, 'black')
    for (x, y), c in zip(((1.5, 13), (5, 12), (8.5, 12), (12, 12), (14.8, 13)), cols):
        m.b(x - .8, y - 2.2, 14.4, x + .8, y, 16, c)
        m.b(x - .3, y, 14.9, x + .3, y + .6, 15.5, 'black')
    return m


def icicles(cols):
    m = M()
    m.b(0, 14, 15, 16, 15, 15.8, 'black')
    for (x, ln), c in zip(((1.5, 5), (4.5, 9), (7.5, 6), (10.5, 10), (13.5, 7)), cols + cols[:1]):
        m.b(x, 14 - ln, 15.2, x + .5, 14, 15.6, 'dark_gray')
        m.b(x - .6, 14 - ln - 1.6, 14.8, x + 1.1, 14 - ln, 16, c)
    return m


def orb():
    m = M()
    m.b(5.5, 0, 5.5, 10.5, 1.2, 10.5, 'dark_gray')
    m.b(5, 1.2, 5, 11, 8.2, 11, 'tint'); m.b(4, 2.2, 4, 12, 7.2, 12, 'tint'); m.b(6.2, 8.2, 6.2, 9.8, 9.5, 9.8, 'dark_gray')
    m.b(7.2, 9.5, 7.2, 8.8, 11, 8.8, 'gold')
    return m


def stake():
    m = M()
    m.b(7.4, 0, 7.4, 8.6, 9, 8.6, 'dark_gray'); m.b(6.2, 0, 6.2, 9.8, 1, 9.8, 'dark_gray')
    m.b(6, 9, 6, 10, 13, 10, 'tint'); m.b(7, 13, 7, 9, 14.8, 9, 'tint'); m.b(5, 10, 7, 6, 12, 9, 'tint'); m.b(10, 10, 7, 11, 12, 9, 'tint')
    return m


def lreg(name, es, en, model, light, wall, rec, tint=False):
    deco(name, wall, light, es, en, model, rec)
    if tint:
        TINTS.add(name)


G, I, Sg = mc('glowstone_dust'), mc('string'), mc('glass_pane')
lreg('lights_warm', 'Luces Cálidas', 'Warm Lights', lights_wall(warm), 11, True, shapeless('navidadmod:lights_warm', 2, [I, G, mc('orange_dye')]))
lreg('lights_cool', 'Luces Frías', 'Cool Lights', lights_wall(cool), 9, True, shapeless('navidadmod:lights_cool', 2, [I, G, mc('light_blue_dye')]))
lreg('lights_tint', 'Luces Tintables (click con tinte)', 'Dyeable Lights (click with dye)', lights_wall(tintc), 9, True,
     shapeless('navidadmod:lights_tint', 2, [I, G, mc('white_dye')]), True)
lreg('icicles_warm', 'Luces Cascada Cálidas', 'Warm Icicle Lights', icicles(warm), 11, True, shapeless('navidadmod:icicles_warm', 2, [I, G, Sg, mc('orange_dye')]))
lreg('icicles_cool', 'Luces Cascada Frías', 'Cool Icicle Lights', icicles(cool), 9, True, shapeless('navidadmod:icicles_cool', 2, [I, G, Sg, mc('light_blue_dye')]))
lreg('icicles_tint', 'Luces Cascada Tintables', 'Dyeable Icicle Lights', icicles(tintc), 9, True,
     shapeless('navidadmod:icicles_tint', 2, [I, G, Sg, mc('white_dye')]), True)
for (k, es, en, col, dye) in _LC:
    cc = [col] * 5
    lreg(f'lights_{k}', f'Luces {es}', f'{en} Lights', lights_wall(cc), 10, True,
         shapeless(f'navidadmod:lights_{k}', 2, [I, G, mc(dye)]))
    lreg(f'icicles_{k}', f'Luces Cascada {es}', f'{en} Icicle Lights', icicles(cc), 10, True,
         shapeless(f'navidadmod:icicles_{k}', 2, [I, G, Sg, mc(dye)]))


lreg('glow_orb', 'Esfera Luminosa Tintable', 'Dyeable Glow Orb', orb(), 15, False,
     shapeless('navidadmod:glow_orb', 1, [mc('glass'), G, mc('white_dye')]), True)
lreg('glow_stake', 'Estaca Luminosa Tintable', 'Dyeable Glow Stake', stake(), 12, False,
     shapeless('navidadmod:glow_stake', 1, [mc('stick'), G, mc('white_dye')]), True)

# ================================================================= ANIMALES (originales, estilo bloques)
def animal_sheep():
    m = M()
    for (x, z) in ((4.5, 5.5), (9, 5.5), (4.5, 10.5), (9, 10.5)):
        m.b(x, 0, z, x + 2.5, 3.5, z + 2.5, 'dark_gray')
    m.b(3.5, 3, 4, 12.5, 10.5, 13, 'white'); m.b(5, 6, 0.8, 11, 11.5, 5, 'gray'); m.b(4.5, 11, 1.8, 11.5, 13, 5.6, 'white')
    m.b(3.4, 8.5, 2.2, 5, 10, 4, 'gray'); m.b(11, 8.5, 2.2, 12.6, 10, 4, 'gray')
    m.b(6, 9, 0.7, 7.2, 10.2, 0.8, 'black'); m.b(8.8, 9, 0.7, 10, 10.2, 0.8, 'black')
    return m


def animal_cow():
    m = M()
    for (x, z) in ((3.5, 4.5), (10, 4.5), (3.5, 11.5), (10, 11.5)):
        m.b(x, 0, z, x + 2.5, 4, z + 2.5, 'white'); m.b(x, 0, z, x + 2.5, 1, z + 2.5, 'dark_gray')
    m.b(3, 4, 4, 13, 11, 14, 'white'); m.b(3, 6, 6, 13.1, 10, 9.5, 'black'); m.b(8, 8, 11, 13.1, 11.1, 13.5, 'black')
    m.b(5, 6, 0.5, 11, 12, 5, 'white'); m.b(6, 6, 0, 10, 9, 0.6, 'pink'); m.b(6.5, 7, -0.05, 7.2, 7.7, 0, 'black'); m.b(8.8, 7, -0.05, 9.5, 7.7, 0, 'black')
    m.b(4, 11, 1.5, 5.2, 13, 2.8, 'tan'); m.b(10.8, 11, 1.5, 12, 13, 2.8, 'tan')
    m.b(5.8, 9.5, 0.4, 6.8, 10.5, 0.5, 'black'); m.b(9.2, 9.5, 0.4, 10.2, 10.5, 0.5, 'black')
    return m


def animal_pig():
    m = M()
    for (x, z) in ((4, 5.5), (9.5, 5.5), (4, 10.5), (9.5, 10.5)):
        m.b(x, 0, z, x + 2.5, 3, z + 2.5, 'pink_d')
    m.b(3, 2.5, 4, 13, 9, 13, 'pink'); m.b(5, 4, 0.8, 11, 10, 5, 'pink'); m.b(6.3, 4.5, 0.2, 9.7, 7.3, 0.8, 'pink_d')
    m.b(6.9, 5.3, 0.1, 7.5, 6.3, 0.2, 'black'); m.b(8.5, 5.3, 0.1, 9.1, 6.3, 0.2, 'black')
    m.b(5.9, 8, 0.7, 6.9, 9, 0.8, 'black'); m.b(9.1, 8, 0.7, 10.1, 9, 0.8, 'black')
    m.b(4.5, 10, 2, 6.2, 11.5, 3.6, 'pink_d'); m.b(9.8, 10, 2, 11.5, 11.5, 3.6, 'pink_d')
    return m


def animal_chicken():
    m = M()
    m.b(6, 0, 7, 7, 3, 8, 'orange'); m.b(9, 0, 7, 10, 3, 8, 'orange')
    m.b(5, 3, 5, 11, 9, 12, 'white'); m.b(3.8, 4.5, 6, 5, 8.5, 11, 'snow'); m.b(11, 4.5, 6, 12.2, 8.5, 11, 'snow')
    m.b(6.2, 9, 3.5, 9.8, 13.5, 7.5, 'white'); m.b(7, 10.3, 2.5, 9, 11.6, 3.5, 'yellow'); m.b(7.3, 13.5, 4.5, 8.7, 15, 6.5, 'red')
    m.b(7.4, 8.8, 3.2, 8.6, 10.3, 3.6, 'red'); m.b(6.3, 11.8, 3.4, 7, 12.6, 3.5, 'black'); m.b(9, 11.8, 3.4, 9.7, 12.6, 3.5, 'black')
    m.b(7, 8.5, 12, 9, 12, 13, 'white')
    return m


def animal_wolf():
    m = M()
    for (x, z) in ((5, 5), (9, 5), (5, 10), (9, 10)):
        m.b(x, 0, z, x + 2, 4, z + 2, 'silver')
    m.b(4.5, 3.5, 4, 11.5, 8.5, 12, 'silver'); m.b(5, 6, 1.5, 11, 11, 5.5, 'silver'); m.b(6.3, 6, 0.3, 9.7, 8.5, 1.5, 'snow')
    m.b(7.3, 7.6, 0.2, 8.7, 8.5, 0.3, 'black'); m.b(5, 11, 2.5, 6.5, 13, 4, 'gray'); m.b(9.5, 11, 2.5, 11, 13, 4, 'gray')
    m.b(6, 9.3, 1.4, 6.9, 10.2, 1.5, 'black'); m.b(9.1, 9.3, 1.4, 10, 10.2, 1.5, 'black')
    m.b(7, 5, 12, 9, 9, 14, 'silver'); m.b(4.4, 7.8, 4, 11.6, 8.8, 6, 'red')
    return m


def animal_panda():
    m = M()
    for (x, z, c) in ((3.5, 4.5, 'black'), (9.5, 4.5, 'black'), (3.5, 9.5, 'black'), (9.5, 9.5, 'black')):
        m.b(x, 0, z, x + 3, 4, z + 3, c)
    m.b(3.5, 3, 4, 12.5, 10, 12, 'white'); m.b(3.4, 6, 4.5, 12.6, 8, 11.5, 'black')
    m.b(4.5, 6, 0.5, 11.5, 12.5, 6.5, 'white'); m.b(4, 11.5, 2, 6, 13.5, 4, 'black'); m.b(10, 11.5, 2, 12, 13.5, 4, 'black')
    m.b(5.3, 8.5, 0.4, 7, 10.3, 0.5, 'black'); m.b(9, 8.5, 0.4, 10.7, 10.3, 0.5, 'black')
    m.b(7, 7.2, 0.3, 9, 8.4, 0.5, 'black'); m.b(6.2, 9.2, 0.3, 6.6, 9.7, 0.4, 'white'); m.b(9.4, 9.2, 0.3, 9.8, 9.7, 0.4, 'white')
    return m


def animal_rabbit():
    m = M()
    m.b(5, 0, 5, 7.5, 3, 9.5, 'tan'); m.b(8.5, 0, 5, 11, 3, 9.5, 'tan'); m.b(4.5, 2, 8, 11.5, 8, 13, 'tan')
    m.b(5.5, 6, 3, 10.5, 11, 8, 'tan'); m.b(5.8, 11, 4.5, 7.3, 16, 5.7, 'tan'); m.b(8.7, 11, 4.5, 10.2, 16, 5.7, 'tan')
    m.b(6.2, 7.5, 2.9, 7.2, 8.7, 3, 'black'); m.b(8.8, 7.5, 2.9, 9.8, 8.7, 3, 'black'); m.b(7.4, 6.5, 2.8, 8.6, 7.5, 3, 'pink')
    m.b(7, 4, 13, 9, 6, 14, 'white'); m.b(6.5, 3, 5, 9.5, 5.5, 7, 'white')
    return m


def animal_fox():
    m = M()
    for (x, z) in ((5, 5), (9, 5), (5, 10), (9, 10)):
        m.b(x, 0, z, x + 2, 4, z + 2, 'black')
    m.b(4.5, 3.5, 4, 11.5, 8.5, 12, 'orange'); m.b(5.5, 3.5, 3.9, 10.5, 7.5, 4, 'white'); m.b(5, 6, 1.5, 11, 11, 5.5, 'orange')
    m.b(6.3, 6, 0.3, 9.7, 8.3, 1.5, 'white'); m.b(7.3, 7.6, 0.2, 8.7, 8.4, 0.3, 'black')
    m.b(5, 11, 2.5, 6.8, 13.5, 4.2, 'orange'); m.b(9.2, 11, 2.5, 11, 13.5, 4.2, 'orange')
    m.b(5.2, 11, 2.4, 6.2, 12.2, 2.5, 'black'); m.b(9.8, 11, 2.4, 10.8, 12.2, 2.5, 'black')
    m.b(6, 9.3, 1.4, 6.9, 10.2, 1.5, 'black'); m.b(9.1, 9.3, 1.4, 10, 10.2, 1.5, 'black')
    m.b(6.5, 5, 12, 9.5, 9, 15, 'orange'); m.b(6.5, 5, 14.5, 9.5, 9, 16, 'white')
    return m


# ================================================================= GLOBOS DE NIEVE (nieve animada)
def snow_strip(seed, name):
    import random, math
    rnd = random.Random(seed)
    flakes = [(rnd.randrange(0, 14), rnd.randrange(0, 16), rnd.random() * 6.28) for _ in range(11)]
    frames = 8
    img = Image.new('RGBA', (16, 16 * frames), (0, 0, 0, 0))
    for f in range(frames):
        for (x0, y0, ph) in flakes:
            y = (y0 + 2 * f) % 16
            x = x0 + round(math.sin(ph + f * math.pi / 4))
            for dx in (0, 1):
                for dy in (0, 1):
                    xx, yy = min(15, max(0, x + dx)), (y + dy) % 16
                    img.putpixel((xx, f * 16 + yy), (255, 255, 255, 235) if (dx + dy) < 2 else (210, 230, 255, 200))
    os.makedirs(os.path.join(ASSETS, 'textures/block'), exist_ok=True)
    img.save(os.path.join(ASSETS, 'textures/block', name + '.png'))
    wj(os.path.join(ASSETS, 'textures/block', name + '.png.mcmeta'), {'animation': {'frametime': 3, 'interpolate': False}})


snow_strip(1, 'snow_a')
snow_strip(7, 'snow_b')


def scaled(model, k, ox=8, oy=0, oz=8):
    n = M()
    f = lambda v, o: o + (v - 8) * k
    for e in model.e:
        a, b = e['a'], e['b']
        rot = e['rot']
        if rot:
            (r0, r1, r2), ax, an = rot
            rot = ((f(r0, ox), oy + r1 * k, f(r2, oz)), ax, an)
        d = dict(e)
        d['a'] = (f(a[0], ox), oy + a[1] * k, f(a[2], oz)); d['b'] = (f(b[0], ox), oy + b[1] * k, f(b[2], oz)); d['rot'] = rot
        n.e.append(d)
    return n


def globe(fig, k=0.5):
    m = M()
    m.b(3, 0, 3, 13, 3, 13, 'wood_dark'); m.b(2.8, 3, 2.8, 13.2, 3.6, 13.2, 'gold')
    m.b(4, 3.6, 4, 12, 4.4, 12, 'white')
    for e in scaled(fig, k, 8, 4.4, 8).e:
        m.e.append(e)
    for (x1, z1, x2, z2, faces, t) in ((3.9, 3.8, 12.1, 3.85, ('north', 'south'), 'snow_a'), (3.9, 12.15, 12.1, 12.2, ('north', 'south'), 'snow_b'),
                                      (3.8, 3.9, 3.85, 12.1, ('east', 'west'), 'snow_b'), (12.15, 3.9, 12.2, 12.1, ('east', 'west'), 'snow_a')):
        m.t(x1, 4.5, z1, x2, 13.2, z2, t, faces)
    m.t(4.2, 13.1, 4.2, 11.8, 13.15, 11.8, 'snow_a', ('up', 'down'))
    m.b(3.5, 3.6, 3.5, 12.5, 13.6, 12.5, 'glass')
    return m


def tree_fig():
    m = M()
    m.b(7, 0, 7, 9, 3, 9, 'wood')
    for (y0, y1, r) in ((2, 6, 6), (6, 10, 4.5), (10, 14, 3), (14, 16, 1.5)):
        m.b(8 - r, y0, 8 - r, 8 + r, y1, 8 + r, 'leaf')
    m.b(7, 15, 7, 9, 16, 9, 'yellow')
    return m


MODELS = {d[0]: d[5] for d in DECOS}
GLOBES = [  # nombre, figura, ES, EN, ingrediente vanilla extra
    ('santa', MODELS['santa'], 'Santa Claus', 'Santa Claus', 'red_wool'),
    ('reindeer', MODELS['reindeer'], 'Reno', 'Reindeer', 'brown_wool'),
    ('snowman', MODELS['snowman'], 'Muñeco de Nieve', 'Snowman', 'carrot'),
    ('tree', tree_fig(), 'Arbolito', 'Little Tree', 'spruce_sapling'),
    ('penguin', MODELS['penguin'], 'Pingüino', 'Penguin', 'black_wool'),
    ('polar_bear', MODELS['polar_bear'], 'Oso Polar', 'Polar Bear', 'white_wool'),
    ('elf', MODELS['elf'], 'Elfo', 'Elf', 'green_wool'),
    ('angel', MODELS['angel'], 'Ángel', 'Angel', 'gold_nugget'),
    ('gingerbread', MODELS['gingerbread_house'], 'Casita de Jengibre', 'Gingerbread House', 'cookie'),
    ('kitten', MODELS['cat_plush'], 'Gatito', 'Kitten', 'cod'),
    ('sheep', animal_sheep(), 'Oveja', 'Sheep', 'mutton'),
    ('cow', animal_cow(), 'Vaca', 'Cow', 'leather'),
    ('pig', animal_pig(), 'Cerdito', 'Piggy', 'porkchop'),
    ('chicken', animal_chicken(), 'Gallina', 'Chicken', 'feather'),
    ('wolf', animal_wolf(), 'Lobito', 'Wolf Pup', 'bone'),
    ('panda', animal_panda(), 'Panda', 'Panda', 'bamboo'),
    ('rabbit', animal_rabbit(), 'Conejito', 'Bunny', 'rabbit_hide'),
    ('fox', animal_fox(), 'Zorrito', 'Fox', 'sweet_berries'),
]
for (n, fig, es, en, extra) in GLOBES:
    deco(f'globe_{n}', False, 4, f'Globo de Nieve: {es}', f'Snow Globe: {en}', globe(fig),
         shapeless(f'navidadmod:globe_{n}', 1, [mc('glass'), mc('snow_block'), mc(extra)]))


# ================================================================= GATITOS Y PELUCHES (para regalar)
def kitten(body, belly, stripe, ear='pink', hat=False, scarf=None, points=None):
    m = M()
    m.b(4, 0, 4.5, 12, 7, 11.5, body); m.b(5.5, 0, 4.3, 10.5, 5.5, 4.5, belly)
    m.b(3, 6, 2.5, 13, 13, 9.5, body); m.b(3, 13, 3, 6, 15.5, 6, points or body); m.b(10, 13, 3, 13, 15.5, 6, points or body)
    m.b(4, 13, 2.8, 5.2, 14.5, 3, ear); m.b(10.8, 13, 2.8, 12, 14.5, 3, ear)
    for x in (6.4, 7.6, 8.8):
        m.b(x, 12.2, 2.4, x + .6, 13.1, 2.5, stripe)
    m.b(4.8, 9, 2.4, 6.2, 10.8, 2.5, 'black'); m.b(9.8, 9, 2.4, 11.2, 10.8, 2.5, 'black')
    m.b(5.2, 10, 2.3, 5.6, 10.6, 2.4, 'white'); m.b(10.2, 10, 2.3, 10.6, 10.6, 2.4, 'white')
    m.b(6, 6.5, 2.4, 10, 8.8, 2.5, belly); m.b(7.4, 7.9, 2.3, 8.6, 8.7, 2.4, 'pink')
    m.b(1.5, 7.3, 2.4, 4.5, 7.7, 2.5, 'black'); m.b(11.5, 7.3, 2.4, 14.5, 7.7, 2.5, 'black')
    m.b(11, 0.5, 10, 13, 9, 12, points or body); m.b(11, 8, 10, 13, 9.4, 12, belly)
    m.b(5, 0, 3.5, 7, 1.5, 4.8, points or belly); m.b(9, 0, 3.5, 11, 1.5, 4.8, points or belly)
    if scarf:
        m.b(3.4, 5.5, 3.6, 12.6, 7, 10.6, scarf); m.b(9.5, 2.5, 3.5, 11.2, 6, 5, scarf)
    if hat:
        m.b(4, 13, 3, 12, 15, 9, 'red'); m.b(3.8, 12.7, 2.8, 12.2, 13.6, 9.2, 'white'); m.b(10.5, 14.5, 4.5, 13.5, 16, 7.5, 'red'); m.b(12.5, 14.6, 5.5, 14, 16, 7, 'white')
    return m


KITTENS = [('black', 'Negro', 'Black', kitten('black', 'dark_gray', 'dark_gray', 'pink'), ['black_wool', 'black_wool']),
           ('gray', 'Gris', 'Gray', kitten('gray', 'silver', 'dark_gray'), ['gray_wool', 'gray_wool']),
           ('white', 'Blanco', 'White', kitten('white', 'snow', 'silver'), ['white_wool', 'white_wool']),
           ('siamese', 'Siamés', 'Siamese', kitten('tan', 'white', 'wood_dark', 'pink', points='wood'), ['white_wool', 'brown_wool']),
           ('santa', 'Navideño', 'Christmas', kitten('orange', 'white', 'tabby', hat=True, scarf='green'), ['orange_wool', 'red_wool'])]
for (k, es, en, mod, wools) in KITTENS:
    deco(f'kitten_{k}', False, 0, f'Gatito {es}', f'{en} Kitten', mod,
         shapeless(f'navidadmod:kitten_{k}', 1, [mc(wools[0]), mc(wools[1]), mc('string'), mc('cod')]))
def dog(body, belly, ear, spots=None, hat=False, scarf=None, collar='red'):
    m = M()
    m.b(4, 0, 4.5, 12, 7, 11.5, body); m.b(5.5, 0, 4.3, 10.5, 5.5, 4.5, belly)
    m.b(3.5, 6, 2.5, 12.5, 13, 9.5, body)
    m.b(5.5, 6.3, 1, 10.5, 9.8, 2.5, belly); m.b(7, 8.8, 0.7, 9, 9.9, 1, 'black'); m.b(7.3, 6.4, 0.9, 8.7, 7.2, 1.1, 'pink')
    m.b(2, 6.5, 3.2, 3.6, 12.8, 6.8, ear); m.b(12.4, 6.5, 3.2, 14, 12.8, 6.8, ear)
    m.b(4.8, 10, 2.4, 6.2, 11.6, 2.5, 'black'); m.b(9.8, 10, 2.4, 11.2, 11.6, 2.5, 'black')
    m.b(5.2, 10.9, 2.3, 5.7, 11.4, 2.4, 'white'); m.b(10.2, 10.9, 2.3, 10.7, 11.4, 2.4, 'white')
    m.b(1.5, 7.3, 2.4, 4.5, 7.7, 2.5, 'black'); m.b(11.5, 7.3, 2.4, 14.5, 7.7, 2.5, 'black')
    m.b(11.3, 0.5, 10, 13.2, 9.5, 12, body); m.b(11.3, 8.5, 10, 13.2, 9.8, 12, belly)
    m.b(5, 0, 3.5, 7, 1.5, 4.8, belly); m.b(9, 0, 3.5, 11, 1.5, 4.8, belly)
    if collar:
        m.b(3.7, 5.6, 2.7, 12.3, 6.4, 9.3, collar); m.b(7.4, 4.6, 2.6, 8.6, 5.8, 3.0, 'gold')
    if spots:
        for (x1, y1, z1, x2, y2, z2) in ((4.5, 3, 4.4, 6.5, 5, 4.6), (9, 1.5, 4.4, 11, 3.5, 4.6), (4.3, 4.5, 11.4, 6.3, 6.5, 11.6),
                                         (10.3, 11.4, 5, 12.4, 12.6, 8), (4.2, 11.4, 5, 6.2, 12.6, 7.5), (7, 11.5, 2.4, 8.4, 12.9, 2.5)):
            m.b(x1, y1, z1, x2, y2, z2, spots)
    if scarf:
        m.b(3.4, 5.5, 3.6, 12.6, 7, 10.6, scarf); m.b(9.5, 2.5, 3.5, 11.2, 6, 5, scarf)
    if hat:
        m.b(4, 13, 3, 12, 15, 9, 'red'); m.b(3.8, 12.7, 2.8, 12.2, 13.6, 9.2, 'white'); m.b(10.5, 14.5, 4.5, 13.5, 16, 7.5, 'red'); m.b(12.5, 14.6, 5.5, 14, 16, 7, 'white')
    return m


DOGS = [('golden', 'Dorado', 'Golden', dog('tan', 'white', 'tabby'), ['yellow_wool', 'white_wool']),
        ('brown', 'Café', 'Brown', dog('brown', 'tan', 'wood_dark'), ['brown_wool', 'white_wool']),
        ('white', 'Blanco', 'White', dog('white', 'snow', 'silver', collar='blue'), ['white_wool', 'white_wool']),
        ('black', 'Negro', 'Black', dog('black', 'dark_gray', 'dark_gray', collar='gold'), ['black_wool', 'black_wool']),
        ('dalmatian', 'Dálmata', 'Dalmatian', dog('white', 'white', 'black', spots='black', collar='red'), ['white_wool', 'black_wool']),
        ('santa', 'Navideño', 'Christmas', dog('tan', 'white', 'tabby', hat=True, scarf='green', collar=None), ['yellow_wool', 'red_wool'])]
for (k, es, en, mod, wools) in DOGS:
    deco(f'dog_{k}', False, 0, f'Perrito {es}', f'{en} Puppy', mod,
         shapeless(f'navidadmod:dog_{k}', 1, [mc(wools[0]), mc(wools[1]), mc('string'), mc('bone')]))
PLUSH = [('sheep', animal_sheep(), 'Oveja', 'Sheep', 'white_wool', 'mutton'), ('cow', animal_cow(), 'Vaca', 'Cow', 'white_wool', 'leather'),
         ('pig', animal_pig(), 'Cerdito', 'Piggy', 'pink_wool', 'porkchop'), ('chicken', animal_chicken(), 'Gallina', 'Chicken', 'white_wool', 'feather'),
         ('wolf', animal_wolf(), 'Lobito', 'Wolf Pup', 'gray_wool', 'bone'), ('panda', animal_panda(), 'Panda', 'Panda', 'white_wool', 'bamboo'),
         ('rabbit', animal_rabbit(), 'Conejito', 'Bunny', 'brown_wool', 'rabbit_hide'), ('fox', animal_fox(), 'Zorrito', 'Fox', 'orange_wool', 'sweet_berries'),
         ('penguin', MODELS['penguin'], 'Pingüino', 'Penguin', 'black_wool', 'ink_sac'), ('polar_bear', MODELS['polar_bear'], 'Oso Polar', 'Polar Bear', 'white_wool', 'snowball')]
for (n, mod, es, en, wool, extra) in PLUSH:
    if n in ('penguin', 'polar_bear'):
        continue  # ya existen como figuras
    deco(f'{n}_plush', False, 0, f'Peluche {es}', f'{en} Plush', mod,
         shapeless(f'navidadmod:{n}_plush', 1, [mc(wool), mc(wool), mc('string'), mc(extra)]))
EXTRA_PRIZES = {
    'pink': [f'dog_{k[0]}' for k in DOGS] + [f'kitten_{k[0]}' for k in KITTENS] + [f'{p[0]}_plush' for p in PLUSH if p[0] not in ('penguin', 'polar_bear')],
    'purple': ['kitten_black', 'kitten_siamese', 'fox_plush', 'panda_plush', 'globe_santa', 'globe_reindeer', 'globe_tree'],
    'blue': ['globe_penguin', 'globe_polar_bear', 'globe_snowman', 'globe_wolf', 'lights_cool', 'glow_orb'],
    'green': ['globe_sheep', 'globe_pig', 'globe_cow', 'globe_chicken', 'kitten_gray', 'sheep_plush'],
    'red': ['lights_warm', 'icicles_warm', 'kitten_santa', 'globe_kitten'],
    'gold': ['globe_elf', 'globe_angel', 'globe_gingerbread', 'kitten_santa', 'icicles_tint', 'glow_stake'],
}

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
for _t, _l in EXTRA_PRIZES.items():
    LOOT[_t] += [(_n(a_), 2) for a_ in _l]

# ----------------------------------------------------------------- ESCRIBIR TODO
# ================================================================= DECORACION GRANDE (multibloque vertical)
TALLS = []  # (name, es, en, model, recipe, light)


def tall(name, es, en, model, recipe, light=0):
    TALLS.append((name, es, en, model, recipe, light))


def blob(m, cx, cy, cz, r, c, ry=None):
    """Bola 'inflada': tres cajas cruzadas que simulan una esfera."""
    ry = ry or r
    k = .72
    m.b(cx - r, cy - ry * k, cz - r * k, cx + r, cy + ry * k, cz + r * k, c)
    m.b(cx - r * k, cy - ry, cz - r * k, cx + r * k, cy + ry, cz + r * k, c)
    m.b(cx - r * k, cy - ry * k, cz - r, cx + r * k, cy + ry * k, cz + r, c)


def mirror_x(m, boxes, c):
    for (x1, y1, z1, x2, y2, z2) in boxes:
        m.b(x1, y1, z1, x2, y2, z2, c)
        m.b(16 - x2, y1, z1, 16 - x1, y2, z2, c)


# --- Inflable: muñeco de nieve
m = M()
m.b(3, 0, 3, 13, 1, 13, 'gray')
blob(m, 8, 9, 8, 8, 'snow'); blob(m, 8, 24, 8, 6.2, 'snow'); blob(m, 8, 35, 8, 4.8, 'snow')
m.b(3.2, 30, 3.2, 12.8, 32.5, 12.8, 'red'); m.b(3.1, 31, 3.1, 12.9, 31.6, 12.9, 'white'); m.b(9, 24.5, 1.3, 11.5, 31, 2.3, 'red')
m.b(4, 39.5, 4, 12, 40.5, 12, 'black'); m.b(5.2, 40.5, 5.2, 10.8, 45.5, 10.8, 'black'); m.b(5.1, 40.5, 5.1, 10.9, 42, 10.9, 'red')
m.b(5.7, 36.5, 2.9, 7, 37.8, 3.3, 'black'); m.b(9, 36.5, 2.9, 10.3, 37.8, 3.3, 'black'); m.b(7.3, 34.5, 0.8, 8.7, 35.8, 3.3, 'carrot')
m.b(5.7, 33, 3, 6.5, 33.8, 3.3, 'black'); m.b(9.5, 33, 3, 10.3, 33.8, 3.3, 'black'); m.b(6.5, 32.5, 3, 9.5, 33.3, 3.3, 'black')
for y in (20.5, 23.5, 26.5):
    m.b(7.2, y, 1.4, 8.8, y + 1.6, 2.0, 'black')
m.b(-3, 23.5, 7, 2.5, 25.5, 9, 'wood_dark'); m.b(13.5, 23.5, 7, 19, 25.5, 9, 'wood_dark')
tall('inflatable_snowman', 'Inflable Muñeco de Nieve', 'Inflatable Snowman', m,
     shaped('navidadmod:inflatable_snowman', 1, ['SSS', 'SPS', 'SSS'], {'S': mc('snow_block'), 'P': mc('carved_pumpkin')}))
# --- Inflable: Santa
m = M()
m.b(3, 0, 3, 13, 1, 13, 'gray')
m.b(2.5, 1, 2, 7.5, 5, 8, 'black'); m.b(8.5, 1, 2, 13.5, 5, 8, 'black')
blob(m, 8, 11, 8, 8, 'red')
m.b(-0.3, 9.5, 1.9, 16.3, 12.5, 14.1, 'black'); m.b(1.9, 9.5, -0.3, 14.1, 12.5, 16.3, 'black')
m.b(6, 9.2, -0.7, 10, 12.8, -0.3, 'gold'); m.b(7, 10, -0.8, 9, 12, -0.7, 'black')
m.b(6.8, 3.5, -0.2, 9.2, 9.2, 0.4, 'white'); m.b(6.8, 12.8, -0.2, 9.2, 16.5, 0.4, 'white'); m.b(2, 2.6, 2, 14, 3.8, 14, 'white')
blob(m, 8, 21, 8, 6.5, 'red', 6.5)
blob(m, 0.8, 19.5, 8, 3.8, 'red', 4.5); blob(m, 15.2, 19.5, 8, 3.8, 'red', 4.5)
blob(m, -0.5, 14.5, 8, 2.8, 'white'); blob(m, 16.5, 14.5, 8, 2.8, 'white')
blob(m, 8, 32.5, 8, 4.8, 'skin')
m.b(3.6, 27.6, 2.4, 12.4, 32, 4.6, 'white'); m.b(4.8, 31.8, 2.2, 11.2, 33.2, 3.6, 'white'); m.b(7.2, 31.2, 1.8, 8.8, 32.6, 3.2, 'pink')
m.b(5.6, 34, 2.9, 6.8, 35.2, 3.4, 'black'); m.b(9.2, 34, 2.9, 10.4, 35.2, 3.4, 'black')
m.b(5.2, 35.4, 2.8, 7.2, 36.2, 3.4, 'white'); m.b(8.8, 35.4, 2.8, 10.8, 36.2, 3.4, 'white')
m.b(4, 36.8, 4, 12, 40.5, 12, 'red'); m.b(5.2, 40.5, 5.2, 10.8, 43, 10.8, 'red'); m.b(6.5, 43, 6.5, 9.5, 46, 9.5, 'white')
m.b(3.3, 36, 3.3, 12.7, 37.6, 12.7, 'white')
tall('inflatable_santa', 'Inflable Santa Claus', 'Inflatable Santa Claus', m,
     shaped('navidadmod:inflatable_santa', 1, ['RRR', 'WRW', 'RBR'], {'R': mc('red_wool'), 'W': mc('white_wool'), 'B': mc('black_wool')}))
# --- Inflable: pingüino
m = M()
m.b(3, 0, 3, 13, 1, 13, 'gray')
blob(m, 8, 10, 8, 8, 'black', 9)
m.b(3.4, 3.5, -0.4, 12.6, 16.5, 0.6, 'white')
blob(m, 8, 26, 8, 5.8, 'black')
m.b(4.6, 23.5, 1.7, 11.4, 28.5, 2.3, 'white'); m.b(5.8, 25.5, 1.5, 7, 27, 1.9, 'black'); m.b(9, 25.5, 1.5, 10.2, 27, 1.9, 'black')
m.b(6.8, 23.8, -0.8, 9.2, 25.2, 1.8, 'orange')
m.b(-3, 7, 5.5, 1.5, 17, 10.5, 'black'); m.b(14.5, 7, 5.5, 19, 17, 10.5, 'black')
m.b(3, 0, -1.5, 7.2, 1.2, 4, 'orange'); m.b(8.8, 0, -1.5, 13, 1.2, 4, 'orange')
m.b(3.5, 19.5, 3.5, 12.5, 21.5, 12.5, 'red'); m.b(3.4, 20.3, 3.4, 12.6, 20.8, 12.6, 'white')
m.b(4.5, 31.5, 4.5, 11.5, 35.5, 11.5, 'red'); m.b(5.5, 35.5, 5.5, 10.5, 37.5, 10.5, 'red'); m.b(6.5, 37.5, 6.5, 9.5, 40, 9.5, 'white')
m.b(4.2, 31, 4.2, 11.8, 32.5, 11.8, 'white')
tall('inflatable_penguin', 'Inflable Pingüino', 'Inflatable Penguin', m,
     shaped('navidadmod:inflatable_penguin', 1, ['KKK', 'KWK', 'KOK'], {'K': mc('black_wool'), 'W': mc('white_wool'), 'O': mc('orange_dye')}))
# --- Inflable: reno
m = M()
m.b(3, 0, 3, 13, 1, 13, 'gray')
m.b(4.3, 0.8, 3, 7.5, 2.5, 7, 'black'); m.b(8.5, 0.8, 3, 11.7, 2.5, 7, 'black')
blob(m, 8, 10, 8, 8, 'brown')
m.b(3.5, 4, -0.3, 12.5, 14, 0.7, 'tan')
blob(m, 0.5, 12, 8, 3.2, 'brown', 4); blob(m, 15.5, 12, 8, 3.2, 'brown', 4)
blob(m, 8, 25, 6, 5.5, 'brown')
m.b(6, 22.5, -1.5, 10, 26.5, 1, 'tan'); m.b(7, 23.5, -2.5, 9, 25.5, -1.5, 'red')
m.b(5.5, 26, 0.3, 6.8, 27.3, 0.8, 'black'); m.b(9.2, 26, 0.3, 10.5, 27.3, 0.8, 'black')
m.b(2.2, 27.5, 4.5, 4.6, 30.5, 7.5, 'brown'); m.b(11.4, 27.5, 4.5, 13.8, 30.5, 7.5, 'brown')
mirror_x(m, [(4.5, 30.5, 5, 6, 35, 6.5), (2.5, 33, 5, 5, 34.5, 6.5), (2, 35, 5, 3.5, 38.5, 6.5), (4, 35, 5, 5.5, 37.5, 6.5)], 'tan')
m.b(3.2, 17.8, 3, 12.8, 20, 13, 'green'); m.b(3.1, 18.6, 2.9, 12.9, 19.2, 13.1, 'red')
tall('inflatable_reindeer', 'Inflable Reno', 'Inflatable Reindeer', m,
     shaped('navidadmod:inflatable_reindeer', 1, ['SBS', 'BRB', 'BBB'], {'S': mc('stick'), 'B': mc('brown_wool'), 'R': mc('red_dye')}))
# --- Inflable: arbol
m = M()
m.b(6, 0, 6, 10, 1, 10, 'wood_dark')
for (y1, y2, h) in ((1, 9, 8), (9, 16, 6.6), (16, 22.5, 5.2), (22.5, 28.5, 3.8), (28.5, 33, 2.4)):
    m.b(8 - h, y1, 8 - h, 8 + h, y2, 8 + h, 'leaf'); m.b(8 - h - .4, y1, 8 - h - .4, 8 + h + .4, y1 + 1.6, 8 + h + .4, 'leaf_dark')
m.b(6.5, 33, 6.5, 9.5, 36, 9.5, 'gold'); m.b(5.3, 34, 7.2, 10.7, 35, 8.8, 'gold'); m.b(7.2, 34, 5.3, 8.8, 35, 10.7, 'gold')
for (x, y, c) in ((3, 4, 'red'), (8, 6, 'gold'), (12.5, 3.5, 'blue'), (5.5, 11, 'yellow'), (10.5, 12, 'red'), (8, 18, 'blue'),
                  (6, 24.5, 'gold'), (10, 20, 'red'), (8, 30, 'yellow'), (3.5, 8, 'yellow'), (12, 8.2, 'gold')):
    m.b(x - .8, y - .8, -.4 + (8 - (8 if y < 9 else 6.6 if y < 16 else 5.2 if y < 22.5 else 3.8 if y < 28.5 else 2.4)) - .2,
        x + .8, y + .8, 0.6 + (8 - (8 if y < 9 else 6.6 if y < 16 else 5.2 if y < 22.5 else 3.8 if y < 28.5 else 2.4)), c)
tall('inflatable_tree', 'Inflable Árbol de Navidad', 'Inflatable Christmas Tree', m,
     shaped('navidadmod:inflatable_tree', 1, ['GGG', 'GNG', 'GGG'], {'G': mc('green_wool'), 'N': mc('gold_nugget')}))


# --- Faroles de 3 bloques
def lamp(pole, dark, pole2=None):
    m = M()
    m.b(4, 0, 4, 12, 2, 12, dark); m.b(5, 2, 5, 11, 4, 11, pole); m.b(6, 4, 6, 10, 8, 10, pole)
    for i, y in enumerate(range(8, 36, 4)):
        m.b(6.8, y, 6.8, 9.2, y + 4, 9.2, pole2 if (pole2 and i % 2) else pole)
    m.b(6, 36, 6, 10, 37.5, 10, dark)
    m.b(5, 37.5, 5, 11, 38.5, 11, pole); m.b(5.5, 38.5, 5.5, 10.5, 44.5, 10.5, 'flame'); m.b(6.3, 39.3, 6.3, 9.7, 43.7, 9.7, 'yellow')
    for (x, z) in ((5, 5), (10, 5), (5, 10), (10, 10)):
        m.b(x, 38.5, z, x + 1, 44.5, z + 1, dark)
    m.b(4.5, 44.5, 4.5, 11.5, 46, 11.5, pole); m.b(5.8, 46, 5.8, 10.2, 47.5, 10.2, pole)
    m.b(5.2, 22, 5.2, 10.8, 25, 10.8, 'leaf'); m.b(5.1, 22, 5.1, 10.9, 22.8, 10.9, 'leaf_dark'); m.b(7, 23, 4.6, 9, 24.5, 5.2, 'red')
    m.b(9.2, 33.5, 7.2, 13.5, 34.7, 8.8, dark); m.b(12.2, 29.8, 7, 14.2, 33.5, 9, 'red'); m.b(12.6, 33.5, 7.6, 13.8, 34.3, 8.4, 'gold')
    return m


tall('lamp_post_black', 'Farol Navideño Negro', 'Black Christmas Lamp Post', lamp('black', 'dark_gray'),
     shaped('navidadmod:lamp_post_black', 1, ['L', 'I', 'I'], {'L': mc('lantern'), 'I': mc('iron_ingot')}), 15)
tall('lamp_post_green', 'Farol Navideño Verde', 'Green Christmas Lamp Post', lamp('leaf_dark', 'green'),
     shaped('navidadmod:lamp_post_green', 1, ['L', 'I', 'G'], {'L': mc('lantern'), 'I': mc('iron_ingot'), 'G': mc('green_dye')}), 15)
tall('lamp_post_candy', 'Farol Navideño de Caramelo', 'Candy Christmas Lamp Post', lamp('red', 'red_d', 'white'),
     shaped('navidadmod:lamp_post_candy', 1, ['L', 'I', 'R'], {'L': mc('lantern'), 'I': mc('iron_ingot'), 'R': mc('red_dye')}), 15)


# --- Luces cascada largas (3 bloques, colgadas de una pared): hilos de luces con animacion de ola/lluvia
def cascade(beads):
    m = M()
    m.b(0, 0, 13.3, 16, 48, 15.6, 'dark_gray')  # solo para calcular alto/partes; el modelo real es animado
    return m


def cascade_frames(beads, nframes=12):
    """Textura animada 16x48 por cuadro: 8 hilos con bombillitas alargadas (1x2 px) que se encienden en ola hacia abajo."""
    def hexrgb(name):
        r_, g_, b_ = rgb(name)[:3]
        return (r_, g_, b_)
    cols = [hexrgb(b_) for b_ in beads]
    strand = [(1, 40), (3, 30), (5, 44), (7, 34), (9, 46), (11, 32), (13, 42), (15, 36)]
    frames = []
    for f in range(nframes):
        img = Image.new('RGBA', (16, 48), (0, 0, 0, 0))
        px = img.load()
        for x in range(16):
            for y in range(0, 2):
                px[x, y] = (40, 40, 44, 255)
        for (x, ln) in strand:
            for y in range(2, ln):
                px[x, y] = (24, 24, 26, 255)
            bi = 0
            y = 3 + (x * 3) % 5
            while y + 1 < ln:
                c = cols[(bi + x) % len(cols)]
                w = ((y // 2) + (x // 2) - f) % 6
                k = 1.0 if w == 0 else (0.8 if w in (1, 5) else 0.33)
                body = tuple(int(v * k) for v in c)
                px[x, y] = (*body, 255); px[x, y + 1] = (*body, 255)
                if w == 0:
                    px[x, y] = (255, 255, 235, 255)  # nucleo brillante
                    for gx in (x - 1, x + 1):
                        if 0 <= gx < 16:
                            for gy in (y, y + 1):
                                if px[gx, gy][3] == 0:
                                    px[gx, gy] = (*c, 110)
                y += 4
                bi += 1
            # punta del hilo
            px[x, ln] = (24, 24, 26, 255) if ln < 48 else px[x, ln - 1]
        frames.append(img)
    return frames


CASCADES = [('warm', 'Cálidas', 'Warm', ['flame', 'yellow', 'orange']), ('cool', 'Frías', 'Cool', ['white', 'light_blue', 'cyan']),
            ('red', 'Rojas', 'Red', ['red', 'red_d', 'white']), ('green', 'Verdes', 'Green', ['lime', 'green', 'white']),
            ('blue', 'Azules', 'Blue', ['blue', 'light_blue', 'white']), ('purple', 'Moradas', 'Purple', ['purple', 'pink', 'white']),
            ('pink', 'Rosas', 'Pink', ['pink', 'white', 'pink_d']), ('white', 'Blancas', 'White', ['white', 'silver', 'white']),
            ('orange', 'Naranjas', 'Orange', ['orange', 'flame', 'yellow'])]
for (k, es, en, beads) in CASCADES:
    tall(f'cascade_{k}', f'Cascada de Luces {es}', f'{en} Light Cascade', cascade(beads),
         shapeless(f'navidadmod:cascade_{k}', 1, [f'navidadmod:icicles_{k}', f'navidadmod:icicles_{k}', mc('string'), mc('glowstone_dust')]), 10)


# --- Bastones gigantes de 3 bloques
def cane(c):
    m = M()
    cols = [c, 'white']
    for i, y in enumerate(range(0, 36, 4)):
        m.b(4, y, 6, 8, y + 4, 10, cols[i % 2])
    m.b(4, 36, 6, 8, 40, 10, cols[1]); m.b(4, 40, 6, 10, 44, 10, cols[0]); m.b(10, 40, 6, 16, 44, 10, cols[1])
    m.b(12, 36, 6, 16, 40, 10, cols[0]); m.b(12, 32, 6, 16, 36, 10, cols[1])
    return m


for (c, es, en, dye) in (('red', 'Rojo', 'Red', 'red_dye'), ('green', 'Verde', 'Green', 'green_dye'), ('blue', 'Azul', 'Blue', 'blue_dye')):
    tall(f'candy_cane_giant_{c}', f'Bastón Gigante {es}', f'Giant {en} Candy Cane', cane(c),
         shaped(f'navidadmod:candy_cane_giant_{c}', 1, ['SRS', 'RSR', 'SRS'], {'S': mc('sugar'), 'R': mc(dye)}))

# --- Reno grande (arnes con tiro hacia atras para conectar al trineo), Santa y trineo grandes
m = scaled(MODELS['reindeer'], 2.0)
m.b(-0.2, 7.8, 10, 16.2, 19.2, 11.5, 'red'); m.b(-0.2, 7.8, 13.5, 16.2, 19.2, 14.5, 'gold')
m.b(6.6, 6.2, 10.4, 9.4, 8, 12.2, 'gold'); m.b(7.3, 5.4, 10.9, 8.7, 6.2, 11.7, 'yellow')
m.b(6.8, 10, 18, 9.2, 12, 28, 'gold'); m.b(6.2, 9.6, 27, 9.8, 12.4, 28.6, 'gold')
m.b(3.2, 19, -2.5, 12.8, 21.5, 5.5, 'red'); m.b(7.3, 17.5, -2.8, 8.7, 19, -1.6, 'gold')
tall('reindeer_big', 'Reno Grande', 'Big Reindeer', m,
     shaped('navidadmod:reindeer_big', 1, ['S S', 'BBB', 'BBB'], {'S': mc('stick'), 'B': mc('brown_wool')}))
tall('santa_big', 'Santa Claus Grande', 'Big Santa Claus', scaled(MODELS['santa'], 2.0),
     shaped('navidadmod:santa_big', 1, ['WWW', 'RRR', 'RLR'], {'W': mc('white_wool'), 'R': mc('red_wool'), 'L': mc('leather')}))
m = scaled(MODELS['sleigh'], 2.0)
m.e = [e for e in m.e if not (e['c'] in ('green', 'blue', 'white') or (e['c'] == 'gold' and e['a'][1] >= 9.9))]  # sin regalos: ahi se sientan
m.b(2, 6, 18, 3.4, 9, 19.5, 'gold'); m.b(12.6, 6, 18, 14, 9, 19.5, 'gold')
tall('sleigh_big', 'Trineo Grande', 'Big Sleigh', m,
     shaped('navidadmod:sleigh_big', 1, ['RRR', 'PPP', 'S S'], {'R': mc('red_wool'), 'P': mc('spruce_planks'), 'S': mc('stick')}))


def clip_part(model, p):
    n = M()
    lo, hi = 16 * p, 16 * p + 16
    for e in model.e:
        assert not e['rot']
        a, b = max(e['a'][1], lo), min(e['b'][1], hi)
        if b - a <= 0.001:
            continue
        d = dict(e)
        d['a'] = (e['a'][0], a - lo, e['a'][2]); d['b'] = (e['b'][0], b - lo, e['b'][2])
        n.e.append(d)
    return n


# --- Buzon y buzon de envio (2 bloques de alto)
m = M()
m.b(3, 0, 4, 13, 3, 12, 'gray'); m.b(6.5, 3, 7, 9.5, 8, 9, 'gray')
m.b(2, 8, 3, 14, 26, 13, 'red'); m.b(2, 8, 3, 14, 10, 13, 'red_d')
m.b(3, 26, 4, 13, 28.5, 12, 'red'); m.b(4.5, 28.5, 5, 11.5, 30.2, 11, 'red'); m.b(6.5, 30.2, 6, 9.5, 31.2, 10, 'red_d')
m.b(4, 19.5, 2.8, 12, 22.5, 3, 'black'); m.b(5, 22.5, 2.7, 11, 24, 3, 'white')
m.b(5, 12, 2.8, 11, 16, 3, 'gold'); m.b(6.2, 13, 2.7, 9.8, 15, 2.8, 'red_d')
m.b(14, 18, 5, 14.8, 28, 6.2, 'gold'); m.b(14, 25, 5, 18, 28, 6.2, 'gold')
tall('mailbox', 'Buzón Navideño', 'Christmas Mailbox', m,
     shaped('navidadmod:mailbox', 1, ['RRR', 'I I', 'III'], {'R': mc('red_wool'), 'I': mc('iron_ingot')}))
m = M()
m.b(1.5, 0, 2.5, 14.5, 18, 13.5, 'wood'); m.b(1, 18, 2, 15, 20.5, 14, 'wood_dark')
m.b(1.4, 5, 2.4, 14.6, 7, 13.6, 'gold'); m.b(7, 0, 2.3, 9, 18, 2.5, 'gold')
m.b(7.4, 20.5, 7.2, 8.6, 25, 8.8, 'wood_dark')
m.b(2.5, 25, 7, 13.5, 32, 9, 'white'); m.b(2.2, 24.8, 6.8, 13.8, 25.4, 9.2, 'wood_dark'); m.b(2.2, 31.4, 6.8, 13.8, 32, 9.2, 'wood_dark')
m.b(7.2, 26, 6.8, 8.8, 31, 7, 'red'); m.b(5.2, 28.4, 6.8, 10.8, 29.8, 7, 'red'); m.b(6, 29.8, 6.8, 10, 30.6, 7, 'red')
m.b(4, 20.5, 5, 12, 21.2, 11, 'white')
tall('send_box', 'Buzón de Envío', 'Mail Sending Box', m,
     shaped('navidadmod:send_box', 1, ['WWW', 'WCW', 'III'], {'W': mc('white_wool'), 'C': mc('chest'), 'I': mc('iron_ingot')}))

def tall_info(model):
    ymax = max(e['b'][1] for e in model.e)
    parts = int(-(-ymax // 16))
    tops, halfs = [], []
    for p in range(parts):
        c = clip_part(model, p)
        tops.append(round(min(16.0, max(e['b'][1] for e in c.e)), 2))
        h = max(max(abs(e['a'][0] - 8), abs(e['b'][0] - 8), abs(e['a'][2] - 8), abs(e['b'][2] - 8)) for e in c.e)
        halfs.append(round(max(2.5, min(8.0, h)), 2))
    return ymax, parts, tops, halfs


# ================================================================= COMIDA Y GORROS
FOODS = {}
_F = lambda r, g, b: (r, g, b, 255)
FOODS['pan_de_pascua'] = (sprite([
    '....wwwwwwww....', '..wwwrwwwwgwww..', '.bwwwwwwwwwwwwb.', 'bbwgwwwrwwwwgwbb', 'bbwwwwwwgwwwwwbb',
    'bbbbbbbbbbbbbbbb', '.dbbbbbbbbbbbbd.', '..dddddddddddd..'],
    {'b': _F(176, 108, 52), 'w': _F(250, 246, 240), 'r': C('red'), 'g': C('green'), 'd': _F(110, 64, 28)}),
    'Pan de Pascua', 'Christmas Fruit Bread')
FOODS['pan_de_pascua_slice'] = (sprite([
    '..wwwwwwww..', '.bwwrwwgwwb.', 'bbkkkkkkkkbb', 'bkrkgkykkgkb', 'bkkkykrkkkkb', 'bkgkkkgkykkb', 'bbbbbbbbbbbb'],
    {'b': _F(176, 108, 52), 'w': _F(250, 246, 240), 'k': _F(104, 58, 26), 'r': C('red'), 'g': C('green'), 'y': C('yellow')}),
    'Rebanada de Pan de Pascua', 'Slice of Christmas Fruit Bread')
FOODS['cola_de_mono'] = (sprite([
    '.........cc.', '..wwwwwwwcc.', '.gwwwwwwwgc.', '.gbbbbbbbbg.', '.gbbbbbbbbg.', '.gbbbbbbbbg.', '.gbbbbbbbbg.',
    '..gbbbbbbg..', '..gbbbbbbg..', '...gggggg...'],
    {'g': _F(200, 225, 240), 'w': _F(250, 246, 240), 'b': _F(214, 178, 132), 'c': _F(120, 72, 36)}),
    'Cola de Mono', 'Cola de Mono')
FOODS['galleta_jengibre'] = (sprite([
    '....bbbb....', '...bbbbbb...', '...bkbbkb...', '...bbwwbb...', '....bbbb....', 'bbbbbrrbbbbb',
    'bwbbbwwbbbwb', 'bbbbbrrbbbbb', '.bbbbbbbbbb.', '..bbb..bbb..', '.wbb....bbw.'],
    {'b': _F(176, 100, 44), 'k': C('black'), 'w': C('white'), 'r': C('red')}),
    'Galleta de Jengibre', 'Gingerbread Cookie')
FOOD_RECIPES = {
    'pan_de_pascua': shaped('navidadmod:pan_de_pascua', 1, ['SAS', 'WHW', 'WEW'],
                            {'S': mc('sugar'), 'A': mc('apple'), 'W': mc('wheat'), 'H': mc('honey_bottle'), 'E': mc('egg')}),
    'pan_de_pascua_slice': shapeless('navidadmod:pan_de_pascua_slice', 4, [mc('NONE')]),
    'cola_de_mono': shapeless('navidadmod:cola_de_mono', 4, [mc('glass_bottle')] * 4 + [mc('milk_bucket'), mc('sugar'),
                                                                                         mc('sugar'), mc('cocoa_beans'), mc('wheat')]),
    'galleta_jengibre': shapeless('navidadmod:galleta_jengibre', 8, [mc('wheat'), mc('wheat'), mc('sugar'), mc('honey_bottle'),
                                                                      mc('cocoa_beans')]),
}
FOOD_RECIPES['pan_de_pascua_slice'] = shapeless('navidadmod:pan_de_pascua_slice', 4, ['navidadmod:pan_de_pascua'])
FOOD_RECIPES['pan_de_pascua_slice']['ingredients'] = [{'item': 'navidadmod:pan_de_pascua'}]

# Gorros (modelo 3D de inventario; el modelo puesto en la cabeza esta en HatModels.java)
HATS = {}
m = M()
m.b(2, 1, 2, 14, 4, 14, 'white'); m.b(3, 4, 3, 13, 8, 13, 'red'); m.b(4, 8, 4, 12, 11, 12, 'red')
m.b(5.5, 11, 5.5, 10.5, 13, 10.5, 'red'); m.b(6.2, 13, 7, 9.8, 14.5, 10.5, 'red'); m.b(6, 12, 10, 10, 16, 14, 'white')
HATS['hat_santa'] = (m, 'Gorro de Santa', "Santa Hat", ['RRR', 'RRR', 'WWW'], {'R': mc('red_wool'), 'W': mc('white_wool')})
m = M()
m.b(1.5, 1, 1.5, 14.5, 2.5, 14.5, 'leaf_dark'); m.b(2.5, 2.5, 2.5, 13.5, 4, 13.5, 'red'); m.b(3, 4, 3, 13, 8, 13, 'green')
m.b(4, 8, 4, 12, 11, 12, 'green'); m.b(5.2, 11, 5.2, 10.8, 13.5, 10.8, 'green'); m.b(6.3, 13.5, 6.3, 9.7, 15.5, 9.7, 'green')
m.b(7, 15.5, 7, 9, 17, 9, 'gold')
HATS['hat_elf'] = (m, 'Gorro de Elfo', 'Elf Hat', ['GGG', 'GRG', 'N N'],
                   {'G': mc('green_wool'), 'R': mc('red_wool'), 'N': mc('gold_nugget')})
m = M()
m.b(2, 1, 4, 14, 3, 12, 'brown')
for (x1, x2) in ((3, 5), (11, 13)):
    m.b(x1, 3, 7, x2, 11, 9, 'tan'); m.b(x1 - 1, 7, 7, x1 + 2, 8.5, 9, 'tan') if x1 == 3 else m.b(x1, 7, 7, x1 + 3, 8.5, 9, 'tan')
    m.b(x1, 10, 7, x2, 14, 9, 'tan'); m.b(x1 - .5, 5, 4.5, x2 + .5, 6.4, 7, 'tan'); m.b(x1 - .5, 4.6, 3.6, x2 + .5, 6.6, 4.5, 'red')
HATS['hat_antlers'] = (m, 'Cuernos de Reno', 'Reindeer Antlers', ['S S', 'SBS', 'LLL'],
                       {'S': mc('stick'), 'B': mc('brown_wool'), 'L': mc('leather')})
# --- Disfraz de muneco de nieve: cara (nariz de zanahoria + carbones), sombrero de copa y bufanda
def sn_face(m):
    m.b(5, 6, 2.5, 11, 12, 8, 'white')
    m.b(7.2, 8.8, 0.5, 8.8, 10.2, 3, 'carrot')
    m.b(5.8, 10.4, 2.2, 7, 11.6, 2.8, 'black'); m.b(9, 10.4, 2.2, 10.2, 11.6, 2.8, 'black')
    for (x, y) in ((5.6, 7.6), (6.8, 6.9), (8, 6.7), (9.2, 6.9), (10.4, 7.6)):
        m.b(x - .4, y, 2.2, x + .5, y + .9, 2.8, 'black')


def sn_top(m, y0=0):
    m.b(3.5, y0 + 9.5, 3.5, 12.5, y0 + 10.6, 12.5, 'black'); m.b(5, y0 + 10.6, 5, 11, y0 + 15.5, 11, 'black')
    m.b(4.9, y0 + 10.6, 4.9, 11.1, y0 + 12, 11.1, 'red'); m.b(9.5, y0 + 10.8, 4.6, 11.2, y0 + 11.8, 5.1, 'leaf_dark')


def sn_scarf(m, y0=0):
    m.b(4, y0 + 4.6, 3.4, 12, y0 + 7.4, 12.6, 'red'); m.b(3.9, y0 + 5.5, 3.3, 12.1, y0 + 6.3, 12.7, 'white')
    m.b(9, y0 + 0.5, 3.2, 11.2, y0 + 5.5, 4.4, 'red'); m.b(9, y0 + 2, 3.1, 11.2, y0 + 2.8, 4.5, 'white')


m = M(); sn_face(m)
HATS['hat_snowman_face'] = (m, 'Cara de Muñeco de Nieve', 'Snowman Face', None, [mc('carrot'), mc('coal'), mc('coal'), mc('snowball')])
m = M(); sn_top(m, -8)
HATS['hat_snowman_top'] = (m, 'Sombrero de Muñeco de Nieve', 'Snowman Top Hat', [' K ', 'KRK', 'KKK'], {'K': mc('black_wool'), 'R': mc('red_dye')})
m = M(); sn_scarf(m)
HATS['scarf_snowman'] = (m, 'Bufanda de Muñeco de Nieve', 'Snowman Scarf', ['RWR'], {'R': mc('red_wool'), 'W': mc('white_wool')})
m = M(); sn_face(m); sn_top(m); sn_scarf(m)
HATS['hat_snowman'] = (m, 'Disfraz de Muñeco de Nieve', 'Snowman Costume', None,
                       ['navidadmod:hat_snowman_face', 'navidadmod:hat_snowman_top', 'navidadmod:scarf_snowman'])
HAT_PALETTE = ['red', 'white', 'green', 'brown', 'gold', 'red_d', 'leaf_dark', 'tan', 'skin', 'black', 'pink', 'gray', 'carrot', 'blue']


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

    # --- arbol (3 tamaños x 6 acabados)
    empty = {"elements": [], "textures": {"particle": "navidadmod:block/c/leaf"}}
    wj(os.path.join(bm, 'empty.json'), empty)
    import shutil
    shutil.rmtree(os.path.join(bm, 'tree'), ignore_errors=True)
    for (size, W, Hh, es_s, en_s) in SIZES:
        c = W // 2
        cells = {}
        for kind in ('v', 'vs', 'w'):
            for l in range(Hh):
                for dx in range(W):
                    for dz in range(W):
                        mdl = cell_model(size, kind, l, dx - c, dz - c)
                        if mdl is not None:
                            wj(os.path.join(bm, 'tree', f'{size}_{kind}_{l}_{dx}_{dz}.json'), mdl)
                            cells.setdefault(kind, set()).add((l, dx, dz))
        for (color, es_c, en_c, kind) in TREE_COLORS:
            name = tree_name(size, color)
            variants = {}
            for l in range(10):
                for dx in range(7):
                    for dz in range(7):
                        ok = (l, dx, dz) in cells[kind]
                        variants[f'dx={dx},dz={dz},layer={l}'] = {
                            'model': f'{MOD}:block/tree/{size}_{kind}_{l}_{dx}_{dz}' if ok else f'{MOD}:block/empty'}
            os.makedirs(bs, exist_ok=True)
            with open(os.path.join(bs, name + '.json'), 'w', encoding='utf-8') as fh:
                json.dump({'variants': variants}, fh, separators=(',', ':'))
            wj(os.path.join(im, name + '.json'), tree_item_model(size, kind))
            both(f'block.{MOD}.{name}', f'Árbol de Navidad {es_s} {es_c}', f'{en_s} {en_c} Christmas Tree')
            ings = {'L': mc('spruce_leaves'), 'S': mc('spruce_log')}
            pat = {'small': ['LLL', 'LLL', ' S '], 'big': ['LLL', 'LLL', 'LSL'], 'giant': ['LLL', 'LLL', 'SSS']}[size]
            if color != 'green':
                pat = [r_.replace('LLL', 'LDL', 1) if i == 1 else r_ for i, r_ in enumerate(pat)] if False else pat
                pat = {'small': ['LLL', 'LDL', ' S '], 'big': ['LLL', 'LDL', 'LSL'], 'giant': ['LLL', 'LDL', 'SSS']}[size]
                ings['D'] = mc(TREE_DYE[color])
            wj(os.path.join(DATA, 'recipes', name + '.json'), shaped(f'{MOD}:{name}', 1, pat, ings))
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
    # calcetin: variante colgada de guirnalda
    wj(os.path.join(bm, 'stocking_hang.json'), STOCKING_HANG.js())
    wj(os.path.join(bs, 'stocking.json'), {'variants': {
        f'facing={f},hang={h}': {'model': f'{MOD}:block/stocking' + ('_hang' if h == 'true' else ''), 'y': y}
        for f, y in (('north', 0), ('east', 90), ('south', 180), ('west', 270)) for h in ('false', 'true')}})
    # --- decoracion grande multibloque
    for (name, es, en, model, recipe, light) in TALLS:
        ymax, parts, tops, halfs = tall_info(model)
        casc = name.startswith('cascade_')
        for p in range(parts):
            if casc:
                v0, v1 = round((2 - p) * 16 / 3, 3), round((3 - p) * 16 / 3, 3)
                fc = {f_: {'texture': '#t', 'uv': [0, v0, 16, v1]} for f_ in ('north', 'south')}
                wj(os.path.join(bm, f'{name}_{p}.json'), {'render_type': 'minecraft:cutout', 'textures': {'particle': f'{MOD}:block/{name}', 't': f'{MOD}:block/{name}'},
                   'elements': [{'from': [0, 0, 15.2], 'to': [16, 16, 15.4], 'faces': fc}]})
            else:
                wj(os.path.join(bm, f'{name}_{p}.json'), clip_part(model, p).js())
        v = {}
        for f, y in (('north', 0), ('east', 90), ('south', 180), ('west', 270)):
            for p in range(3):
                e = {'model': f'{MOD}:block/{name}_{p}' if p < parts else f'{MOD}:block/empty'}
                if y:
                    e['y'] = y
                v[f'facing={f},part={p}'] = e
        wj(os.path.join(bs, f'{name}.json'), {'variants': v})
        if casc:
            bead = next(c_[3] for c_ in CASCADES if f'cascade_{c_[0]}' == name)
            frs = cascade_frames(bead)
            strip = Image.new('RGBA', (16, 48 * len(frs)), (0, 0, 0, 0))
            for i_, fr in enumerate(frs):
                strip.paste(fr, (0, 48 * i_))
            strip.save(os.path.join(tdir, f'block/{name}.png'))
            wj(os.path.join(tdir, f'block/{name}.png.mcmeta'), {'animation': {'width': 16, 'height': 48, 'frametime': 2}})
            ic = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); ic.paste(frs[0].crop((0, 0, 16, 16)), (0, 0))
            ic.save(os.path.join(tdir, f'item/{name}.png'))
            wj(os.path.join(im, f'{name}.json'), {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'{MOD}:item/{name}'}})
            both(f'block.{MOD}.{name}', es, en)
            wj(os.path.join(DATA, 'recipes', f'{name}.json'), recipe)
            continue
        icon = scaled(model, 30.0 / ymax) if ymax > 32 else model
        iy = max(e['b'][1] for e in icon.e)
        full = icon.js()
        cy = iy / 2
        disp = {}
        g = min(0.45, 14.0 / iy)
        for ctx_, sc, rot in (('gui', g, [30, 225, 0]), ('ground', g * .55, [0, 0, 0]), ('fixed', g * .7, [0, 180, 0]),
                              ('thirdperson_righthand', g * .6, [0, 0, 0]), ('firstperson_righthand', g * .6, [0, 0, 0])):
            disp[ctx_] = {'rotation': rot, 'translation': [0, round(-(cy - 8) * sc, 2), 0], 'scale': [round(sc, 3)] * 3}
        full['display'] = disp
        wj(os.path.join(im, f'{name}.json'), full)
        both(f'block.{MOD}.{name}', es, en)
        wj(os.path.join(DATA, 'recipes', f'{name}.json'), recipe)
    wj(os.path.join(im, 'santa_sleigh.json'), {'parent': f'{MOD}:item/sleigh_big'})
    both('item.navidadmod.santa_sleigh', 'Trineo Volador de Santa (Staff)', 'Santa Flying Sleigh (Staff)')
    both('entity.navidadmod.santa_sleigh', 'Trineo Volador de Santa', 'Santa Flying Sleigh')
    both('message.navidadmod.staff_only', 'Solo el staff puede usar el trineo volador.', 'Only staff can use the flying sleigh.')
    both('message.navidadmod.need_driver', 'Solo puedes subir cuando un staff va al volante.', 'You can only board when a staff member is driving.')
    # --- comida
    for n, (img, es, en) in FOODS.items():
        img.save(os.path.join(tdir, 'item', f'{n}.png'))
        wj(os.path.join(im, f'{n}.json'), {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'{MOD}:item/{n}'}})
        both(f'item.{MOD}.{n}', es, en)
        wj(os.path.join(DATA, 'recipes', f'{n}.json'), FOOD_RECIPES[n])
    # --- gorros
    for n, (mdl, es, en, pat, key) in HATS.items():
        wj(os.path.join(im, f'{n}.json'), mdl.js())
        both(f'item.{MOD}.{n}', es, en)
        wj(os.path.join(DATA, 'recipes', f'{n}.json'), shaped(f'{MOD}:{n}', 1, pat, key) if pat else shapeless(f'{MOD}:{n}', 1, key))
    os.makedirs(os.path.join(tdir, 'models/armor'), exist_ok=True)
    hat_img = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    for i, c in enumerate(HAT_PALETTE):
        u, v = (i // 8) * 64, (i % 8) * 16
        for xx in range(64):
            for yy in range(16):
                hat_img.putpixel((u + xx, v + yy), rgb(c))
    hat_img.save(os.path.join(tdir, 'models/armor/hats.png'))
    # --- bloques de hojas decorables (conectables como una reja; se les cuelgan adornos, luces y guirnaldas)
    from PIL import Image as _I
    _root = os.path.dirname(os.path.abspath(__file__))
    sp = _I.open(os.path.join(_root, 'vanilla_src/spruce_leaves.png')).convert('RGBA')
    px = sp.load()
    for yy in range(sp.height):
        for xx in range(sp.width):
            r, g, b, a = px[xx, yy]
            px[xx, yy] = (r * 0x61 // 255, g * 0x99 // 255, b * 0x99 // 255, a)
    sp.save(os.path.join(tdir, 'block/leaf_deco_green.png'))
    _I.open(os.path.join(_root, '../src/main/resources/assets/minecraft/textures/block/spruce_leaves.png')).save(os.path.join(tdir, 'block/leaf_deco_snow.png'))
    wl = _I.open(os.path.join(tdir, 'block/tree_leaves_w.png')).convert('RGBA')
    for (n, es, en, tint, dye, cnt) in LEAF_DECO:
        if tint:
            t = wl.copy(); tp = t.load()
            for yy in range(t.height):
                for xx in range(t.width):
                    r, g, b, a = tp[xx, yy]
                    tp[xx, yy] = (r * tint[0] // 255, g * tint[1] // 255, b * tint[2] // 255, a)
            t.save(os.path.join(tdir, f'block/{n}.png'))
        ref = {'particle': f'{MOD}:block/{n}', 't': f'{MOD}:block/{n}'}
        def lbox(a_, b_):
            return {'from': a_, 'to': b_, 'faces': {f: {'texture': '#t'} for f in ('down', 'up', 'north', 'south', 'west', 'east')}}
        wj(os.path.join(bm, f'{n}_post.json'), {'render_type': 'minecraft:cutout', 'textures': ref, 'elements': [lbox([2, 2, 2], [14, 14, 14])]})
        arms = {'north': ([2, 2, 0], [14, 14, 2]), 'south': ([2, 2, 14], [14, 14, 16]), 'west': ([0, 2, 2], [2, 14, 14]),
                'east': ([14, 2, 2], [16, 14, 14]), 'up': ([2, 14, 2], [14, 16, 14]), 'down': ([2, 0, 2], [14, 2, 14])}
        parts = [{'apply': {'model': f'{MOD}:block/{n}_post'}}]
        for d_, (a_, b_) in arms.items():
            wj(os.path.join(bm, f'{n}_{d_}.json'), {'render_type': 'minecraft:cutout', 'textures': ref, 'elements': [lbox(a_, b_)]})
            parts.append({'when': {d_: 'true'}, 'apply': {'model': f'{MOD}:block/{n}_{d_}'}})
        wj(os.path.join(bs, f'{n}.json'), {'multipart': parts})
        wj(os.path.join(im, f'{n}.json'), {'parent': f'{MOD}:block/{n}_post'})
        both(f'block.{MOD}.{n}', es, en)
        if n == 'leaf_deco_green':
            rec = shaped(f'{MOD}:{n}', cnt, ['LL', 'LL'], {'L': mc('spruce_leaves')})
        else:
            rec = shapeless(f'{MOD}:{n}', cnt, ['navidadmod:leaf_deco_green', mc(dye)])
        wj(os.path.join(DATA, 'recipes', f'{n}.json'), rec)
    # loot de bloques simples
    simple = ['christmas_star'] + [d[0] for d in DECOS] + [n[0] for n in LEAF_DECO]
    for name in simple:
        entry = {"type": "minecraft:item", "name": f'{MOD}:{name}'}
        if name in TINTS:
            entry["functions"] = [{"function": "minecraft:copy_nbt", "source": "block_entity",
                                   "ops": [{"source": "Color", "target": "BlockEntityTag.Color", "op": "replace"}]}]
        wj(os.path.join(DATA, 'loot_tables/blocks', f'{name}.json'), {
            "type": "minecraft:block", "pools": [{"rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
                                                   "entries": [entry]}]})
    # --- adornos
    os.makedirs(os.path.join(tdir, 'item'), exist_ok=True)
    for (c, col, es, en) in BALLS:
        wj(os.path.join(im, f'ornament_ball_{c}.json'), ball_model(col).js())
        both(f'item.{MOD}.ornament_ball_{c}', f'Bola Navideña {es}', f'{en} Bauble')
        wj(os.path.join(DATA, 'recipes', f'ornament_ball_{c}.json'),
           shapeless(f'{MOD}:ornament_ball_{c}', 2, [mc('glass_pane'), mc(BALL_DYE[c])]))
    for (n, es, en, cols, ings) in LIGHT_ORN:
        wj(os.path.join(im, f'ornament_{n}.json'), light_ornament(cols).js())
        both(f'item.{MOD}.ornament_{n}', es, en)
        wj(os.path.join(DATA, 'recipes', f'ornament_{n}.json'), shapeless(f'{MOD}:ornament_{n}', 2, [mc(i) for i in ings]))
    for (n, es, en, kind, ings) in GARL_ORN:
        wj(os.path.join(im, f'ornament_{n}.json'), garland_ornament(kind).js())
        both(f'item.{MOD}.ornament_{n}', es, en)
        wj(os.path.join(DATA, 'recipes', f'ornament_{n}.json'), shapeless(f'{MOD}:ornament_{n}', 2, [mc(i) for i in ings]))
    for (n, es, en) in ORN_TRAD + ORN_CARTOON:
        SPRITES[n].save(os.path.join(tdir, 'item', f'ornament_{n}.png'))
        wj(os.path.join(im, f'ornament_{n}.json'), {'parent': 'minecraft:item/generated',
                                                     'textures': {'layer0': f'{MOD}:item/ornament_{n}'}})
        both(f'item.{MOD}.ornament_{n}', f'Adorno: {es}', f'Ornament: {en}')
    orn_rec = {
        'candy_cane': (1, ['sugar', 'red_dye', 'stick']), 'bell': (1, ['gold_nugget', 'gold_nugget', 'string']),
        'snowflake': (1, ['snowball', 'snowball', 'string']), 'gingerbread': (2, ['wheat', 'cocoa_beans', 'sugar']),
        'holly': (2, ['spruce_leaves', 'sweet_berries']),
        'cat': (1, ['paper', 'orange_dye', 'string']), 'capsule': (1, ['paper', 'lime_dye', 'snowball']),
        'bat': (1, ['paper', 'black_dye', 'coal']), 'monster': (1, ['paper', 'lime_dye', 'slime_ball']),
        'robot': (1, ['paper', 'light_gray_dye', 'iron_nugget']),
    }
    for n, (cnt, ings) in orn_rec.items():
        wj(os.path.join(DATA, 'recipes', f'ornament_{n}.json'), shapeless(f'{MOD}:ornament_{n}', cnt, [mc(i) for i in ings]))
    # --- receta estrella
    wj(os.path.join(DATA, 'recipes', 'christmas_star.json'),
       shaped(f'{MOD}:christmas_star', 1, [' N ', 'NGN', ' N '], {'N': mc('gold_nugget'), 'G': mc('glowstone_dust')}))
    # --- puertas con corona
    for i, (wn, _es, _en, wpal, wsn, _d) in enumerate(WREATH_PAL):
        wj(os.path.join(bm, f'wreath_door_{i}.json'), wreath_door_model(wpal, wsn).js())
    import copy
    oak = json.load(open(os.path.join(ROOT, 'tools/oak_door_blockstate.json'), encoding='utf-8'))['variants']
    for d in DOORS:
        parts = []
        for key, var in oak.items():
            when = dict(kv.split('=') for kv in key.split(','))
            door_model = var['model'].replace('oak_door', d + '_door')
            apply = {'model': door_model}
            if var.get('y'): apply['y'] = var['y']
            parts.append({'when': when, 'apply': apply})
            if when['half'] == 'upper':
                for i in range(len(WREATH_PAL)):
                    ap = {'model': f'{MOD}:block/wreath_door_{i}'}
                    if var.get('y'): ap['y'] = var['y']
                    parts.append({'when': dict(when, variant=str(i)), 'apply': ap})
        wj(os.path.join(bs, f'wreath_{d}_door.json'), {'multipart': parts})
        both(f'block.{MOD}.wreath_{d}_door', f'Puerta de {DOOR_ES[d]} con Corona', f'{DOOR_EN[d]} Door with Wreath')
        item = 'minecraft:iron_door' if d == 'iron' else f'minecraft:{d}_door'
        lower = {"condition": "minecraft:block_state_property", "block": f'{MOD}:wreath_{d}_door', "properties": {"half": "lower"}}
        wj(os.path.join(DATA, 'loot_tables/blocks', f'wreath_{d}_door.json'), {"type": "minecraft:block", "pools": [
            {"rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
             "entries": [{"type": "minecraft:item", "conditions": [lower], "name": item}]},
            {"rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
             "entries": [{"type": "minecraft:item", "name": f'{MOD}:{wn_}',
                          "conditions": [{"condition": "minecraft:block_state_property", "block": f'{MOD}:wreath_{d}_door',
                                          "properties": {"half": "lower", "variant": str(i_)}}]} for i_, (wn_, *_r) in enumerate(WREATH_PAL)]}]})
    allv = [f'{MOD}:wreath_{d}_door' for d in DOORS]
    tg = os.path.join(RES, 'data/minecraft/tags/blocks')
    wj(os.path.join(tg, 'doors.json'), {"replace": False, "values": allv})
    wj(os.path.join(tg, 'wooden_doors.json'), {"replace": False, "values": [v for v in allv if 'iron' not in v]})
    wj(os.path.join(tg, 'mineable/axe.json'), {"replace": False, "values": [v for v in allv + [f'{MOD}:wreath_{d}_trapdoor' for d in DOORS] if 'iron' not in v]})
    wj(os.path.join(tg, 'mineable/pickaxe.json'), {"replace": False, "values": [f'{MOD}:wreath_iron_door', f'{MOD}:wreath_iron_trapdoor']})
    wj(os.path.join(tg, 'needs_stone_tool.json'), {"replace": False, "values": [f'{MOD}:wreath_iron_door', f'{MOD}:wreath_iron_trapdoor']})

    # --- trampillas con corona
    for i, (wn, _es, _en, wpal, wsn, _d) in enumerate(WREATH_PAL):
        for kind in ('open', 'bottom', 'top'):
            wj(os.path.join(bm, f'wreath_trap_{kind}_{i}.json'), wreath_trap_model(wpal, wsn, kind).js())
    YR = {'north': 0, 'east': 90, 'south': 180, 'west': 270}
    OPEN_TOP = {'north': (180, 180), 'east': (180, 270), 'south': (180, 0), 'west': (180, 90)}
    for d in DOORS:
        tname = f'{d}_trapdoor'
        parts = []
        for f, yr in YR.items():
            for half in ('bottom', 'top'):
                for op in ('false', 'true'):
                    when = {'facing': f, 'half': half, 'open': op}
                    if op == 'false':
                        model = f'minecraft:block/{tname}_{half}'; rx, ry = 0, yr
                        kind = half
                    else:
                        model = f'minecraft:block/{tname}_open'
                        rx, ry = (0, yr) if half == 'bottom' else OPEN_TOP[f]
                        kind = 'open'
                    ap = {'model': model}
                    if rx: ap['x'] = rx
                    if ry: ap['y'] = ry
                    parts.append({'when': when, 'apply': ap})
                    for i in range(len(WREATH_PAL)):
                        ap2 = {'model': f'{MOD}:block/wreath_trap_{kind}_{i}'}
                        if rx: ap2['x'] = rx
                        if ry: ap2['y'] = ry
                        parts.append({'when': dict(when, variant=str(i)), 'apply': ap2})
        wj(os.path.join(bs, f'wreath_{d}_trapdoor.json'), {'multipart': parts})
        both(f'block.{MOD}.wreath_{d}_trapdoor', f'Trampilla de {DOOR_ES[d]} con Corona', f'{DOOR_EN[d]} Trapdoor with Wreath')
        wj(os.path.join(DATA, 'loot_tables/blocks', f'wreath_{d}_trapdoor.json'), {"type": "minecraft:block", "pools": [
            {"rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
             "entries": [{"type": "minecraft:item", "name": f'minecraft:{tname}'}]},
            {"rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
             "entries": [{"type": "minecraft:item", "name": f'{MOD}:{wn_}',
                          "conditions": [{"condition": "minecraft:block_state_property", "block": f'{MOD}:wreath_{d}_trapdoor',
                                          "properties": {"variant": str(i_)}}]} for i_, (wn_, *_r) in enumerate(WREATH_PAL)]}]})
    alltd = [f'{MOD}:wreath_{d}_trapdoor' for d in DOORS]
    wj(os.path.join(tg, 'trapdoors.json'), {"replace": False, "values": alltd})
    wj(os.path.join(tg, 'wooden_trapdoors.json'), {"replace": False, "values": [v for v in alltd if 'iron' not in v]})
    both('message.navidadmod.wreath_removed', 'Corona quitada de la puerta.', 'Wreath removed from the door.')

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
             ', '.join([f'"ball_{b[0]}"' for b in BALLS] + [f'"{o[0]}"' for o in LIGHT_ORN] + [f'"{o[0]}"' for o in GARL_ORN] + [f'"{o[0]}"' for o in ORN_TRAD + ORN_CARTOON]) + '};', '',
             '    public static final DecoSpec[] DECOS = {']
    for (name, wall, light, es, en, model, recipe) in DECOS:
        b = model.bounds()
        if b[3] - b[0] < 0.5: b[3] = b[0] + 0.5
        if b[5] - b[2] < 0.5: b[5] = b[2] + 0.5
        lines.append(f'        new DecoSpec("{name}", {str(wall).lower()}, {light}, {str(name in TINTS).lower()}, {b[0]}, {b[1]}, {b[2]}, {b[3]}, {b[4]}, {b[5]}),')
    lines += ['    };', '']
    lines.append('    public static final String[] TREE_SIZES = {' + ', '.join(f'"{z[0]}"' for z in SIZES) + '};')
    lines.append('    public static final int[] TREE_W = {' + ', '.join(str(z[1]) for z in SIZES) + '};')
    lines.append('    public static final int[] TREE_H = {' + ', '.join(str(z[2]) for z in SIZES) + '};')
    lines.append('    public static final String[] TREE_COLORS = {' + ', '.join(f'"{c[0]}"' for c in TREE_COLORS) + '};')
    lines.append('    /** por tamaño: {y0, y1, radio} en pixeles (64*H/4 de alto). */')
    lines.append('    public static final int[][][] TREE_TIERS = {')
    for z in SIZES:
        lines.append('        {' + ', '.join('{%d, %d, %d}' % t for t in PROFILES[z[0]][0]) + '},')
    lines.append('    };')
    lines.append('    /** por tamaño: {altura visible del tronco, radio}. */')
    lines.append('    public static final int[][] TREE_TRUNK = {' + ', '.join('{%d, %d}' % PROFILES[z[0]][1] for z in SIZES) + '};')
    lines.append('    public static final TallSpec[] TALLS = {')
    for (name, es, en, model, recipe, light) in TALLS:
        ymax, parts, tops, halfs = tall_info(model)
        lines.append(f'        new TallSpec("{name}", {parts}, {light}, new double[]{{{", ".join(map(str, tops))}}}, '
                     f'new double[]{{{", ".join(map(str, halfs))}}}),')
    lines.append('    };')
    lines += ['}', '']
    os.makedirs(os.path.dirname(JAVA), exist_ok=True)
    open(JAVA, 'w', encoding='utf-8').write('\n'.join(lines))
    # tags: adornos
    print('OK', len(USED), 'colores,', len(DECOS), 'decoraciones,', len(TALLS), 'grandes')


main()
