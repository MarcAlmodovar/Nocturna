# -*- coding: utf-8 -*-
"""Modo historia (H4a): el prólogo en el cliente (mixin de GameClient). Los datos están en prologo.py.

La introducción (lo que pasó hace mil años y por qué estás en Espigal), los diálogos, las pistas del tutorial, el
objetivo con su marca, la noche y las casas ardiendo, Bertrán, Marta, Nela, los que esperan de rodillas en la plaza,
la figura al otro lado del torrente, la caída al agua y el despertar en Limhaven.
"""
import math
import random
import pygame
import gfx34
import prologo as PR
from data import TILE

W, H = 1280, 720
PY = gfx34.PROJ_Y
GOLD = (240, 210, 140)


def _hair(col, kerchief=None, braids=False):
    def fn(s, x, hy, dx, dy, back, ex, hr, k, C):
        if back:
            pygame.draw.circle(s, C(col), (x, hy - 0.5 * k), hr)
        else:
            pygame.draw.ellipse(s, C(col), (x - hr, hy - hr - 1 * k, hr * 2, hr * 1.1))
        if braids:
            for sd in (-1, 1):
                bx = x + sd * hr * 0.9
                pygame.draw.line(s, C(col), (bx, hy), (bx + sd * 1 * k, hy + 8 * k), max(2, int(2.4 * k)))
                pygame.draw.circle(s, C((170, 60, 50)), (bx + sd * 1 * k, hy + 8 * k), max(1, int(1.4 * k)))
        if kerchief:
            pygame.draw.ellipse(s, C(kerchief), (x - hr - 1 * k, hy - hr - 2 * k, hr * 2 + 2 * k, hr * 1.0))
            pygame.draw.polygon(s, C(kerchief), [(x - dx * hr * 0.6, hy - hr * 0.2), (x - dx * hr * 1.4, hy + 4 * k), (x - dx * hr * 0.4, hy + 2 * k)])
    return fn


STYLES = {
    # el capitán Bertrán: armadura gris de la Guardia, capa gris y cresta de capitán
    'bertran': dict(helm='yelmo', skin=(214, 176, 150), bw=1.08, shw=1.12, armc=(120, 122, 132), handc=(90, 90, 100), legc=(80, 82, 92),
                    bootc=(50, 50, 56), cape=(96, 98, 108), pauldron=True, sash=(150, 40, 40)),
    'guardia': dict(helm='yelmo', skin=(214, 176, 150), armc=(110, 112, 122), handc=(80, 80, 90), legc=(78, 80, 88), bootc=(50, 50, 56),
                    cape=(88, 90, 100)),
    'marta': dict(skin=(222, 180, 148), bw=0.95, shw=0.92, armw=0.9, armc=(150, 120, 90), handc=(222, 180, 148), legc=(120, 88, 70),
                  bootc=(70, 52, 40), robe=True, sash=(200, 190, 160), hair_fn=_hair((96, 64, 40), kerchief=(190, 70, 60))),
    'nela': dict(skin=(230, 190, 160), bw=0.9, shw=0.85, armw=0.85, armc=(190, 170, 120), handc=(230, 190, 160), legc=(150, 120, 80),
                 bootc=(80, 60, 44), robe=True, hair_fn=_hair((214, 170, 90), braids=True)),
    'aldeano': dict(skin=(210, 170, 140), armc=(120, 100, 76), handc=(210, 170, 140), legc=(90, 76, 60), bootc=(60, 48, 38), robe=True,
                    crouch=7.0),
    'aldren': dict(helm='capucha', head=(52, 54, 62), skin=(200, 160, 130), bw=1.1, shw=1.1, armc=(60, 62, 70), handc=(50, 50, 56),
                   legc=(50, 52, 58), bootc=(36, 34, 36), cape=(46, 48, 56), robe=True),
}


class PrologoUI:
    def pr_ui_init(self):
        self.pr_intro = None        # {'t', 'pg', 'pages'}: la introducción
        self.pr_sent_go = False
        self.pr_dlg = []            # [quién, texto, tiempo]
        self.pr_done_h = set()      # pistas ya vistas
        self.pr_hint = None         # [clave, tiempo]
        self.pr_moved = 0.0
        self.pr_last = None         # (x, y) para medir lo que andas
        self.pr_clicks = 0
        self.pr_fall = None         # caída al torrente: {'t'}
        self.pr_wake = None         # título del despertar
        self.pr_st = None

    def pr(self):
        return self.me.get('pro') if self.story else None

    def pr_stage(self):
        p = self.pr()
        return p['s'] if p else 'hecho'

    def pr_name(self):
        return ((self.me.get('pc') or {}).get('n') or self.name or '').strip() or 'Gris'

    # ================================================================ sucesos
    def pr_event(self, ev):
        k = ev[1]
        if k == 'dlg':
            # lo que quedaba de la conversación anterior se acorta: manda lo nuevo
            if self.pr_dlg:
                self.pr_dlg = self.pr_dlg[:1]
                self.pr_dlg[0][2] = min(self.pr_dlg[0][2], 1.2)
            for who, text in PR.DLG.get(ev[2], []):
                text = text.format(n=self.pr_name())
                self.pr_dlg.append([who, text, 2.6 + len(text) * 0.05])
        elif k == 'jump':
            self.pr_fall = {'t': 0.0}
            self.sfx.play('roll', 1.0)
        elif k == 'st':
            if ev[2] == 'huida':
                self.sfx.play('bell', 0.9)
                self.shake = max(self.shake, 4)
            elif ev[2] == 'traicion':
                self.sfx.play('bell', 0.5)
        return True

    def pr_key(self, ev):
        """Para las pistas: qué ha hecho ya el jugador."""
        if not self.story or self.pr_stage() == 'hecho':
            return
        if ev.type == pygame.KEYDOWN:
            m = {pygame.K_SPACE: 'rodar', pygame.K_TAB: 'inv', pygame.K_c: 'arte', pygame.K_x: 'hechizo', pygame.K_f: 'frasco',
                 pygame.K_e: 'hablar', pygame.K_1: 'cambiar', pygame.K_2: 'cambiar', pygame.K_3: 'cambiar', pygame.K_m: 'mapa'}
            h = m.get(ev.key)
            if h:
                self.pr_done_h.add(h)
                if h == 'hablar':
                    self.pr_done_h.add('niebla')
            if ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and self.pr_dlg:
                self.pr_dlg.pop(0)
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button in (1, 3):
            self.pr_clicks += 1
            if self.pr_clicks >= 3:
                self.pr_done_h.add('atacar')

    # ================================================================ cada fotograma
    def pr_update(self, dt):
        if not self.story:
            return
        st = self.pr_stage()
        if st != self.pr_st:
            self.pr_st = st
            if st == 'intro' and self.pr_intro is None and not self.pr_sent_go:
                self.pr_open_intro()
        if self.pr_intro:
            it = self.pr_intro
            it['t'] += dt
            if it['t'] > it['pages'][it['pg']][2]:
                self.pr_intro_next()
        if self.pr_dlg and not self.pr_intro:
            self.pr_dlg[0][2] -= dt
            if self.pr_dlg[0][2] <= 0:
                self.pr_dlg.pop(0)
        if self.pr_fall:
            self.pr_fall['t'] += dt
            if self.pr_fall['t'] > 1.3 + 2.4 * len(PR.FALL):
                self.pr_fall = None
                self.pr_wake = {'t': 0.0}
        if self.pr_wake:
            self.pr_wake['t'] += dt
            if self.pr_wake['t'] > 6.0:
                self.pr_wake = None
        # pistas
        if self.pr_last:
            self.pr_moved += math.hypot(self.px - self.pr_last[0], self.py - self.pr_last[1]) if not self.me.get('dead') else 0
        self.pr_last = (self.px, self.py)
        if self.pr_moved > 220:
            self.pr_done_h.add('mover')
        if self.pr_hint:
            self.pr_hint[1] += dt
            key = self.pr_hint[0]
            if key in self.pr_done_h or self.pr_hint[1] > (9 if key in ('aguante', 'runas', 'mapa') else 16) or not self.pr_hint_ok(key, st):
                self.pr_done_h.add(key) if self.pr_hint[1] > 2 or key in self.pr_done_h else None
                self.pr_hint = None
        if self.pr_hint is None and st != 'hecho' and not self.pr_intro and not self.pr_fall:
            for key, sts, _ in PR.HINTS:
                if key not in self.pr_done_h and st in sts and self.pr_hint_ok(key, st):
                    self.pr_hint = [key, 0.0]
                    break

    def pr_hint_ok(self, key, st):
        me = self.me
        if key == 'hechizo':
            return bool(me.get('sps'))
        if key == 'frasco':
            return me.get('hp', 1) < me.get('mhp', 1) * 0.65 and me.get('fl', 0) > 0
        if key == 'niebla':
            return bool(self.jf_prompt(self.px, self.py))
        if key == 'hablar':
            return math.hypot(self.px - PR.P('bertran')[0], self.py - PR.P('bertran')[1]) < 260
        return True

    # ================================================================ introducción
    def pr_open_intro(self):
        self.cine = None
        pages = [(t, 'sub', 4.2) for t in PR.INTRO]
        o = (self.me.get('pc') or {}).get('o', 'caballero')
        pages.append((PR.ORIGIN_INTRO.get(o, PR.ORIGIN_INTRO['caballero']), 'sub', 5.5))
        pages.append((PR.TITLE[0], 'title', 4.0))
        self.pr_intro = {'t': 0.0, 'pg': 0, 'pages': pages}
        self.sfx.play('bell', 0.4)

    def pr_intro_next(self, skip=False):
        it = self.pr_intro
        if skip or it['pg'] >= len(it['pages']) - 1:
            self.pr_intro = None
            if not self.pr_sent_go:
                self.pr_sent_go = True
                self.pending_ev.append(['pro', 'go'])
            return
        it['pg'] += 1
        it['t'] = 0.0

    def pr_intro_event(self, ev):
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                self.pr_intro_next(skip=True)
            elif ev.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER, pygame.K_e):
                self.pr_intro_next()
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            self.pr_intro_next()
            self.lmb = False

    def pr_blocking(self):
        return bool(self.pr_intro) or bool(self.pr_fall and self.pr_fall['t'] > 0.6)

    def pr_draw_intro(self, s):
        from client import wrap
        it = self.pr_intro
        F = self.F
        s.fill((6, 5, 10))
        txt, key, dur = it['pages'][it['pg']]
        a = min(1.0, it['t'] / 0.8, max(0.0, (dur - it['t']) / 0.6) if it['pg'] < len(it['pages']) - 1 else 1.0)
        # brasas que suben
        rr = random.Random(int(self.t * 8))
        for i in range(26):
            x = (i * 97 + self.t * 14 * (1 + i % 3)) % W
            y = H - ((self.t * 30 * (1 + i % 4) + i * 53) % (H + 40))
            c = 90 + int(60 * math.sin(self.t * 3 + i))
            pygame.draw.circle(s, (c, int(c * 0.45), 20), (x, y), 1 + i % 2)
        if key == 'title':
            F.blit(s, 'banner', txt, W / 2, H / 2 - 30, (240, 220, 170), 'c', alpha=255 * a)
            pygame.draw.line(s, (int(200 * a), int(170 * a), int(110 * a)), (W / 2 - 220 * a, H / 2 + 12), (W / 2 + 220 * a, H / 2 + 12), 1)
            F.blit(s, 'sub', PR.TITLE[1], W / 2, H / 2 + 44, (220, 205, 190), 'c', alpha=255 * a)
        else:
            lines = wrap(txt, F.f['sub'], 760)
            y0 = H / 2 - len(lines) * 17
            for j, ln in enumerate(lines):
                F.blit(s, 'sub', ln, W / 2, y0 + j * 34, (225, 215, 205), 'c', alpha=255 * a)
        F.blit(s, 'tiny', '[Enter] seguir   ·   [Esc] saltar la introducción', W / 2, H - 30, (130, 120, 115), 'c')

    # ================================================================ la noche en Espigal
    def pr_ambient(self):
        if self.story and self.pr_stage() in PR.NIGHT:
            return (60, 62, 112)
        return None

    def pr_items(self, ox, oy):
        """Personajes y cosas del guion (se ordenan por altura con todo lo demás)."""
        if not self.story:
            return []
        st = self.pr_stage()
        out = []

        def vis(x, y, m=160):
            return -m < x - ox < W + m and -m < y - oy < H + m

        def add(y, fn):
            out.append((y, 4, fn))

        for (tx, ty) in self.pr_wheat():
            if vis(tx, ty, 40):
                add(ty - 9000, (lambda s, ox_, oy_, li, gl, tx=tx, ty=ty: self.pr_draw_wheat(s, tx - ox_, ty - oy_, tx)))
        wx, wy = PR.P('well')
        if vis(wx, wy):
            add(wy + 40, lambda s, ox_, oy_, li, gl: self.pr_draw_well(s, wx - ox_, wy - oy_))
        if st in PR.NIGHT:
            sx0 = PR.site('espigal')
            for (fx, fy, fw) in PR.FIRES:
                x0, y0 = (sx0['sx'] + fx) * TILE, (sx0['sy'] + fy) * TILE
                if vis(x0 + fw * 16, y0):
                    add(y0 + 34, (lambda s, ox_, oy_, li, gl, x0=x0, y0=y0, fw=fw: self.pr_draw_fire(s, x0, y0, fw, ox_, oy_, li, gl)))
        if st in ('intro', 'orden', 'casas', 'familia'):
            bx, by = PR.P('bertran')
            if vis(bx, by):
                face = math.atan2(self.py - by, self.px - bx) if math.hypot(self.px - bx, self.py - by) < 300 else math.pi / 2
                add(by, lambda s, ox_, oy_, li, gl: self.pr_person(s, 'bertran', bx - ox_, by - oy_, face, 'espada', 1.05))
                for i, sd in enumerate((-1, 1)):
                    gx, gy = bx + sd * 46, by - 18
                    add(gy, (lambda s, ox_, oy_, li, gl, gx=gx, gy=gy: self.pr_person(s, 'guardia', gx - ox_, gy - oy_, math.pi / 2, 'lanza')))
        # Marta y Nela
        fam = None
        if st in ('familia', 'traicion'):
            fam = PR.P('house')
        elif self.pr() and self.pr().get('f'):
            fam = self.pr()['f']
        if fam and st in ('familia', 'traicion', 'camino', 'plaza', 'huida', 'salto'):
            fx, fy = fam
            if vis(fx, fy):
                face = math.atan2(self.py - fy, self.px - fx)
                scared = st in ('familia', 'traicion')
                add(fy, lambda s, ox_, oy_, li, gl: self.pr_person(s, 'marta', fx - ox_, fy - oy_, face, None, 1.0, crouch=5 if scared else 0))
                add(fy + 6, lambda s, ox_, oy_, li, gl: self.pr_person(s, 'nela', fx + 16 - ox_, fy + 6 - oy_, face, None, 0.68,
                                                                         crouch=3 if scared else 0))
        # los que esperan de rodillas en la plaza mientras vive Ulric
        ja = {k: state for k, state, _ in (self.me.get('ja') or [])}
        if st in ('intro', 'orden', 'casas', 'familia', 'traicion', 'camino', 'plaza') and ja.get('cosecha', 0) != 2:
            px_, py_ = PR.P('plaza')
            for i in range(6):
                a = math.pi * (0.18 + 0.64 * i / 5)
                vx, vy = px_ + math.cos(a) * 230, py_ + math.sin(a) * 230 * 0.75 + 60
                if vis(vx, vy):
                    add(vy, (lambda s, ox_, oy_, li, gl, vx=vx, vy=vy, i=i: self.pr_person(
                        s, 'aldeano', vx - ox_, vy - oy_, -math.pi / 2, None, 0.95 if i % 3 else 0.7, tint=i)))
        # la figura al otro lado del torrente
        if st in ('huida', 'salto'):
            ax, ay = PR.P('aldren')
            if vis(ax, ay):
                add(ay, lambda s, ox_, oy_, li, gl: (li.append((ax, ay - 20, 120, (150, 170, 220))),
                                                     self.pr_person(s, 'aldren', ax - ox_, ay - oy_, -math.pi / 2, None, 1.05)))
        # huellas que se alejan de la hoguera del Recodo
        if st in ('despertar', 'hecho'):
            kx, ky = PR.P('wake')
            if vis(kx, ky, 400):
                add(ky - 9999, lambda s, ox_, oy_, li, gl: self.pr_draw_steps(s, kx - ox_, ky - oy_))
        return out

    def pr_person(self, s, who, x, y, face, wpn, scale=1.0, crouch=0, tint=0):
        st = STYLES[who]
        if crouch or tint:
            st = dict(st)
            if crouch:
                st['crouch'] = crouch
            if tint:
                c = [(120, 100, 76), (96, 90, 110), (130, 110, 70), (90, 100, 80), (140, 96, 80), (110, 84, 70)][tint % 6]
                st['armc'] = c
                st['hair_fn'] = _hair([(60, 40, 30), (150, 120, 80), (90, 70, 50), (40, 34, 30)][tint % 4])
        col = st.get('armc', (120, 110, 100))
        gfx34.draw_humanoid(s, x, y, face, col, st.get('legc'), '_' + who, self.t, scale, wpn, face + 0.6 if wpn else None, False, False,
                            None, styles={'_' + who: st})
        d = math.hypot(self.px - (x + self.ox), self.py - (y + self.oy))
        if who in ('bertran', 'marta', 'nela') and d < 230 and who != 'nela':
            self.F.blit(s, 'tiny', PR.NAMES[who], x, y - 66 * scale, (230, 215, 190), 'tc')

    def pr_draw_well(self, s, x, y):
        """El pozo de Espigal (sus cuatro casillas son de agua honda): brocal de piedra, torno y cubo."""
        r = pygame.Rect(x - 18, y - 18, 68, 68)
        pygame.draw.rect(s, (70, 66, 62), r.inflate(10, 10), border_radius=10)
        pygame.draw.rect(s, (120, 114, 104), r.inflate(10, 10), 4, border_radius=10)
        pygame.draw.rect(s, (24, 36, 54), r.inflate(-8, -8), border_radius=6)
        g = 0.5 + 0.5 * math.sin(self.t * 1.5)
        pygame.draw.ellipse(s, (60, int(110 + 40 * g), 140), r.inflate(-30, -38).move(0, 4), 1)
        for sx in (r.x - 2, r.right + 2):
            pygame.draw.line(s, (90, 66, 44), (sx, r.centery + 6), (sx, r.y - 22), 4)
        pygame.draw.line(s, (110, 80, 52), (r.x - 4, r.y - 20), (r.right + 4, r.y - 20), 4)
        pygame.draw.line(s, (150, 140, 120), (r.centerx, r.y - 18), (r.centerx, r.centery - 6), 1)
        pygame.draw.rect(s, (100, 74, 50), (r.centerx - 5, r.centery - 8, 10, 8))

    def pr_draw_fire(self, s, x0, y0, fw, ox, oy, lights, glows):
        """Una casa ardiendo: llamas por el tejado, humo y brasas."""
        rr = random.Random(int(x0 * 7 + y0))
        n = max(3, fw - 2)
        for i in range(n):
            fx = x0 + (i + 0.5) / n * fw * TILE + rr.uniform(-8, 8)
            fy = y0 + rr.uniform(-6, 10)
            sx, sy = fx - ox, fy - oy - 26
            h = 38 + 14 * math.sin(self.t * 7 + i * 1.7 + x0) + rr.uniform(0, 16)
            w_ = 13 + rr.uniform(0, 6)
            sw = math.sin(self.t * 5 + i) * 3
            pygame.draw.polygon(s, (200, 60, 20), [(sx - w_, sy), (sx + w_, sy), (sx + sw, sy - h)])
            pygame.draw.polygon(s, (255, 150, 40), [(sx - w_ * 0.6, sy), (sx + w_ * 0.6, sy), (sx + sw * 1.3, sy - h * 0.7)])
            pygame.draw.polygon(s, (255, 230, 140), [(sx - w_ * 0.25, sy), (sx + w_ * 0.25, sy), (sx + sw, sy - h * 0.35)])
            if i % 2 == 0:
                lights.append((fx, fy - 20, 170, (255, 140, 60)))
            if self.rng.random() < 0.025:
                g_ = self.rng.randint(80, 105)
                self.parts.add(fx + self.rng.uniform(-10, 10), fy - 60, self.rng.uniform(-10, 10), -self.rng.uniform(40, 70), 1.6, 6,
                               (g_, g_ - 4, g_ + 4), 0)
            if self.rng.random() < 0.08:
                self.parts.add(fx, fy - 40, self.rng.uniform(-30, 30), -self.rng.uniform(40, 110), 1.0, 2, (255, 190, 80), 1)
        glows.append((x0 + fw * 16, y0 - 20, 60, (180, 70, 20)))

    def pr_wheat(self):
        if not hasattr(self, '_pr_wheat'):
            import planos
            st = PR.site('espigal')
            self._pr_wheat = [((st['sx'] + x) * TILE + 16, (st['sy'] + y) * TILE + 16) for x, y in planos.find(st['plan'], 'y')]
        return self._pr_wheat

    def pr_draw_wheat(self, s, x, y, seed):
        """Una casilla de trigo maduro: tallos dorados que se mecen."""
        for i in range(5):
            rx = ((seed * 7 + i * 13) % 26) - 13
            ry = ((seed * 3 + i * 11) % 20) - 10
            sw = math.sin(self.t * 1.6 + seed * 0.01 + i) * 2.5
            bx, by = x + rx, y + ry + 8
            tx, ty = bx + sw, by - 15
            pygame.draw.line(s, (150, 124, 52), (bx, by), (tx, ty), 1)
            pygame.draw.ellipse(s, (214, 178, 84), (tx - 2, ty - 5, 4, 7))

    def pr_draw_steps(self, s, x, y):
        """Huellas de botas que se alejan hacia el norte (quien te sacó del agua)."""
        for i in range(14):
            sd = 1 if i % 2 else -1
            px_, py_ = x + 30 + sd * 5 + i * 3, y - 30 - i * 26
            pygame.draw.ellipse(s, (60, 70, 44), (px_ - 3, py_ - 5, 6, 10))

    # ================================================================ objetivo, pistas y diálogos (HUD)
    def pr_prompt(self, x, y):
        st = self.pr_stage()
        if st == 'hecho':
            return ''

        def near(k, r=95):
            px_, py_ = PR.P(k)
            return (px_ - x) ** 2 + (py_ - y) ** 2 < r * r

        if st == 'orden' and near('bertran'):
            return '[E] Hablar con el capitán Bertrán'
        if st == 'familia' and near('house'):
            return '[E] Bajar el arma'
        if st == 'salto' and near('ledge'):
            return '[E] Saltar al torrente'
        return ''

    def pr_draw_hud(self, s, ox, oy):
        p = self.pr()
        if not p or self.pr_intro:
            return
        F = self.F
        st = p['s']
        goal = PR.GOALS.get(st)
        fight = st == 'plaza' and any(k == 'cosecha' and state == 1 for k, state, _ in (self.me.get('ja') or []))
        if fight:
            goal = 'Derrota a Ulric, el Cosechador'
        if goal and not self.pr_fall:
            tw = F.f['ui'].size(goal)[0] + 46
            bg = pygame.Surface((tw, 30), pygame.SRCALPHA)
            bg.fill((0, 0, 0, 130))
            s.blit(bg, (W / 2 - tw / 2, 10))
            pygame.draw.polygon(s, GOLD, [(W / 2 - tw / 2 + 14, 25), (W / 2 - tw / 2 + 20, 19), (W / 2 - tw / 2 + 26, 25), (W / 2 - tw / 2 + 20, 31)])
            F.blit(s, 'ui', goal, W / 2 + 12, 25, (240, 230, 205), 'c')
        g = p.get('g')
        if g and not self.pr_fall and not fight:
            sx, sy = g[0] - ox, g[1] - oy - 70
            b = 4 * math.sin(self.t * 3)
            if 30 < sx < W - 30 and 60 < sy < H - 60:
                pygame.draw.polygon(s, (60, 40, 10), [(sx, sy + b + 10), (sx - 8, sy + b), (sx, sy + b - 10), (sx + 8, sy + b)])
                pygame.draw.polygon(s, GOLD, [(sx, sy + b + 8), (sx - 6, sy + b), (sx, sy + b - 8), (sx + 6, sy + b)])
            else:
                a = math.atan2(sy - H / 2, sx - W / 2)
                ex = W / 2 + math.cos(a) * (W / 2 - 50)
                ey = H / 2 + math.sin(a) * (H / 2 - 60)
                ex, ey = max(40, min(W - 40, ex)), max(60, min(H - 120, ey))
                ca, sa = math.cos(a), math.sin(a)
                pts = [(ex + ca * 14, ey + sa * 14), (ex - ca * 8 - sa * 9, ey - sa * 8 + ca * 9), (ex - ca * 8 + sa * 9, ey - sa * 8 - ca * 9)]
                pygame.draw.polygon(s, (40, 30, 10), [(px_ + 1, py_ + 2) for px_, py_ in pts])
                pygame.draw.polygon(s, GOLD, pts)
        # pista del tutorial
        if self.pr_hint and not self.pr_dlg and not self.pr_fall:
            txt = next(t for k, _, t in PR.HINTS if k == self.pr_hint[0])
            a = min(1.0, self.pr_hint[1] * 3)
            tw = F.f['ui'].size(txt)[0] + 40
            bg = pygame.Surface((tw, 38), pygame.SRCALPHA)
            bg.fill((10, 8, 14, int(190 * a)))
            r = pygame.Rect(W / 2 - tw / 2, H - 170, tw, 38)
            s.blit(bg, r)
            pygame.draw.rect(s, (150, 130, 90), r, 1, border_radius=3)
            self.pr_keys_text(s, txt, r.centerx, r.centery, a)
        # diálogo
        if self.pr_dlg and not self.pr_fall:
            from client import wrap
            who, text, _ = self.pr_dlg[0]
            lines = wrap(text, F.f['ui'], 700)
            h_ = 30 + 24 * len(lines) + (22 if PR.NAMES.get(who) else 0)
            r = pygame.Rect(W / 2 - 380, H - 200 - h_, 760, h_)
            bg = pygame.Surface(r.size, pygame.SRCALPHA)
            bg.fill((8, 6, 12, 205))
            s.blit(bg, r)
            pygame.draw.rect(s, (120, 100, 70), r, 1, border_radius=4)
            yy = r.y + 12
            if PR.NAMES.get(who):
                F.blit(s, 'small', PR.NAMES[who], r.x + 20, yy, GOLD)
                yy += 22
            for ln in lines:
                F.blit(s, 'ui', ln, r.x + 20, yy, (235, 228, 214) if who != 'voz' else (200, 205, 220))
                yy += 24
            if len(self.pr_dlg) > 1:
                F.blit(s, 'tiny', '[Enter] ▶', r.right - 12, r.bottom - 16, (150, 140, 120), 'tr')

    def pr_keys_text(self, s, txt, cx, cy, a=1.0):
        """Texto con las teclas entre corchetes dibujadas como teclas."""
        F = self.F
        parts = []
        i = 0
        while i < len(txt):
            j = txt.find('[', i)
            if j < 0:
                parts.append((txt[i:], False))
                break
            if j > i:
                parts.append((txt[i:j], False))
            k = txt.find(']', j)
            parts.append((txt[j + 1:k], True))
            i = k + 1
        tw = sum(F.f['ui'].size(t)[0] + (14 if key else 0) for t, key in parts)
        x = cx - tw / 2
        for t, key in parts:
            w_ = F.f['ui'].size(t)[0]
            if key:
                kr = pygame.Rect(x, cy - 12, w_ + 10, 24)
                pygame.draw.rect(s, (50, 44, 36), kr, border_radius=4)
                pygame.draw.rect(s, (210, 190, 140), kr, 1, border_radius=4)
                F.blit(s, 'ui', t, kr.centerx, kr.centery, (255, 240, 200), 'c', alpha=255 * a)
                x += w_ + 14
            else:
                F.blit(s, 'ui', t, x, cy, (230, 222, 205), 'ml', alpha=255 * a)
                x += w_

    # ================================================================ caída y despertar
    def pr_draw_cine(self, s):
        F = self.F
        if self.pr_fall:
            t = self.pr_fall['t']
            if t < 1.3:
                a = min(1.0, t / 1.1)
                dim = pygame.Surface((W, H), pygame.SRCALPHA)
                dim.fill((6, 14, 30, int(255 * a)))
                s.blit(dim, (0, 0))
                if 0.5 < t < 1.2:
                    for i in range(30):
                        rx = W / 2 + math.sin(i * 7.3) * 220 * (t - 0.4)
                        ry = H / 2 + 40 - abs(math.cos(i * 3.1)) * 260 * (t - 0.4) + 300 * (t - 0.4) ** 2
                        pygame.draw.circle(s, (150, 190, 230), (rx, ry), 3)
            else:
                s.fill((4, 10, 22))
                tt = t - 1.3
                i = min(len(PR.FALL) - 1, int(tt / 2.4))
                lt = tt - i * 2.4
                a = min(1.0, lt / 0.6, (2.4 - lt) / 0.5)
                for j in range(40):
                    y = (j * 37 + self.t * 60) % H
                    pygame.draw.line(s, (20, 40, 70), (0, y), (W, y + 18 * math.sin(self.t + j)), 1)
                F.blit(s, 'sub', PR.FALL[i], W / 2, H / 2, (200, 215, 235), 'c', alpha=255 * max(0.0, a))
        elif self.pr_wake:
            t = self.pr_wake['t']
            fade = max(0.0, 1 - t / 1.6)
            if fade > 0:
                dim = pygame.Surface((W, H), pygame.SRCALPHA)
                dim.fill((4, 10, 22, int(255 * fade)))
                s.blit(dim, (0, 0))
            a = min(1.0, max(0.0, (t - 0.8) / 0.8), max(0.0, (6.0 - t) / 0.8))
            if a > 0:
                bar = pygame.Surface((W, 130), pygame.SRCALPHA)
                bar.fill((0, 0, 0, int(150 * a)))
                s.blit(bar, (0, H * 0.3 - 65))
                F.blit(s, 'banner', PR.WAKE_TITLE[0], W / 2, H * 0.3 - 12, (240, 220, 170), 'c', alpha=255 * a)
                pygame.draw.line(s, (int(200 * a), int(170 * a), int(110 * a)), (W / 2 - 300 * a, H * 0.3 + 30), (W / 2 + 300 * a, H * 0.3 + 30), 1)
                F.blit(s, 'sub', PR.WAKE_TITLE[1], W / 2, H * 0.3 + 46, (220, 210, 200), 'c', alpha=255 * a)
