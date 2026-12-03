# -*- coding: utf-8 -*-
"""Generación procedural del mapa (isla) usando pygame para el ruido."""
import math
import random
import zlib
import base64
import pygame
from data import *


def _noise_layer(w, h, cell, rnd):
    gw, gh = w // cell + 3, h // cell + 3
    buf = bytearray()
    for _ in range(gw * gh):
        v = rnd.randrange(256)
        buf += bytes((v, v, v))
    s = pygame.image.frombytes(bytes(buf), (gw, gh), 'RGB')
    big = pygame.transform.smoothscale(s, (gw * cell, gh * cell))
    sub = big.subsurface((cell, cell, w, h))
    return pygame.image.tobytes(sub, 'RGB')[0::3]


def fbm(w, h, cell, octaves, rnd, persist=0.5):
    total = [0.0] * (w * h)
    amp = 1.0
    for o in range(octaves):
        c = max(2, cell >> o)
        layer = _noise_layer(w, h, c, rnd)
        total = [t + v * amp for t, v in zip(total, layer)]
        amp *= persist
    lo, hi = min(total), max(total)
    k = 1.0 / (hi - lo + 1e-9)
    return [(t - lo) * k for t in total]


class GameMap:
    def __init__(self, w=MAP_W, h=MAP_H):
        self.w, self.h = w, h
        self.tiles = bytearray(w * h)
        self.decor = bytearray(w * h)
        self.biome = bytearray(w * h)
        self.solid = bytearray(w * h)
        self.pois = []          # dicts: k, x, y, id, ...
        self.chests = {}        # id -> (x, y, tier)
        self.graces = []        # (x, y)
        self.churches = []      # (x, y)
        self.arenas = []        # (x, y, boss)
        self.packs = []         # solo servidor: (x, y, [kinds], lvl, elite)
        self.loot_spots = []    # solo servidor: (x, y, tier)
        self.spawn = (w * TILE / 2, h * TILE / 2)
        self.final_arena = (0, 0)
        self.seed = 0
        self.dungeons = []

    # --------------------------------------------------------- consultas
    def idx(self, tx, ty):
        return ty * self.w + tx

    def tile(self, tx, ty):
        if 0 <= tx < self.w and 0 <= ty < self.h:
            return self.tiles[ty * self.w + tx]
        return T_DEEP

    def is_solid(self, tx, ty):
        if 0 <= tx < self.w and 0 <= ty < self.h:
            return self.solid[ty * self.w + tx]
        return 1

    def biome_at(self, x, y):
        tx, ty = int(x // TILE), int(y // TILE)
        if 0 <= tx < self.w and 0 <= ty < self.h:
            return self.biome[ty * self.w + tx]
        return B_OCEAN

    def tile_at(self, x, y):
        return self.tile(int(x // TILE), int(y // TILE))

    def speed_at(self, x, y):
        return TILE_SPEED.get(self.tile_at(x, y), 1.0)

    def rebuild_solid(self):
        for i in range(self.w * self.h):
            self.solid[i] = 1 if (self.tiles[i] in SOLID_TILES or self.decor[i] in SOLID_DECOR) else 0

    def free_at(self, x, y, r=14):
        return not blocked(self, x, y, r)

    # --------------------------------------------------------- red
    def to_net(self):
        enc = lambda b: base64.b64encode(zlib.compress(bytes(b), 6)).decode()
        return {'w': self.w, 'h': self.h, 'tiles': enc(self.tiles), 'decor': enc(self.decor), 'biome': enc(self.biome),
                'pois': self.pois, 'chests': {str(k): v for k, v in self.chests.items()}, 'graces': self.graces,
                'churches': self.churches, 'arenas': self.arenas, 'spawn': self.spawn, 'final': self.final_arena, 'seed': self.seed,
                'dungeons': self.dungeons}

    @staticmethod
    def from_net(d):
        m = GameMap(d['w'], d['h'])
        dec = lambda s: bytearray(zlib.decompress(base64.b64decode(s)))
        m.tiles, m.decor, m.biome = dec(d['tiles']), dec(d['decor']), dec(d['biome'])
        m.solid = bytearray(m.w * m.h)
        m.rebuild_solid()
        m.pois = d['pois']
        m.chests = {int(k): tuple(v) for k, v in d['chests'].items()}
        m.graces = [tuple(g) for g in d['graces']]
        m.churches = [tuple(c) for c in d['churches']]
        m.arenas = [tuple(a) for a in d['arenas']]
        m.spawn = tuple(d['spawn'])
        m.final_arena = tuple(d['final'])
        m.seed = d['seed']
        m.dungeons = d.get('dungeons', [])
        return m

    def in_dungeon(self, x, y):
        tx, ty = x / TILE, y / TILE
        for d in self.dungeons:
            x0, y0, x1, y1 = d['box']
            if x0 - 2 <= tx <= x1 + 2 and y0 - 2 <= ty <= y1 + 2:
                return d
        return None


# ------------------------------------------------------------- colisiones
def blocked(gm, x, y, r):
    x0, x1 = int((x - r) // TILE), int((x + r) // TILE)
    y0, y1 = int((y - r) // TILE), int((y + r) // TILE)
    r2 = r * r
    for ty in range(y0, y1 + 1):
        for tx in range(x0, x1 + 1):
            if gm.is_solid(tx, ty):
                nx = min(max(x, tx * TILE), tx * TILE + TILE)
                ny = min(max(y, ty * TILE), ty * TILE + TILE)
                if (x - nx) ** 2 + (y - ny) ** 2 < r2:
                    return True
    return False


def move_circle(gm, x, y, dx, dy, r):
    """Mueve un círculo deslizándose por las paredes. Devuelve (x, y, chocado)."""
    steps = max(1, int(max(abs(dx), abs(dy)) / (r * 0.8)) + 1)
    sx, sy = dx / steps, dy / steps
    hit = False
    for _ in range(steps):
        if not blocked(gm, x + sx, y, r):
            x += sx
        else:
            hit = True
        if not blocked(gm, x, y + sy, r):
            y += sy
        else:
            hit = True
    return x, y, hit


def line_clear(gm, x1, y1, x2, y2, step=16):
    d = math.hypot(x2 - x1, y2 - y1)
    n = max(1, int(d / step))
    for i in range(1, n):
        t = i / n
        if gm.is_solid(int((x1 + (x2 - x1) * t) // TILE), int((y1 + (y2 - y1) * t) // TILE)):
            return False
    return True


# ------------------------------------------------------------- generación
def generate(seed, progress=None):
    if not pygame.get_init():
        pygame.init()
    rnd = random.Random(seed)
    W, H = MAP_W, MAP_H
    gm = GameMap(W, H)
    gm.seed = seed

    def prog(t):
        if progress:
            progress(t)

    prog('Alzando la isla...')
    elev = fbm(W, H, 96, 5, rnd)
    coast = fbm(W, H, 40, 3, rnd)
    temp_n = fbm(W, H, 128, 3, rnd)
    moist = fbm(W, H, 80, 4, rnd)
    cryst = fbm(W, H, 56, 3, rnd)
    curse = fbm(W, H, 56, 3, rnd)
    volc = fbm(W, H, 72, 3, rnd)
    detail = fbm(W, H, 12, 3, rnd)
    ridge_n = fbm(W, H, 64, 4, rnd)
    ridge = [1 - abs(2 * v - 1) for v in ridge_n]
    prog('Esculpiendo biomas...')

    cx, cy = W / 2, H / 2
    E = [0.0] * (W * H)
    T = [0.0] * (W * H)
    for y in range(H):
        dy = (y - cy) / (H / 2)
        for x in range(W):
            i = y * W + x
            dx = (x - cx) / (W / 2)
            d = math.sqrt(dx * dx + dy * dy) + (coast[i] - 0.5) * 0.28
            E[i] = elev[i] * 0.5 + (1.0 - d * d * 0.95) * 0.75 - 0.08
            T[i] = (y / H) * 0.62 + temp_n[i] * 0.55

    sea = 0.36

    tl, bl = gm.tiles, gm.biome
    for i in range(W * H):
        e = E[i]
        x, y = i % W, i // W
        if e < sea - 0.035:
            tl[i], bl[i] = T_DEEP, B_OCEAN
            continue
        if e < sea:
            tl[i], bl[i] = T_SHALLOW, B_OCEAN
            continue
        t, m = T[i], moist[i]
        dc = math.hypot(x - cx, y - cy) / (W / 2)
        if ridge[i] > 0.955 and dc > 0.18 and e > sea + 0.07:
            b = B_MOUNTAIN
        elif dc < 0.13:
            b = B_PLAINS if m < 0.62 else B_FOREST
        elif curse[i] > 0.72 and dc > 0.3:
            b = B_CURSED
        elif cryst[i] > 0.72 and dc > 0.3:
            b = B_CRYSTAL
        elif volc[i] > 0.74 and t > 0.5 and dc > 0.3:
            b = B_VOLCANO
        elif t < 0.33:
            b = B_SNOW
        elif t > 0.66 and m < 0.62:
            b = B_DESERT
        elif m > 0.66:
            b = B_SWAMP
        elif m > 0.5:
            b = B_FOREST
        else:
            b = B_PLAINS
        if e < sea + 0.025 and b not in (B_SNOW, B_MOUNTAIN, B_VOLCANO, B_CURSED):
            b = B_BEACH
        bl[i] = b
        g = BIOMES[b]['ground']
        dt = detail[i]
        if b == B_VOLCANO and dt > 0.68:
            g = T_LAVA
        elif b == B_SNOW and (dt > 0.72 or e < sea + 0.03):
            g = T_ICE
        elif b == B_SWAMP and dt > 0.66:
            g = T_SHALLOW
        tl[i] = g

    # quitar bordes del mapa
    for x in range(W):
        for y in (0, 1, H - 2, H - 1):
            tl[y * W + x] = T_DEEP; bl[y * W + x] = B_OCEAN
    for y in range(H):
        for x in (0, 1, W - 2, W - 1):
            tl[y * W + x] = T_DEEP; bl[y * W + x] = B_OCEAN

    prog('Plantando bosques...')
    # decoración
    dec = gm.decor
    for i in range(W * H):
        b = bl[i]
        if tl[i] not in (BIOMES[b]['ground'],):
            if tl[i] == T_SHALLOW and b == B_SWAMP and rnd.random() < 0.08:
                dec[i] = D_REEDS
            continue
        table = BIOMES[b].get('decor')
        if not table:
            continue
        r = rnd.random()
        for d, p in table:
            if r < p:
                dec[i] = d
                break
            r -= p

    # ---------------------------------------------------------- POIs
    prog('Levantando ruinas y campamentos...')
    occupied = []

    def land_ok(tx, ty, rad, allow=None):
        if tx < rad + 3 or ty < rad + 3 or tx >= W - rad - 3 or ty >= H - rad - 3:
            return False
        for yy in range(ty - rad, ty + rad + 1, max(1, rad // 2)):
            for xx in range(tx - rad, tx + rad + 1, max(1, rad // 2)):
                t = tl[yy * W + xx]
                if t in (T_DEEP, T_SHALLOW, T_ROCK, T_LAVA):
                    return False
                if allow and bl[yy * W + xx] not in allow:
                    return False
        return True

    spawn_t = [None]

    def find_spot(rad, mind, allow=None, tries=400, near=None, maxd=None, away=0):
        for _ in range(tries):
            if near:
                a = rnd.random() * math.tau
                dd = rnd.uniform(0, maxd)
                tx, ty = int(near[0] + math.cos(a) * dd), int(near[1] + math.sin(a) * dd)
            else:
                tx, ty = rnd.randrange(8, W - 8), rnd.randrange(8, H - 8)
            if not land_ok(tx, ty, rad, allow):
                continue
            if away and spawn_t[0] and (tx - spawn_t[0][0]) ** 2 + (ty - spawn_t[0][1]) ** 2 < away * away:
                continue
            if any((tx - ox) ** 2 + (ty - oy) ** 2 < (mind + orad) ** 2 for ox, oy, orad in occupied):
                continue
            occupied.append((tx, ty, rad))
            return tx, ty
        return None

    def clear(tx, ty, rad, ground=None, circle=True):
        for yy in range(ty - rad, ty + rad + 1):
            for xx in range(tx - rad, tx + rad + 1):
                if not (0 <= xx < W and 0 <= yy < H):
                    continue
                if circle and (xx - tx) ** 2 + (yy - ty) ** 2 > rad * rad + rad:
                    continue
                i = yy * W + xx
                if dec[i] not in (D_TUFT, D_FLOWERS):
                    dec[i] = D_NONE
                if ground is not None:
                    tl[i] = ground
                elif tl[i] in (T_LAVA, T_SHALLOW, T_ICE) and bl[i] != B_OCEAN:
                    tl[i] = BIOMES[bl[i]]['ground']

    def px(tx, ty):
        return (tx * TILE + TILE / 2, ty * TILE + TILE / 2)

    poi_id = [0]

    def add_poi(k, tx, ty, **kw):
        x, y = px(tx, ty)
        d = dict(k=k, x=x, y=y, id=poi_id[0], **kw)
        poi_id[0] += 1
        gm.pois.append(d)
        return d

    chest_id = [0]

    def add_chest(tx, ty, tier):
        cid = chest_id[0]
        chest_id[0] += 1
        dec[ty * W + tx] = D_NONE
        gm.chests[cid] = (px(tx, ty)[0], px(tx, ty)[1], tier)

    def tier_at(tx, ty):
        b = bl[ty * W + tx]
        dc = math.hypot(tx - cx, ty - cy) / (W / 2)
        return max(1, min(3, BIOMES[b]['tier'] + (1 if dc > 0.62 else 0) - (1 if dc < 0.2 else 0)))

    # punto de inicio (centro)
    sp = find_spot(3, 0, near=(cx, cy), maxd=20, tries=2000) or (int(cx), int(cy))
    clear(sp[0], sp[1], 4)
    spawn_t[0] = sp
    gm.spawn = px(sp[0], sp[1])
    gm.graces.append(px(sp[0], sp[1]))
    add_poi('grace', sp[0], sp[1])

    # lugares de gracia
    for _ in range(15):
        s = find_spot(3, 34)
        if s:
            clear(s[0], s[1], 3)
            gm.graces.append(px(*s))
            add_poi('grace', *s)

    # iglesias
    for _ in range(8):
        s = find_spot(5, 26)
        if s:
            tx, ty = s
            clear(tx, ty, 5, circle=False)
            for yy in range(ty - 3, ty + 4):
                for xx in range(tx - 3, tx + 4):
                    edge = abs(xx - tx) == 3 or abs(yy - ty) == 3
                    tl[yy * W + xx] = T_WALL if edge else T_FLOOR
            tl[(ty + 3) * W + tx] = T_FLOOR  # puerta
            tl[(ty + 3) * W + tx - 1] = T_FLOOR
            dec[(ty - 1) * W + tx - 2] = D_PILLAR
            dec[(ty - 1) * W + tx + 2] = D_PILLAR
            gm.churches.append(px(tx, ty))
            add_poi('church', tx, ty)

    # arenas de jefes de campo (al menos uno de cada; luego extras)
    prog('Despertando a los jefes...')
    boss_list = list(FIELD_BOSSES)
    rnd.shuffle(boss_list)
    boss_list += [rnd.choice(FIELD_BOSSES) for _ in range(5)]
    for bk in boss_list:
        allow = set(BOSSES[bk]['biome'])
        s = find_spot(8, 30, allow=allow, tries=600, away=48)
        if not s:
            s = find_spot(8, 24, tries=300, away=48)
        if not s:
            continue
        tx, ty = s
        clear(tx, ty, 8)
        for k in range(14):
            a = k / 14 * math.tau
            xx, yy = int(tx + math.cos(a) * 9), int(ty + math.sin(a) * 9)
            if rnd.random() < 0.6 and 0 <= xx < W and 0 <= yy < H and tl[yy * W + xx] not in (T_DEEP, T_SHALLOW):
                dec[yy * W + xx] = D_PILLAR if bl[yy * W + xx] not in (B_FOREST,) else D_BIGTREE
        gm.arenas.append((px(tx, ty)[0], px(tx, ty)[1], bk))
        add_poi('arena', tx, ty, boss=bk)

    # ruinas
    for _ in range(26):
        s = find_spot(8, 18, away=30)
        if not s:
            continue
        tx, ty = s
        hw, hh = rnd.randint(5, 8), rnd.randint(4, 6)
        clear(tx, ty, max(hw, hh) + 1, circle=False)
        for yy in range(ty - hh, ty + hh + 1):
            for xx in range(tx - hw, tx + hw + 1):
                i = yy * W + xx
                edge = abs(xx - tx) == hw or abs(yy - ty) == hh
                if edge:
                    tl[i] = T_WALL if rnd.random() < 0.72 else T_FLOOR
                else:
                    tl[i] = T_FLOOR if rnd.random() < 0.85 else BIOMES[bl[i]]['ground']
                    if rnd.random() < 0.04:
                        dec[i] = D_PILLAR
        # puertas
        for (xx, yy) in ((tx, ty - hh), (tx, ty + hh), (tx - hw, ty), (tx + hw, ty)):
            tl[yy * W + xx] = T_FLOOR
            for o in (-1, 1):
                if abs(xx - tx) == hw:
                    tl[(yy + o) * W + xx] = T_FLOOR
                else:
                    tl[yy * W + xx + o] = T_FLOOR
        tr = tier_at(tx, ty)
        add_chest(tx, ty, tr + 1)
        dec[(ty) * W + tx - 1] = D_NONE; dec[ty * W + tx + 1] = D_NONE
        add_poi('ruin', tx, ty)
        kinds = list(BIOMES[bl[ty * W + tx]]['enemies'].keys()) or ['bandido']
        gm.packs.append((px(tx, ty)[0], px(tx, ty)[1], [rnd.choice(kinds) for _ in range(rnd.randint(3, 6))], tr, True))

    # campamentos
    for _ in range(48):
        s = find_spot(5, 14, away=26)
        if not s:
            continue
        tx, ty = s
        clear(tx, ty, 5)
        dec[ty * W + tx] = D_CAMPFIRE
        for k in range(rnd.randint(3, 5)):
            a = k / 5 * math.tau + rnd.random() * 0.5
            xx, yy = int(round(tx + math.cos(a) * 3.4)), int(round(ty + math.sin(a) * 3.4))
            dec[yy * W + xx] = D_TENT
        cxx, cyy = tx + rnd.choice((-2, 2)), ty + rnd.choice((-2, 2))
        dec[cyy * W + cxx] = D_NONE
        tr = tier_at(tx, ty)
        add_chest(cxx, cyy, tr)
        add_poi('camp', tx, ty)
        table = BIOMES[bl[ty * W + tx]]['enemies'] or BIOMES[B_PLAINS]['enemies']
        kinds = [k for k, w in table.items() for _ in range(w)]
        gm.packs.append((px(tx, ty)[0], px(tx, ty)[1], [rnd.choice(kinds) for _ in range(rnd.randint(3, 5))], tr, False))

    # cofres sueltos y botín tirado
    for _ in range(45):
        s = find_spot(1, 6)
        if s:
            clear(s[0], s[1], 1)
            add_chest(s[0], s[1], tier_at(*s))
    for _ in range(240):
        tx, ty = rnd.randrange(6, W - 6), rnd.randrange(6, H - 6)
        i = ty * W + tx
        if tl[i] in SOLID_TILES or tl[i] in (T_SHALLOW, T_LAVA) or dec[i] in SOLID_DECOR:
            continue
        gm.loot_spots.append((px(tx, ty)[0], px(tx, ty)[1], tier_at(tx, ty)))

    # ---------------------------------------------------------- caminos
    prog('Trazando caminos...')
    nodes = gm.graces + gm.churches + [(a[0], a[1]) for a in gm.arenas[:6]]
    edges = set()
    for i, (ax, ay) in enumerate(nodes):
        ds = sorted(((ax - bx) ** 2 + (ay - by) ** 2, j) for j, (bx, by) in enumerate(nodes) if j != i)
        for _, j in ds[:2]:
            edges.add((min(i, j), max(i, j)))
    for i, j in edges:
        ax, ay = nodes[i][0] / TILE, nodes[i][1] / TILE
        bx, by = nodes[j][0] / TILE, nodes[j][1] / TILE
        d = math.hypot(bx - ax, by - ay)
        if d > 90:
            continue
        n = int(d * 1.5)
        ph = rnd.random() * 10
        nx, ny = -(by - ay) / (d + 1e-9), (bx - ax) / (d + 1e-9)
        for k in range(n + 1):
            t = k / max(1, n)
            wob = math.sin(t * math.pi) * math.sin(t * 7 + ph) * 4
            x = ax + (bx - ax) * t + nx * wob
            y = ay + (by - ay) * t + ny * wob
            for ox in (0, 1):
                for oy in (0, 1):
                    xx, yy = int(x) + ox - (1 if ox else 0) * 0, int(y) + oy
                    if not (2 <= xx < W - 2 and 2 <= yy < H - 2):
                        continue
                    ii = yy * W + xx
                    if tl[ii] in (T_WALL, T_FLOOR):
                        continue
                    if tl[ii] in (T_DEEP, T_SHALLOW, T_LAVA):
                        tl[ii] = T_BRIDGE
                    else:
                        tl[ii] = T_ROAD
                    dec[ii] = D_NONE

    # ---------------------------------------------------------- arena final (gran isla artificial)
    AR = 30
    best_c, best_land = None, 1e9
    for (cx_, cy_) in ((W - 40, 40), (40, 40), (40, H - 40), (W - 40, H - 40)):
        land = 0
        for yy in range(cy_ - AR - 3, cy_ + AR + 4, 2):
            for xx in range(cx_ - AR - 3, cx_ + AR + 4, 2):
                if math.hypot(xx - cx_, yy - cy_) <= AR + 3 and tl[yy * W + xx] not in (T_DEEP, T_SHALLOW):
                    land += 1
        if land < best_land:
            best_c, best_land = (cx_, cy_), land
    fx, fy = best_c
    for yy in range(fy - AR - 5, fy + AR + 6):
        for xx in range(fx - AR - 5, fx + AR + 6):
            if not (0 <= xx < W and 0 <= yy < H):
                continue
            dd = math.hypot(xx - fx, yy - fy)
            i = yy * W + xx
            if dd <= AR:
                tl[i] = T_FLOOR
                dec[i] = D_NONE
                bl[i] = B_CURSED
            elif dd <= AR + 1.4:
                tl[i] = T_WALL
                dec[i] = D_NONE
                bl[i] = B_CURSED
            elif dd <= AR + 5:
                tl[i] = T_DEEP
                dec[i] = D_NONE
                bl[i] = B_OCEAN
    for k in range(12):
        a_ = k / 12 * math.tau
        xx, yy = int(fx + math.cos(a_) * 22), int(fy + math.sin(a_) * 22)
        dec[yy * W + xx] = D_PILLAR
    for k in range(6):
        a_ = k / 6 * math.tau + 0.26
        xx, yy = int(fx + math.cos(a_) * 11), int(fy + math.sin(a_) * 11)
        dec[yy * W + xx] = D_STATUE
    gm.final_arena = px(fx, fy)
    gm.final_r = AR

    # ---------------------------------------------------------- mazmorras
    prog('Excavando mazmorras...')
    S = 34
    fax, fay = fx, fy
    boxes = []
    cands = []
    for ty_ in range(21, H - 21, 3):
        for tx_ in range(21, W - 21, 3):
            if min(tx_, ty_, W - tx_, H - ty_) < 48:
                cands.append((tx_, ty_))
    rnd.shuffle(cands)

    def box_ok(cx_, cy_):
        x0, y0 = cx_ - S // 2 - 2, cy_ - S // 2 - 2
        x1, y1 = x0 + S + 4, y0 + S + 4
        if x0 < 1 or y0 < 1 or x1 >= W - 1 or y1 >= H - 1:
            return False
        if abs(cx_ - fax) < S // 2 + AR + 8 and abs(cy_ - fay) < S // 2 + AR + 8:
            return False
        for bx0, by0, bx1, by1 in boxes:
            if x0 < bx1 + 3 and x1 > bx0 - 3 and y0 < by1 + 3 and y1 > by0 - 3:
                return False
        for yy in range(y0, y1, 2):
            for xx in range(x0, x1, 2):
                if tl[yy * W + xx] not in (T_DEEP, T_SHALLOW):
                    return False
        return True
    for (cx_, cy_) in cands:
        if len(boxes) >= 7:
            break
        if box_ok(cx_, cy_):
            boxes.append((cx_ - S // 2, cy_ - S // 2, cx_ - S // 2 + S, cy_ - S // 2 + S))
    uniq_order = rnd.sample(range(len(UNIQUE_ORDER)), len(UNIQUE_ORDER))
    ents = []
    for _ in boxes:
        e_ = find_spot(2, 9, away=34, tries=1500)
        if e_ and math.hypot(e_[0] - fx, e_[1] - fy) < AR + 10:
            e_ = None
        if e_ and bl[e_[1] * W + e_[0]] not in (B_OCEAN,):
            ents.append(e_)
    for k, ((bx0, by0, bx1, by1), ent) in enumerate(zip(boxes, ents)):
        clear(ent[0], ent[1], 2)
        theme = bl[ent[1] * W + ent[0]]
        theme = {B_MOUNTAIN: B_PLAINS, B_BEACH: B_PLAINS, B_OCEAN: B_PLAINS}.get(theme, theme)
        name, floor_t, wall_t = DUNGEON_THEMES.get(theme, DUNGEON_THEMES[B_PLAINS])
        for yy in range(by0 - 2, by1 + 2):
            for xx in range(bx0 - 2, bx1 + 2):
                i = yy * W + xx
                tl[i], dec[i], bl[i] = T_DEEP, D_NONE, B_OCEAN
        for yy in range(by0, by1):
            for xx in range(bx0, bx1):
                i = yy * W + xx
                tl[i], bl[i] = wall_t, theme
        cell = S // 3
        rooms = {}
        for gy in range(3):
            for gx in range(3):
                rw, rh = rnd.randint(6, 9), rnd.randint(6, 9)
                rx = min(max(bx0 + 1, bx0 + gx * cell + (cell - rw) // 2 + rnd.randint(-1, 1)), bx1 - rw - 1)
                ry = min(max(by0 + 1, by0 + gy * cell + (cell - rh) // 2 + rnd.randint(-1, 1)), by1 - rh - 1)
                rooms[(gx, gy)] = (rx, ry, rw, rh)
                for yy in range(ry, ry + rh):
                    for xx in range(rx, rx + rw):
                        tl[yy * W + xx] = floor_t
        ctr = lambda r: (r[0] + r[2] // 2, r[1] + r[3] // 2)

        def corridor(a, b):
            (ax, ay), (bx, by) = ctr(rooms[a]), ctr(rooms[b])
            x, y = ax, ay
            while x != bx:
                for o in (0, 1):
                    tl[(y + o) * W + x] = floor_t
                x += 1 if bx > x else -1
            while y != by:
                for o in (0, 1):
                    tl[y * W + x + o] = floor_t
                y += 1 if by > y else -1
        start = (rnd.randint(0, 2), 2)
        depth = {start: 0}
        stack = [start]
        while stack:
            cur = stack[-1]
            nb = [(cur[0] + dx, cur[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                  if (cur[0] + dx, cur[1] + dy) in rooms and (cur[0] + dx, cur[1] + dy) not in depth]
            if nb:
                n = rnd.choice(nb)
                depth[n] = depth[cur] + 1
                corridor(cur, n)
                stack.append(n)
            else:
                stack.pop()
        for _ in range(2):
            a = rnd.choice(list(rooms))
            b = (a[0] + rnd.choice((-1, 1)), a[1])
            if b in rooms:
                corridor(a, b)
        boss_room = max(depth, key=lambda q: depth[q])
        deco = {B_CURSED: (D_TOMB, D_PILLAR), B_SNOW: (D_ICESPIKE, D_PILLAR), B_VOLCANO: (D_OBSIDIAN, D_BONES),
                B_CRYSTAL: (D_CRYSTAL, D_GLOWSHROOM), B_DESERT: (D_PILLAR, D_BONES), B_SWAMP: (D_GLOWSHROOM, D_MUSHROOM),
                B_FOREST: (D_GLOWSHROOM, D_BUSH), B_PLAINS: (D_BONES, D_PILLAR)}.get(theme, (D_PILLAR, D_BONES))
        table = BIOMES[theme]['enemies'] or BIOMES[B_PLAINS]['enemies']
        kinds = [kk for kk, ww in table.items() for _ in range(ww) if not ENEMIES[kk].get('elite')] or ['esqueleto']
        for key, (rx, ry, rw, rh) in rooms.items():
            for (xx, yy) in ((rx, ry), (rx + rw - 1, ry), (rx, ry + rh - 1), (rx + rw - 1, ry + rh - 1)):
                dec[yy * W + xx] = D_CAMPFIRE
            for _ in range(rnd.randint(1, 3)):
                xx, yy = rnd.randint(rx + 1, rx + rw - 2), rnd.randint(ry + 1, ry + rh - 2)
                if (xx, yy) != ctr((rx, ry, rw, rh)):
                    dec[yy * W + xx] = rnd.choice(deco)
            if key not in (start, boss_room):
                c = px(*ctr((rx, ry, rw, rh)))
                gm.packs.append((c[0], c[1], [rnd.choice(kinds) for _ in range(rnd.randint(3, 5))], 3, rnd.random() < 0.45))
        sr = rooms[start]
        sc = ctr(sr)
        for yy in range(sc[1] - 1, sc[1] + 3):
            for xx in range(sc[0] - 1, sc[0] + 2):
                dec[yy * W + xx] = D_NONE
        br = rooms[boss_room]
        bc = ctr(br)
        for yy in range(br[1], br[1] + br[3]):
            for xx in range(br[0], br[0] + br[2]):
                if dec[yy * W + xx] not in (D_CAMPFIRE,):
                    dec[yy * W + xx] = D_NONE
        cands_b = [bk for bk in FIELD_BOSSES if theme in BOSSES[bk]['biome']] or FIELD_BOSSES
        boss = rnd.choice(cands_b)
        chest_t = (bc[0], max(br[1], bc[1] - 2))
        add_chest(chest_t[0], chest_t[1], 5)
        cid = chest_id[0] - 1
        did = len(gm.dungeons)
        gm.dungeons.append({'id': did, 'name': name, 'theme': theme, 'ex': px(*ent)[0], 'ey': px(*ent)[1],
                            'ix': px(sc[0], sc[1] + 2)[0], 'iy': px(sc[0], sc[1] + 2)[1], 'box': [bx0, by0, bx1, by1],
                            'boss': boss, 'bx': px(*bc)[0], 'by': px(bc[0], bc[1] + 1)[1], 'uniq': uniq_order[k % len(uniq_order)],
                            'chest': cid, 'qx': px(*sc)[0], 'qy': px(*sc)[1]})
        add_poi('dungeon', ent[0], ent[1], did=did, name=name)
        add_poi('dexit', sc[0], sc[1], did=did, name=name)

    # ---------------------------------------------------------- manadas errantes
    prog('Soltando a las bestias...')
    for _ in range(460):
        tx, ty = rnd.randrange(6, W - 6), rnd.randrange(6, H - 6)
        i = ty * W + tx
        if tl[i] in SOLID_TILES or tl[i] in (T_SHALLOW, T_LAVA, T_BRIDGE) or dec[i] in SOLID_DECOR:
            continue
        if math.hypot(tx - sp[0], ty - sp[1]) < 24:
            continue
        b = bl[i]
        table = BIOMES[b]['enemies']
        if not table:
            continue
        kinds = [k for k, w in table.items() for _ in range(w) if not ENEMIES[k].get('elite')]
        k0 = rnd.choice(kinds)
        n = rnd.randint(1, 2) if ENEMIES[k0]['ai'] not in ('swarm',) else rnd.randint(2, 4)
        if k0 == 'lobo' or k0 == 'lobo_escarcha':
            n = rnd.randint(2, 3)
        pack = [k0] * n
        if ENEMIES[k0].get('human') or ENEMIES[k0]['ai'] == 'pattern':
            n = 1
            pack = [k0]
        elif rnd.random() < 0.3:
            pack.append(rnd.choice(kinds))
        gm.packs.append((px(tx, ty)[0], px(tx, ty)[1], pack, tier_at(tx, ty), False))

    gm.rebuild_solid()
    prog('Listo')
    return gm


# ------------------------------------------------------------- santuario (lobby jugable)
def generate_hub():
    """El Bastión del Crepúsculo: fortaleza-lobby con gran salón, mesa redonda, salón de héroes, armería, patio y estancias."""
    W = H = 84
    gm = GameMap(W, H)
    gm.seed = 4242
    rnd = random.Random(4242)
    tl, dec, bl = gm.tiles, gm.decor, gm.biome
    for i in range(W * H):
        tl[i] = T_DEEP
        bl[i] = B_OCEAN
    # masa de la fortaleza
    for y in range(8, 77):
        for x in range(8, 80):
            dx = max(0, abs(x - 44) - 30)
            dy = max(0, abs(y - 42) - 28)
            if dx * dx + dy * dy <= 30:
                tl[y * W + x] = T_WALL
                bl[y * W + x] = B_PLAINS

    def rect(x0, y0, x1, y1, t=T_FLOOR):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                tl[y * W + x] = t
                bl[y * W + x] = B_PLAINS

    def circ(cx, cy, r, t=T_FLOOR):
        for y in range(cy - r - 1, cy + r + 2):
            for x in range(cx - r - 1, cx + r + 2):
                if math.hypot(x - cx, y - cy) <= r + 0.3:
                    tl[y * W + x] = t
    C = (44, 44)
    circ(C[0], C[1], 11)                       # gran salón
    rect(42, 22, 46, 33)                        # pasillo norte
    rect(24, 11, 64, 22)                        # salón de los héroes
    rect(24, 42, 33, 46)                        # pasillo oeste
    rect(12, 36, 24, 52)                        # armería
    rect(55, 42, 61, 46)                        # pasillo este
    rect(61, 30, 77, 58, T_GRASS)               # patio de entrenamiento
    rect(42, 55, 46, 58)                        # pasillo sur
    rect(32, 58, 56, 70)                        # patio de entrada
    rect(26, 62, 32, 65)                        # pasillo al custodio
    rect(14, 58, 26, 69)                        # estancia del custodio
    rect(56, 62, 62, 65)                        # pasillo a las gestas
    rect(62, 58, 74, 69)                        # biblioteca de gestas
    for y in range(31, 58):
        for x in range(62, 77):
            i = y * W + x
            if tl[i] == T_GRASS and rnd.random() < 0.1:
                dec[i] = rnd.choice((D_TUFT, D_TUFT, D_FLOWERS))
    for (x, y) in ((63, 32), (75, 32), (63, 56), (75, 56)):
        dec[y * W + x] = D_TREE
    # columnas y braseros
    for k in range(12):
        a = k / 12 * math.tau + math.pi / 12
        x, y = int(round(C[0] + math.cos(a) * 9.5)), int(round(C[1] + math.sin(a) * 9.5))
        dec[y * W + x] = D_PILLAR if k % 3 else D_CAMPFIRE
    for x in (25, 63):
        for y in (12, 21):
            dec[y * W + x] = D_CAMPFIRE
    for (x, y) in ((13, 37), (23, 37), (13, 51), (23, 51), (15, 59), (25, 59), (15, 68), (25, 68), (63, 59), (73, 59), (63, 68), (73, 68),
                   (33, 59), (55, 59), (33, 69), (55, 69)):
        dec[y * W + x] = D_CAMPFIRE
    for x in (36, 40, 48, 52):
        dec[67 * W + x] = D_PILLAR
    px = lambda tx, ty: (tx * TILE + TILE / 2, ty * TILE + TILE / 2)
    pid = 0
    # estatuas de los héroes
    for i, ch in enumerate(CHAR_ORDER):
        row = 0 if i < 8 else 1
        j = i if i < 8 else i - 8
        n_row = 8 if row == 0 else len(CHAR_ORDER) - 8
        tx = 44 - (n_row - 1) * 2.15 + j * 4.3
        x, y = px(int(round(tx)), 14 if row == 0 else 19)
        gm.pois.append(dict(k='pedestal', x=x, y=y, id=pid, char=ch))
        pid += 1
    x, y = px(*C)
    gm.pois.append(dict(k='table', x=x, y=y, id=pid))
    pid += 1
    gm.hub_racks = []
    ax, ay = px(18, 43)
    gm.pois.append(dict(k='arsenal', x=ax, y=ay, id=pid))
    pid += 1
    x, y = px(20, 62)
    gm.pois.append(dict(k='custodio', x=x, y=y, id=pid))
    pid += 1
    x, y = px(68, 62)
    gm.pois.append(dict(k='gestas', x=x, y=y, id=pid))
    pid += 1
    x, y = px(44, 66)
    gm.pois.append(dict(k='altar', x=x, y=y, id=pid))
    pid += 1
    x, y = px(18, 49)
    gm.pois.append(dict(k='vestidor', x=x, y=y, id=pid))
    pid += 1
    x, y = px(51, 63)
    gm.pois.append(dict(k='caliz', x=x, y=y, id=pid))
    pid += 1
    gm.hub_dummies = []
    for i in range(6):
        tx, ty = 65 + (i % 3) * 4, 38 + (i // 3) * 10
        gm.hub_dummies.append(px(tx, ty))
    rugs = [('c', C[0], C[1], 6.5), ('r', 42.6, 22, 45.4, 33), ('r', 25.6, 16.2, 62.4, 17.0), ('r', 25, 43.3, 32.5, 45.7),
            ('r', 42.6, 55, 45.4, 64)]
    for r in rugs:
        if r[0] == 'c':
            x, y = px(r[1], r[2])
            gm.pois.append(dict(k='rug', x=x, y=y, id=pid, r=r[3] * TILE, shape='c'))
        else:
            x0, y0 = r[1] * TILE, r[2] * TILE
            gm.pois.append(dict(k='rug', x=(x0 + r[3] * TILE) / 2, y=(y0 + r[4] * TILE) / 2, id=pid, shape='r', w=(r[3] - r[1]) * TILE,
                                h=(r[4] - r[2]) * TILE))
        pid += 1
    for i, x in enumerate(range(29, 61, 4)):
        bx, by = px(x, 12)
        gm.pois.append(dict(k='banner', x=bx, y=by - 10, id=pid, col=CHARACTERS[CHAR_ORDER[i % 8]]['col']))
        pid += 1
    for (tx, ty, text) in ((44, 11.2, 'Salón de los Héroes'), (18, 35.2, 'Armería'), (69, 29.2, 'Patio de entrenamiento'),
                           (20, 57.2, 'Estancia del Custodio'), (68, 57.2, 'Biblioteca de las Gestas'), (44, 71.5, 'Puerta del Crepúsculo')):
        gm.pois.append(dict(k='label', x=tx * TILE + 16, y=ty * TILE, id=pid, text=text))
        pid += 1
    gm.spawn = px(44, 52)
    gm.final_arena = (0, 0)
    gm.rebuild_solid()
    return gm


if __name__ == '__main__':
    import time
    import sys
    t = time.time()
    gm = generate(int(sys.argv[1]) if len(sys.argv) > 1 else 1234, progress=print)
    print('tiempo', time.time() - t)
    cnt = {}
    for b in gm.biome:
        cnt[b] = cnt.get(b, 0) + 1
    for b, c in sorted(cnt.items()):
        print(BIOMES[b]['name'], c * 100 // len(gm.biome), '%')
    print('graces', len(gm.graces), 'churches', len(gm.churches), 'arenas', len(gm.arenas), 'chests', len(gm.chests), 'packs', len(gm.packs))
    s = pygame.Surface((gm.w, gm.h))
    for y in range(gm.h):
        for x in range(gm.w):
            i = y * gm.w + x
            c = TILE_COLORS[gm.tiles[i]]
            if gm.decor[i] in SOLID_DECOR:
                c = tuple(max(0, v - 40) for v in c)
            s.set_at((x, y), c)
    for p in gm.pois:
        col = {'grace': (255, 220, 80), 'church': (255, 255, 255), 'arena': (255, 0, 0), 'ruin': (150, 150, 150), 'camp': (255, 120, 0)}.get(p['k'], (200, 80, 255))
        pygame.draw.circle(s, col, (int(p['x'] / TILE), int(p['y'] / TILE)), 3)
    pygame.image.save(pygame.transform.scale(s, (gm.w * 2, gm.h * 2)), sys.argv[2] if len(sys.argv) > 2 else 'preview.png')
