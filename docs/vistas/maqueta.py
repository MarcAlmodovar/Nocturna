"""Maquetas de vista 3/4 e isométrica para comparar con la vista cenital actual."""
import os, sys, math, random
os.environ['SDL_VIDEODRIVER'] = 'dummy'
import pygame; pygame.init()
W, H = 1280, 720
OUT = sys.argv[1]
F = pygame.font.SysFont('dejavusans', 18, bold=True)

def sh(c, f): return tuple(max(0, min(255, int(v * f))) for v in c)

def shadow(s, x, y, w, h, a=90):
    t = pygame.Surface((w * 2, h * 2), pygame.SRCALPHA)
    pygame.draw.ellipse(t, (0, 0, 0, a), (0, 0, w * 2, h * 2)); s.blit(t, (x - w, y - h))

# ---------------------------------------------------------------- figuras de pie (comunes)
def knight(s, x, y, k=1.0, cape=(150, 30, 40), arm=(150, 160, 175), plume=(200, 40, 40), face=1):
    shadow(s, x, y, 13 * k, 5 * k)
    def R(a, b, w, h, c): pygame.draw.rect(s, c, (x + a * k, y + b * k, w * k, h * k), border_radius=int(2 * k))
    # capa
    pygame.draw.polygon(s, sh(cape, .75), [(x - 9 * k, y - 34 * k), (x + 9 * k, y - 34 * k), (x + 12 * k, y - 6 * k), (x - 12 * k, y - 6 * k)])
    # piernas
    R(-7, -16, 6, 15, sh(arm, .7)); R(1, -16, 6, 15, sh(arm, .7))
    R(-8, -3, 7, 3, (50, 40, 35)); R(1, -3, 7, 3, (50, 40, 35))
    # torso
    R(-10, -36, 20, 22, arm); R(-10, -36, 20, 4, sh(arm, 1.2))
    R(-4, -32, 8, 20, cape)  # tabardo
    pygame.draw.line(s, (220, 190, 90), (x - 10 * k, y - 17 * k), (x + 10 * k, y - 17 * k), max(1, int(2 * k)))
    # escudo
    pygame.draw.polygon(s, (70, 80, 120), [(x - 17 * k, y - 32 * k), (x - 7 * k, y - 32 * k), (x - 7 * k, y - 20 * k), (x - 12 * k, y - 13 * k), (x - 17 * k, y - 20 * k)])
    pygame.draw.polygon(s, (210, 180, 90), [(x - 17 * k, y - 32 * k), (x - 7 * k, y - 32 * k), (x - 7 * k, y - 20 * k), (x - 12 * k, y - 13 * k), (x - 17 * k, y - 20 * k)], max(1, int(k)))
    # espada
    pygame.draw.line(s, (225, 230, 240), (x + 12 * k, y - 22 * k), (x + 22 * k, y - 50 * k), max(2, int(3 * k)))
    pygame.draw.line(s, (180, 150, 70), (x + 7 * k, y - 22 * k), (x + 17 * k, y - 20 * k), max(2, int(2 * k)))
    R(9, -26, 6, 8, sh(arm, .9))
    # yelmo
    pygame.draw.circle(s, arm, (x, y - 43 * k), 8 * k)
    pygame.draw.circle(s, sh(arm, 1.25), (x - 2 * k, y - 46 * k), 3 * k)
    pygame.draw.rect(s, (20, 20, 25), (x - 6 * k, y - 44 * k, 12 * k, 2.5 * k))
    pygame.draw.line(s, (20, 20, 25), (x, y - 44 * k), (x, y - 38 * k), max(1, int(k)))
    pygame.draw.polygon(s, plume, [(x, y - 51 * k), (x + 3 * k, y - 60 * k), (x + 9 * k, y - 56 * k), (x + 3 * k, y - 49 * k)])

def skeleton(s, x, y, k=1.0):
    shadow(s, x, y, 11 * k, 4 * k)
    b = (225, 220, 200); d = (120, 110, 95)
    L = lambda a, c, w=2: pygame.draw.line(s, c, (x + a[0] * k, y + a[1] * k), (x + a[2] * k, y + a[3] * k), max(1, int(w * k)))
    L((-4, -16, -6, 0), b); L((4, -16, 6, 0), b)
    pygame.draw.ellipse(s, b, (x - 7 * k, y - 20 * k, 14 * k, 6 * k))
    L((0, -20, 0, -36), b, 3)
    for i in range(4): L((-7, -34 + i * 4, 7, -34 + i * 4), d if i % 2 else b, 1.5)
    L((-7, -35, -14, -22), b); L((7, -35, 15, -24), b)
    pygame.draw.line(s, (150, 140, 120), (x + 15 * k, y - 24 * k), (x + 24 * k, y - 46 * k), max(2, int(3 * k)))
    pygame.draw.circle(s, b, (x, y - 43 * k), 7 * k)
    pygame.draw.circle(s, (30, 10, 10), (x - 3 * k, y - 43 * k), 2 * k); pygame.draw.circle(s, (30, 10, 10), (x + 3 * k, y - 43 * k), 2 * k)
    pygame.draw.circle(s, (255, 80, 40), (x - 3 * k, y - 43 * k), max(1, int(k)))
    L((-4, -38, 4, -38), d, 1)

def villager(s, x, y, k=1.0, tunic=(70, 120, 70), hair=(90, 50, 25), skin=(230, 180, 140)):
    shadow(s, x, y, 10 * k, 4 * k)
    pygame.draw.rect(s, (60, 45, 35), (x - 6 * k, y - 14 * k, 5 * k, 13 * k)); pygame.draw.rect(s, (60, 45, 35), (x + 1 * k, y - 14 * k, 5 * k, 13 * k))
    pygame.draw.polygon(s, tunic, [(x - 8 * k, y - 32 * k), (x + 8 * k, y - 32 * k), (x + 10 * k, y - 12 * k), (x - 10 * k, y - 12 * k)])
    pygame.draw.line(s, sh(tunic, .6), (x - 9 * k, y - 20 * k), (x + 9 * k, y - 20 * k), max(1, int(2 * k)))
    pygame.draw.rect(s, skin, (x - 12 * k, y - 30 * k, 4 * k, 12 * k)); pygame.draw.rect(s, skin, (x + 8 * k, y - 30 * k, 4 * k, 12 * k))
    pygame.draw.circle(s, skin, (x, y - 39 * k), 7 * k)
    pygame.draw.ellipse(s, hair, (x - 8 * k, y - 48 * k, 16 * k, 9 * k))
    pygame.draw.circle(s, (30, 20, 20), (x - 3 * k, y - 39 * k), max(1, int(k))); pygame.draw.circle(s, (30, 20, 20), (x + 3 * k, y - 39 * k), max(1, int(k)))

def tree(s, x, y, k=1.0, col=(50, 120, 50)):
    shadow(s, x + 6 * k, y, 26 * k, 9 * k, 80)
    pygame.draw.rect(s, (90, 60, 35), (x - 5 * k, y - 30 * k, 10 * k, 30 * k))
    pygame.draw.rect(s, (70, 45, 25), (x + 1 * k, y - 30 * k, 4 * k, 30 * k))
    for dx, dy, r, f in ((-14, -42, 17, .8), (14, -44, 17, .8), (0, -58, 20, .9), (-8, -50, 16, 1.0), (8, -52, 16, 1.05), (0, -66, 13, 1.15)):
        pygame.draw.circle(s, sh(col, f), (x + dx * k, y + dy * k), r * k)
    rnd = random.Random(int(x * 7 + y))
    for _ in range(6):
        pygame.draw.circle(s, (200, 50, 60), (x + rnd.randint(-22, 22) * k, y + rnd.randint(-70, -38) * k), max(1, int(2 * k)))

def torch(s, x, y, t, k=1.0):
    pygame.draw.line(s, (70, 50, 30), (x, y), (x, y - 26 * k), max(2, int(3 * k)))
    g = pygame.Surface((90, 90))
    for r in range(44, 0, -2): v = (44 - r) / 44; pygame.draw.circle(g, (int(70 * v * v), int(40 * v * v), int(10 * v * v)), (45, 45), r)
    s.blit(g, (x - 45, y - 29 * k - 45), special_flags=pygame.BLEND_RGB_ADD)
    pygame.draw.circle(s, (255, 150, 40), (x, y - 29 * k), 5 * k); pygame.draw.circle(s, (255, 240, 150), (x, y - 30 * k), 2.5 * k)

def label(s, txt, sub):
    b = pygame.Surface((W, 64), pygame.SRCALPHA); b.fill((0, 0, 0, 150)); s.blit(b, (0, 0))
    s.blit(F.render(txt, True, (240, 220, 160)), (16, 8))
    s.blit(pygame.font.SysFont('dejavusans', 14).render(sub, True, (220, 220, 220)), (16, 36))

def grass_tile(s, rx, ry, w, h, rnd, base=(70, 130, 60)):
    for _ in range(int(w * h / 90)):
        px, py = rx + rnd.random() * w, ry + rnd.random() * h
        c = sh(base, 0.8 + rnd.random() * 0.4)
        pygame.draw.line(s, c, (px, py), (px + rnd.uniform(-1.5, 1.5), py - rnd.uniform(2, 5)), 1)

# ---------------------------------------------------------------- vista 3/4
def view_34():
    s = pygame.Surface((W, H)); rnd = random.Random(3)
    T = 40
    s.fill((72, 128, 60))
    for ty in range(0, H, T):
        for tx in range(0, W, T):
            grass_tile(s, tx, ty, T, T, rnd)
    # camino
    for i in range(0, W + 40, 20):
        yy = 470 + math.sin(i / 160) * 40
        pygame.draw.circle(s, (150, 125, 85), (i, yy), 34)
    for i in range(0, W + 40, 9):
        yy = 470 + math.sin(i / 160) * 40 + rnd.uniform(-22, 22)
        pygame.draw.ellipse(s, (130, 108, 72), (i, yy, rnd.randint(5, 12), rnd.randint(3, 6)))
    # muralla con torre (fondo)
    wy = 150
    for x0 in range(-20, W, 64):
        if 560 < x0 < 760: continue
        pygame.draw.rect(s, (115, 112, 108), (x0, wy, 64, 70))
        for r in range(4):
            for c in range(4):
                off = 8 if r % 2 else 0
                pygame.draw.rect(s, sh((115, 112, 108), 0.85 + rnd.random() * 0.25), (x0 + c * 16 + off - 8, wy + 8 + r * 15, 15, 14), 0)
                pygame.draw.rect(s, (80, 78, 75), (x0 + c * 16 + off - 8, wy + 8 + r * 15, 15, 14), 1)
        pygame.draw.rect(s, (150, 148, 142), (x0, wy - 14, 64, 14))
        for c in range(0, 64, 16): pygame.draw.rect(s, (150, 148, 142), (x0 + c, wy - 26, 9, 12))
    pygame.draw.rect(s, (60, 58, 55), (0, wy + 70, W, 6))
    # puerta grande
    pygame.draw.rect(s, (100, 98, 95), (560, wy - 70, 200, 146))
    for r in range(9):
        for c in range(7):
            pygame.draw.rect(s, (85, 83, 80), (560 + c * 29 + (r % 2) * 14 - 7, wy - 66 + r * 16, 28, 15), 1)
    pygame.draw.rect(s, (145, 142, 136), (552, wy - 86, 216, 16))
    for c in range(0, 216, 22): pygame.draw.rect(s, (145, 142, 136), (552 + c, wy - 100, 12, 14))
    pygame.draw.rect(s, (40, 28, 20), (622, wy, 76, 76), border_top_left_radius=38, border_top_right_radius=38)
    for c in range(5): pygame.draw.line(s, (90, 80, 70), (630 + c * 15, wy + 6), (630 + c * 15, wy + 76), 3)
    pygame.draw.rect(s, (150, 30, 40), (580, wy - 60, 26, 60)); pygame.draw.rect(s, (150, 30, 40), (714, wy - 60, 26, 60))
    pygame.draw.polygon(s, (220, 190, 90), [(593, wy - 45), (600, wy - 30), (586, wy - 30)])
    pygame.draw.polygon(s, (220, 190, 90), [(727, wy - 45), (734, wy - 30), (720, wy - 30)])
    # casa
    hx, hy = 170, 300
    pygame.draw.rect(s, (215, 200, 170), (hx, hy, 220, 110))
    for i in range(0, 220, 44): pygame.draw.rect(s, (110, 75, 45), (hx + i, hy, 8, 110))
    pygame.draw.rect(s, (110, 75, 45), (hx, hy + 50, 220, 7))
    pygame.draw.polygon(s, (150, 60, 45), [(hx - 20, hy + 4), (hx + 240, hy + 4), (hx + 200, hy - 80), (hx + 20, hy - 80)])
    for r in range(6):
        yy = hy + 4 - r * 14
        pygame.draw.line(s, (120, 45, 35), (hx - 20 + r * 6.6, yy), (hx + 240 - r * 6.6, yy), 2)
    pygame.draw.rect(s, (130, 130, 128), (hx + 160, hy - 120, 26, 60))
    pygame.draw.rect(s, (70, 45, 30), (hx + 90, hy + 50, 40, 60), border_top_left_radius=20, border_top_right_radius=20)
    for wx in (hx + 24, hx + 160):
        pygame.draw.rect(s, (255, 210, 120), (wx, hy + 64, 32, 28)); pygame.draw.rect(s, (90, 60, 35), (wx, hy + 64, 32, 28), 3)
        pygame.draw.line(s, (90, 60, 35), (wx + 16, hy + 64), (wx + 16, hy + 92), 2)
    shadow(s, hx + 110, hy + 112, 125, 10, 70)
    # cartel
    pygame.draw.rect(s, (110, 75, 45), (hx + 236, hy + 60, 6, 50))
    pygame.draw.rect(s, (150, 110, 70), (hx + 220, hy + 58, 50, 24))
    s.blit(pygame.font.SysFont('dejavusans', 11, bold=True).render('POSADA', True, (60, 40, 20)), (hx + 222, hy + 64))
    # objetos ordenados por y
    t = 1.0
    objs = [(430, tree, (1.25,)), (560, tree, (1.1, (60, 135, 55))), (690, tree, (1.3, (45, 110, 50))), (330, tree, (1.0,))]
    xs = {430: 1050, 560: 90, 690: 1180, 330: 900}
    things = [(y, lambda y=y, f=f, a=a: f(s, xs[y], y, *a)) for y, f, a in objs]
    things += [(500, lambda: knight(s, 640, 500, 1.35)), (520, lambda: skeleton(s, 820, 520, 1.3)), (470, lambda: skeleton(s, 900, 460, 1.3)),
               (420, lambda: villager(s, 470, 420, 1.2)), (432, lambda: villager(s, 520, 432, 1.15, (120, 70, 130), (220, 190, 120), (200, 150, 110))),
               (230, lambda: torch(s, 548, 230, t, 1.2)), (231, lambda: torch(s, 772, 230, t, 1.2))]
    for _, f in sorted(things, key=lambda a: a[0]): f()
    # brillo de objeto (estilo DS3)
    g = pygame.Surface((60, 60))
    for r in range(28, 0, -2): v = (28 - r) / 28; c = int(140 * v * v); pygame.draw.circle(g, (c, c, c), (30, 30), r)
    s.blit(g, (330 - 30, 560 - 30), special_flags=pygame.BLEND_RGB_ADD)
    pygame.draw.circle(s, (255, 255, 255), (330, 560), 4)
    label(s, 'B) Vista 3/4 (estilo Zelda: A Link to the Past, Hyper Light Drifter, Eastward)',
          'Se ve el suelo desde arriba pero los personajes y edificios de frente: fachadas, puertas, caras y armaduras visibles.')
    return s

# ---------------------------------------------------------------- isométrica
TW, TH = 64, 32
def iso(gx, gy, gz=0, ox=640, oy=150):
    return ox + (gx - gy) * TW / 2, oy + (gx + gy) * TH / 2 - gz

def view_iso():
    s = pygame.Surface((W, H)); s.fill((22, 26, 30)); rnd = random.Random(5)
    N = 22
    path = {(x, y) for x in range(N) for y in range(N) if abs(y - (x * 0.55 + 4)) < 1.3 or (8 <= x <= 9 and y > 6)}
    for gy in range(-4, N):
        for gx in range(-4, N):
            a, b, c, d = iso(gx, gy), iso(gx + 1, gy), iso(gx + 1, gy + 1), iso(gx, gy + 1)
            col = (150, 125, 85) if (gx, gy) in path else sh((72, 128, 60), 0.92 + rnd.random() * 0.14)
            pygame.draw.polygon(s, col, [a, b, c, d])
            if (gx, gy) not in path:
                for _ in range(5):
                    u, v = rnd.random(), rnd.random()
                    px = a[0] + (b[0] - a[0]) * u + (d[0] - a[0]) * v; py = a[1] + (b[1] - a[1]) * u + (d[1] - a[1]) * v
                    pygame.draw.line(s, sh(col, 0.8), (px, py), (px, py - 3), 1)
    def box(x0, y0, w, d, h, top, left, right, roof=None, roofh=0):
        A, B, C, D = iso(x0, y0), iso(x0 + w, y0), iso(x0 + w, y0 + d), iso(x0, y0 + d)
        up = lambda p, z: (p[0], p[1] - z)
        pygame.draw.polygon(s, left, [D, C, up(C, h), up(D, h)])
        pygame.draw.polygon(s, right, [C, B, up(B, h), up(C, h)])
        if roof:
            m1, m2 = iso(x0, y0 + d / 2), iso(x0 + w, y0 + d / 2)
            r1, r2 = up(m1, h + roofh), up(m2, h + roofh)
            pygame.draw.polygon(s, sh(roof, 0.8), [up(A, h), up(B, h), r2, r1])
            pygame.draw.polygon(s, roof, [up(D, h), up(C, h), r2, r1])
            pygame.draw.polygon(s, sh(roof, 0.6), [up(C, h), up(B, h), r2])
        else:
            pygame.draw.polygon(s, top, [up(A, h), up(B, h), up(C, h), up(D, h)])
        return A, B, C, D
    things = []
    # muralla al fondo
    def wall():
        for gx in range(-4, N):
            if 7 <= gx <= 10: continue
            box(gx, -3, 1, 1, 80, (150, 148, 142), (110, 108, 104), (90, 88, 85))
            if gx % 2 == 0: box(gx + 0.15, -2.85, 0.4, 0.7, 98, (150, 148, 142), (110, 108, 104), (90, 88, 85))
        box(7, -4, 4, 2, 150, (150, 148, 142), (118, 115, 110), (95, 92, 88))
        p = iso(8.2, -2); pygame.draw.rect(s, (40, 28, 20), (p[0] - 6, p[1] - 64, 52, 56), border_top_left_radius=26, border_top_right_radius=26)
    things.append((-5, wall))
    def house():
        A, B, C, D = box(1, 6, 5, 3.5, 70, None, (215, 200, 170), (190, 175, 145), (150, 60, 45), 60)
        p = iso(3.2, 9.5); pygame.draw.rect(s, (70, 45, 30), (p[0] - 14, p[1] - 44, 26, 40), border_top_left_radius=12, border_top_right_radius=12)
        for gx in (1.8, 4.6):
            p = iso(gx, 9.5); pygame.draw.rect(s, (255, 210, 120), (p[0] - 8, p[1] - 52, 18, 18)); pygame.draw.rect(s, (90, 60, 35), (p[0] - 8, p[1] - 52, 18, 18), 2)
    things.append((9.5, house))
    for gx, gy, k, col in ((14, 4, 1.2, (50, 120, 50)), (16, 9, 1.4, (45, 110, 50)), (3, 14, 1.3, (60, 135, 55)), (17, 15, 1.1, (50, 120, 50)), (0, 3, 1.0, (55, 125, 50))):
        things.append((gx + gy, lambda gx=gx, gy=gy, k=k, col=col: tree(s, *iso(gx + .5, gy + .5), k, col)))
    for gx, gy, f in ((9.5, 9.5, lambda p: knight(s, *p, 1.1)), (12, 11, lambda p: skeleton(s, *p, 1.05)), (13, 9.5, lambda p: skeleton(s, *p, 1.05)),
                      (6.5, 10.5, lambda p: villager(s, *p, 1.0)), (6.2, 11.6, lambda p: villager(s, *p, 0.95, (120, 70, 130), (220, 190, 120), (200, 150, 110))),
                      (7, -1, lambda p: torch(s, *p, 1, 1.1)), (11, -1, lambda p: torch(s, *p, 1, 1.1))):
        things.append((gx + gy, lambda gx=gx, gy=gy, f=f: f(iso(gx, gy))))
    for _, f in sorted(things, key=lambda a: a[0]): f()
    label(s, 'C) Vista isométrica (estilo Diablo, Hades, Baldur\'s Gate)',
          'Rombos en diagonal: los edificios se ven como cajas con volumen. Lo que más impresiona, pero todo el mundo hay que rehacerlo.')
    return s

pygame.image.save(view_34(), os.path.join(OUT, 'B_vista_34.png'))
pygame.image.save(view_iso(), os.path.join(OUT, 'C_vista_isometrica.png'))
print('ok')
