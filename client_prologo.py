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
    'tobias': dict(skin=(226, 186, 156), bw=0.95, armc=(112, 114, 124), handc=(226, 186, 156), legc=(80, 82, 92), bootc=(56, 52, 50),
                   cape=(92, 94, 104), hair_fn=_hair((190, 120, 60))),
    'brask': dict(skin=(196, 150, 120), bw=1.12, shw=1.14, armw=1.1, armc=(104, 106, 116), handc=(80, 70, 64), legc=(78, 80, 88),
                  bootc=(50, 48, 50), pauldron=True, sash=(120, 30, 30), hair_fn=_hair((150, 146, 140))),
    'soldado': dict(helm='yelmo', skin=(214, 176, 150), armc=(110, 112, 122), handc=(80, 80, 90), legc=(78, 80, 88), bootc=(50, 50, 56)),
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
        self.pr_st_t = 0.0          # tiempo desde que empezó la etapa
        self.pr_fade = None         # fundido a negro con texto (la marcha): {'t', 'lines'}
        self.pr_fin = None          # aparecer desde negro con el nombre del lugar: {'t', 'title', 'sub'}
        self.pr_cam = None          # cinemática: la cámara va a un punto, con bandas negras: {'x', 'y', 't', 'dur'}
        self.pr_scene = None        # la escena de Marta y Nela (medio cinemática): {'t', 'beats'}
        self.pr_okt = 0.0
        self.tr = None              # transición (viaje a una gracia, reaparición)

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
            self.pr_fall = {'t': 0.0, 'splash': False}
            self.sfx.play('roll', 1.0)
        elif k == 'fade':
            self.pr_fade = {'t': 0.0, 'lines': PR.MARCH}
        elif k == 'cam':
            self.pr_cam = {'x': ev[2], 'y': ev[3], 't': 0.0, 'dur': ev[4]}
        elif k == 'ok':
            self.pr_okt = 1.4
            self.sfx.play('pick', 0.7)
        elif k == 'st':
            if ev[2] == 'cuartel':
                self.pr_fin = {'t': 0.0, 'title': PR.WAKE_CUARTEL[0], 'sub': PR.WAKE_CUARTEL[1]}
            elif ev[2] == 'huida':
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
        self.tr_update(dt)
        st = self.pr_stage()
        self.pr_st_t += dt
        self.pr_okt = max(0.0, self.pr_okt - dt)
        if st != self.pr_st:
            self.pr_st = st
            self.pr_st_t = 0.0
            self.pr_scene = self.pr_scene_new() if st == 'familia' else None
            if st == 'intro' and self.pr_intro is None and not self.pr_sent_go:
                self.pr_open_intro()
        if self.pr_scene:
            self.pr_scene['t'] += dt
        self.cs_reveal = PR.P('house') if st == 'familia' else None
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
            if not self.pr_fall.get('splash') and self.pr_fall['t'] > 0.9:
                # el torrente: el golpe contra el agua y, debajo, el ruido sordo
                self.pr_fall['splash'] = True
                self.sfx.play('splash', 1.0)
                self.sfx.play('boom', 0.35)
            if self.pr_fall['t'] > 1.3 + 2.4 * len(PR.FALL):
                self.pr_fall = None
                self.pr_wake = {'t': 0.0}
        if self.pr_wake:
            self.pr_wake['t'] += dt
            if self.pr_wake['t'] > 6.0:
                self.pr_wake = None
        for a in ('pr_fade', 'pr_fin', 'pr_cam'):
            v = getattr(self, a)
            if v:
                v['t'] += dt
                if v['t'] > {'pr_fade': 7.0, 'pr_fin': 5.0, 'pr_cam': v.get('dur', 4)}[a]:
                    setattr(self, a, None)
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
        if self.pr_hint is None and st != 'hecho' and not self.pr_intro and not self.pr_fall and not self.pr_fade:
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
            return any(math.hypot(self.px - PR.P(k)[0], self.py - PR.P(k)[1]) < 260 for k in ('tobias', 'brask'))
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
        return self.tr_blocking() or bool(self.pr_scene and self.pr_scene['t'] < self.pr_scene['end']) or bool(self.pr_intro) or bool(self.pr_fall and self.pr_fall['t'] > 0.6) or bool(self.pr_fade) or \
            bool(self.pr_fin and self.pr_fin['t'] < 1.5) or bool(self.pr_cam) or bool(getattr(self, 'jf_intro', None))

    def pr_camera(self):
        """Punto al que mira la cámara durante una cinemática (o None)."""
        c = self.pr_cam
        if not c and self.pr_scene:
            return self.pr_scene_camera()
        if not c:
            return self.jf_camera()
        return c['x'], c['y'] - 30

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
        st = self.pr_stage() if self.story else 'hecho'
        if st in PR.NIGHT:
            return (60, 62, 112)
        if st == 'reunion':
            return (250, 196, 160)          # atardecer en el cuartel
        if st == 'cuartel':
            return (236, 226, 214)          # mañana temprano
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
                    hs = self.cs_at(x0 + TILE, y0 + TILE)        # arde el tejado: las llamas van encima
                    add(hs[0][3] + 3 if hs else y0 + 34, (lambda s, ox_, oy_, li, gl, x0=x0, y0=y0, fw=fw: self.pr_draw_fire(s, x0, y0, fw, ox_, oy_, li, gl)))
        if st in ('orden', 'casas', 'familia') or st in PR.CUARTEL:
            bx, by = PR.P('bertran') if st not in PR.CUARTEL else PR.P('gate')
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
        if fam and st == 'familia' and self.pr_scene:
            fx, fy = fam
            if vis(fx, fy):
                self.pr_scene_draw(add, fx, fy)
        elif fam and st in ('familia', 'traicion', 'camino', 'plaza', 'huida', 'salto'):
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
        # el cuartel: catres, armeros, Tobías, la sargento Brask y la tropa
        cst = PR.site('cuartel')
        if cst and vis((cst['sx'] + cst['w'] / 2) * TILE, (cst['sy'] + cst['h'] / 2) * TILE, 1200):
            for (zx, zy) in PR.all_at('cuartel', 'Z') + PR.all_at('cuartel', 'I'):
                if vis(zx, zy):
                    add(zy + 6, (lambda s, ox_, oy_, li, gl, zx=zx, zy=zy: self.pr_draw_bunk(s, zx - ox_, zy - oy_)))
            for (jx, jy) in PR.all_at('cuartel', 'J'):
                if vis(jx, jy):
                    add(jy + 8, (lambda s, ox_, oy_, li, gl, jx=jx, jy=jy: self.pr_draw_rack(s, jx - ox_, jy - oy_)))
            if st in PR.CUARTEL:
                qx, qy = PR.P('brask')
                if vis(qx, qy):
                    fq = math.atan2(self.py - qy, self.px - qx)
                    add(qy, lambda s, ox_, oy_, li, gl: self.pr_person(s, 'brask', qx - ox_, qy - oy_, fq, 'mandoble', 1.08))
                # tropa: dos que entrenan entre ellos y uno que vigila las tiendas
                for i, (dx, dy, wp) in enumerate(((-150, 70, 'espada'), (-110, 70, 'lanza'), (260, 150, 'lanza'))):
                    sx_, sy_ = PR.P('brask')[0] + dx, PR.P('brask')[1] + dy
                    if vis(sx_, sy_):
                        ff = 0.0 if i == 0 else (math.pi if i == 1 else math.pi / 2)
                        add(sy_, (lambda s, ox_, oy_, li, gl, sx_=sx_, sy_=sy_, ff=ff, wp=wp: self.pr_person(s, 'soldado', sx_ - ox_, sy_ - oy_, ff, wp)))
        # la columna formada ante Bertrán para la arenga
        if st in ('reunion', 'marcha'):
            gx_, gy_ = PR.P('gate')
            for row in range(2):
                for col in range(5):
                    fx_, fy_ = gx_ - 120 + col * 60 + row * 20, gy_ - 120 - row * 46
                    if vis(fx_, fy_):
                        add(fy_, (lambda s, ox_, oy_, li, gl, fx_=fx_, fy_=fy_, col=col: self.pr_person(
                            s, 'soldado', fx_ - ox_, fy_ - oy_, math.pi / 2, 'lanza' if col % 2 else 'espada')))
        # Tobías
        tb = None
        if st in ('intro', 'cuartel'):
            tb = PR.P('tobias')
        elif st in ('patio', 'leccion'):
            tb = (PR.P('brask')[0] - 90, PR.P('brask')[1] - 40)
        elif st in ('reunion', 'marcha'):
            tb = PR.P('tobias_g')
        elif st in ('orden', 'casas'):
            tb = PR.P('tobias_e')
        elif st == 'familia' or (st == 'traicion' and self.pr_st_t < 9):
            tb = (PR.P('door')[0] - 30, PR.P('door')[1] + 20)
        if tb and vis(*tb):
            ft = math.atan2(self.py - tb[1], self.px - tb[0])
            add(tb[1], lambda s, ox_, oy_, li, gl: self.pr_person(s, 'tobias', tb[0] - ox_, tb[1] - oy_, ft, 'espada', 0.98))
        # carteles de «Se busca» (desde la noche de Espigal)
        if st in ('aldren', 'mision', 'hecho'):
            for (cx, cy) in PR.all_at('puesto', '!'):
                if vis(cx, cy):
                    add(cy, (lambda s, ox_, oy_, li, gl, cx=cx, cy=cy: self.pr_draw_poster(s, cx - ox_, cy - oy_)))
        # el caballero sin blasón en su campamento y su caballo (tras el prólogo, Aldren es un vecino del Recodo, II-f3;
        # Ceniza sigue aquí)
        if st == 'hecho' and self.story:
            ax, ay = PR.P('camp')
            hx, hy = ax + 90, ay - 40
            if vis(hx, hy):
                add(hy, lambda s, ox_, oy_, li, gl: (li.append((ax, ay - 20, 140, (255, 170, 90))),
                                                     gfx34.draw_horse(s, hx - ox_, hy - oy_, math.pi, self.t, False,
                                                                      coat='ceniza')))
        if st in ('salto', 'aldren', 'mision'):
            ax, ay = PR.P('camp')
            if vis(ax, ay):
                fa = math.atan2(self.py - ay, self.px - ax)
                add(ay, lambda s, ox_, oy_, li, gl: (li.append((ax, ay - 20, 140, (255, 170, 90))),
                                                     self.pr_person(s, 'aldren', ax - ox_, ay - oy_, fa, None, 1.05,
                                                                    crouch=6 if st == 'aldren' and self.pr_st_t < 12 else 0)))
            if True:                       # Ceniza se queda con Aldren (2026-12-10: en la historia no hay caballo)
                hx, hy = ax + 90, ay - 40
                if vis(hx, hy):
                    add(hy, lambda s, ox_, oy_, li, gl: gfx34.draw_horse(s, hx - ox_, hy - oy_, math.pi, self.t, False,
                                                                                                    coat='ceniza'))
        return out

    def pr_draw_bunk(self, s, x, y):
        """Catre de la tropa: armazón de madera, jergón y una manta gris."""
        r = pygame.Rect(x - 13, y - 22, 26, 44)
        pygame.draw.rect(s, (70, 50, 34), r.inflate(4, 4), border_radius=2)
        pygame.draw.rect(s, (176, 160, 124), r, border_radius=2)
        pygame.draw.rect(s, (104, 106, 116), (r.x, r.y + 14, r.w, r.h - 14), border_radius=2)
        pygame.draw.line(s, (84, 86, 96), (r.x, r.y + 16), (r.right - 1, r.y + 16), 2)
        pygame.draw.ellipse(s, (220, 212, 190), (r.x + 4, r.y + 3, r.w - 8, 9))

    def pr_draw_rack(self, s, x, y):
        """Armero: un caballete con lanzas y espadas de prácticas."""
        pygame.draw.line(s, (90, 64, 40), (x - 18, y), (x - 18, y - 30), 3)
        pygame.draw.line(s, (90, 64, 40), (x + 18, y), (x + 18, y - 30), 3)
        pygame.draw.line(s, (110, 80, 50), (x - 21, y - 24), (x + 21, y - 24), 3)
        for i in range(5):
            xx = x - 14 + i * 7
            pygame.draw.line(s, (130, 100, 70) if i % 2 else (170, 172, 180), (xx, y - 2), (xx + 3, y - 44), 2)

    def pr_draw_poster(self, s, x, y):
        """El tablón del Puesto del Vado con tu cartel de «Se busca»."""
        pygame.draw.line(s, (80, 58, 38), (x - 16, y), (x - 16, y - 46), 3)
        pygame.draw.line(s, (80, 58, 38), (x + 16, y), (x + 16, y - 46), 3)
        r = pygame.Rect(x - 20, y - 52, 40, 30)
        pygame.draw.rect(s, (110, 80, 52), r)
        pr_ = pygame.Rect(x - 12, y - 50, 24, 27)
        pygame.draw.rect(s, (226, 210, 170), pr_)
        pygame.draw.circle(s, (90, 70, 56), (pr_.centerx, pr_.y + 12), 5, 1)
        pygame.draw.line(s, (90, 70, 56), (pr_.x + 4, pr_.y + 4), (pr_.right - 4, pr_.y + 4), 1)
        pygame.draw.line(s, (150, 40, 30), (pr_.x + 4, pr_.bottom - 5), (pr_.right - 4, pr_.bottom - 5), 1)
        if math.hypot(self.px - (x + self.ox), self.py - (y + self.oy)) < 140:
            self.F.blit(s, 'tiny', 'SE BUSCA: desertor de la Guardia Gris, por lo de Espigal. 500 runas.', x, y - 70, (240, 220, 180), 'tc')

    def pr_person(self, s, who, x, y, face, wpn, scale=1.0, crouch=0, tint=0, hands=None):
        st = STYLES[who]
        if crouch or tint or hands:
            st = dict(st)
            if hands:
                st['hands'] = hands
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

    # ================================================================ la escena de Marta y Nela (medio cinemática)
    # Pedida por el usuario (2026-12-07): cámara, encuadre y gestos. Va al ritmo de las tres frases de PR.DLG['familia']:
    #   1. Marta se levanta y se pone delante de Nela con los brazos abiertos («¡No! Por favor...»);
    #   2. Nela se asoma por detrás de su madre a mirarte («Mamá, ¿es el Rey?»);
    #   3. Marta se arrodilla, se vuelve hacia ella y le tapa los ojos («No mires, cariño. Cierra los ojos.»).
    # Mientras, bandas negras, la cámara se va acercando a ellas, y fuera suena la campana. Al final, [E] Bajar el arma.
    def pr_scene_new(self):
        beats, t = [], 0.6
        for who, text in PR.DLG.get('familia', []):
            beats.append(t)
            t += 2.6 + len(text) * 0.05
        self.sfx.play('bell', 0.3)
        return {'t': 0.0, 'beats': beats, 'end': t + 0.4}

    def pr_scene_beat(self):
        sc = self.pr_scene
        n = 0
        for i, b in enumerate(sc['beats']):
            if sc['t'] >= b:
                n = i + 1
        return n, sc['t'] - (sc['beats'][n - 1] if n else 0)

    def pr_scene_on(self):
        return bool(self.pr_scene) and self.pr_scene['t'] < self.pr_scene['end'] + 0.6

    def pr_zoom(self):
        """Zoom de la cámara: en la escena de Marta y Nela se acerca poco a poco; si no, 1."""
        sc = self.pr_scene
        if not sc or sc['t'] > sc['end']:
            z = self.jf_zoom() if hasattr(self, 'jf_zoom') else None     # la escena de presentación de un jefe
            return z or 1.0
        return 1.0 + 0.8 * min(1.0, sc['t'] / 7.0)

    def pr_scene_camera(self):
        sc = self.pr_scene
        hx, hy = PR.P('house')
        # de ti hacia ellas: al principio a medio camino, luego casi encima, y al acabar vuelve a ti
        k = min(1.0, sc['t'] / 6.0)
        k = k * k * (3 - 2 * k)
        f = 0.45 + 0.35 * k
        if sc['t'] > sc['end']:
            f *= max(0.0, 1 - (sc['t'] - sc['end']) / 1.2)
        return self.px + (hx - self.px) * f, self.py + (hy - 10 - self.py) * f + 34 * f

    def pr_scene_draw(self, add, fx, fy):
        n, bt = self.pr_scene_beat()
        toward = math.atan2(self.py - fy, self.px - fx)          # hacia ti
        ease = lambda v: max(0.0, min(1.0, v)) ** 0.5
        # Nela: escondida detrás (al otro lado que tú), se asoma en la frase 2, vuelve en la 3
        bx, by = 16, 4                                             # detrás de su madre
        sx, sy = 6, 20                                             # asomada, por delante y a un lado
        if n == 2:
            e = ease(bt / 0.7)
            nx, ny = bx + (sx - bx) * e, by + (sy - by) * e
        elif n >= 3:
            e = ease(bt / 0.6)
            nx, ny = sx + (bx - sx) * e, sy + (by - sy) * e
        else:
            nx, ny = bx, by
        nface = toward if n == 2 else (math.pi if n >= 3 else toward)
        # Marta
        if n >= 3:
            crouch = 8 * ease(bt / 0.5)
            mface = math.atan2(ny - 0, nx - 0)
            mhands = (lambda x, shy, k, face, nx=nx, ny=ny: ((x + (nx - 4) * k, shy + 1 * k), (x + (nx + 1) * k, shy + 3 * k), None, None))
        elif n == 2:
            crouch = 0
            mface = math.atan2(ny, nx) * 0.6 + toward * 0.4      # mira a su hija y a ti
            mhands = (lambda x, shy, k, face: ((x + 15 * k, shy + 8 * k), (x - 15 * k, shy + 8 * k), None, None))
        else:
            # brazos abiertos, delante de ella; se levanta en el primer medio segundo
            crouch = 5 * (1 - ease(bt / 0.5)) if n == 1 else 5
            mface = toward
            sp = 17 if n == 1 else 6
            mhands = (lambda x, shy, k, face, sp=sp: ((x + sp * k, shy + (3 if sp > 10 else 9) * k), (x - sp * k, shy + (3 if sp > 10 else 9) * k), None, None))
        nhands = None
        if n <= 1:      # agarrada a la falda de su madre
            nhands = (lambda x, shy, k, face: ((x - 9 * k, shy + 9 * k), (x - 6 * k, shy + 11 * k), None, None))
        ncr = 3 if n <= 1 else 0
        add(fy, lambda s, ox_, oy_, li, gl: (li.append((fx + 8, fy - 30, 110, (255, 150, 70))),
                                             self.pr_person(s, 'marta', fx - ox_, fy - oy_, mface, None, 1.0, crouch=crouch, hands=mhands)))
        add(fy + ny, lambda s, ox_, oy_, li, gl: self.pr_person(s, 'nela', fx + nx - ox_, fy + ny - oy_, nface, None, 0.68,
                                                                 crouch=ncr, hands=nhands))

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

        if st == 'cuartel' and near('tobias'):
            return '[E] Hablar con Tobías'
        if st == 'patio' and near('brask'):
            return '[E] Hablar con la sargento Brask'
        if st == 'aldren' and near('camp', 110):
            return '[E] Hablar con el caballero sin blasón'
        if st == 'mision':
            g = (self.pr() or {}).get('g')
            if g and (g[0] - x) ** 2 + (g[1] - y) ** 2 < 100 ** 2:
                return '[E] Hablar con Mirla'
        if st == 'orden' and near('bertran'):
            return '[E] Hablar con el capitán Bertrán'
        if st == 'familia' and near('house') and not (self.pr_scene and self.pr_scene['t'] < self.pr_scene['end']):
            return '[E] Bajar el arma'
        if st == 'salto' and near('ledge'):
            return '[E] Saltar al torrente'
        return ''

    def pr_draw_hud(self, s, ox, oy):
        p = self.pr()
        if self.pr_intro:
            return
        if not p:
            self.pr_draw_dlg(s)          # después del prólogo también hablan (H4b: Benita en el molino)
            return
        F = self.F
        st = p['s']
        goal = PR.GOALS.get(st)
        les = p.get('les')
        if st == 'leccion' and les:
            k_, n_, txt_ = PR.LESSONS[min(les[0], len(PR.LESSONS) - 1)]
            goal = f"Entrena con la sargento Brask  ({min(les[1], n_)}/{n_})"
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
        # pista del tutorial (en el patio, la lección de Brask)
        txt = None
        if st == 'leccion' and les and not self.pr_fall:
            txt = PR.LESSONS[min(les[0], len(PR.LESSONS) - 1)][2]
            a = 1.0
            if self.pr_okt > 0:
                F.blit(s, 'big', '¡Bien!', W / 2, H / 2 - 120, (255, 230, 160), 'c', alpha=255 * min(1.0, self.pr_okt))
        elif self.pr_hint and not self.pr_dlg and not self.pr_fall:
            txt = next(t for k, _, t in PR.HINTS if k == self.pr_hint[0])
            a = min(1.0, self.pr_hint[1] * 3)
        if txt:
            tw = F.f['ui'].size(txt)[0] + 40
            bg = pygame.Surface((tw, 38), pygame.SRCALPHA)
            bg.fill((10, 8, 14, int(190 * a)))
            r = pygame.Rect(W / 2 - tw / 2, H - 170 if not self.pr_dlg else 60, tw, 38)
            s.blit(bg, r)
            pygame.draw.rect(s, (150, 130, 90), r, 1, border_radius=3)
            self.pr_keys_text(s, txt, r.centerx, r.centery, a)
        self.pr_draw_dlg(s)

    def pr_draw_dlg(self, s):
        F = self.F
        if self.pr_dlg and not self.pr_fall:
            from client import wrap
            who, text, _ = self.pr_dlg[0]
            face = who != 'voz' and self.cf_img(self.cf_key(who), 100, 120) is not None    # su cara (client_caras)
            tx = 20 + (114 if face else 0)
            lines = wrap(text, F.f['ui'], 720 - tx)
            h_ = 30 + 24 * len(lines) + (22 if PR.NAMES.get(who) else 0)
            if face:
                h_ = max(h_, 144)
            r = pygame.Rect(W / 2 - 380, H - 200 - h_, 760, h_)
            bg = pygame.Surface(r.size, pygame.SRCALPHA)
            bg.fill((8, 6, 12, 205))
            s.blit(bg, r)
            pygame.draw.rect(s, (120, 100, 70), r, 1, border_radius=4)
            yy = r.y + 12
            if face:
                self.cf_draw(s, who, r.x + 12, r.y + 12, 100, 120)
            if PR.NAMES.get(who):
                F.blit(s, 'small', PR.NAMES[who], r.x + tx, yy, GOLD)
                yy += 22
            for ln in lines:
                F.blit(s, 'ui', ln, r.x + tx, yy, (235, 228, 214) if who != 'voz' else (200, 205, 220))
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

    # ================================================================ transiciones (viajes, reapariciones)
    def tr_start(self, ev, name=''):
        """Fundido a negro y, cuando está negro, se manda `ev` (p. ej. viajar a una gracia)."""
        self.tr = {'t': 0.0, 'ph': 'out', 'ev': ev, 'name': name}
        self.sfx.play('grace', 0.4)

    def tr_arrive(self):
        """Un salto largo (viaje, reaparición): se aparece desde negro."""
        tr = getattr(self, 'tr', None)
        if tr and tr['ph'] in ('out', 'wait'):
            tr['ph'], tr['t'] = 'in', 0.0
        elif not tr and not self.pr_fall and not self.pr_fade:
            self.tr = {'t': 0.0, 'ph': 'in', 'ev': None, 'name': ''}

    def tr_update(self, dt):
        tr = getattr(self, 'tr', None)
        if not tr:
            return
        tr['t'] += dt
        if tr['ph'] == 'out' and tr['t'] >= 0.7:
            if tr['ev']:
                self.pending_ev.append(tr['ev'])
            tr['ph'], tr['t'] = 'wait', 0.0
        elif tr['ph'] == 'wait' and tr['t'] > 2.5:
            tr['ph'], tr['t'] = 'in', 0.0
        elif tr['ph'] == 'in' and tr['t'] > 1.6:
            self.tr = None

    def tr_draw(self, s):
        tr = getattr(self, 'tr', None)
        if not tr:
            return
        a = min(1.0, tr['t'] / 0.7) if tr['ph'] == 'out' else (1.0 if tr['ph'] == 'wait' else max(0.0, 1 - tr['t'] / 1.6))
        dim = pygame.Surface((W, H), pygame.SRCALPHA)
        dim.fill((2, 2, 6, int(255 * a)))
        s.blit(dim, (0, 0))
        if tr['name'] and tr['ph'] in ('wait', 'in'):
            la = 1.0 if tr['ph'] == 'wait' else max(0.0, 1 - tr['t'] / 1.2)
            self.F.blit(s, 'med', tr['name'], W / 2, H / 2, (240, 225, 190), 'c', alpha=255 * la)

    def tr_blocking(self):
        tr = getattr(self, 'tr', None)
        return bool(tr) and tr['ph'] in ('out', 'wait')

    # ================================================================ caída y despertar
    def pr_draw_cine(self, s):
        F = self.F
        self.jf_draw_intro(s)
        self.tr_draw(s)
        if self.pr_scene and not self.pr_cam:
            sc = self.pr_scene
            a = min(1.0, sc['t'] / 0.7, max(0.0, (sc['end'] + 0.8 - sc['t']) / 0.8))
            if a > 0:
                bh = int(84 * a)
                pygame.draw.rect(s, (0, 0, 0), (0, 0, W, bh))
                pygame.draw.rect(s, (0, 0, 0), (0, H - bh, W, bh))
        if self.pr_cam:
            c = self.pr_cam
            a = min(1.0, c['t'] / 0.5, max(0.0, (c['dur'] - c['t']) / 0.5))
            bh = int(70 * a)
            pygame.draw.rect(s, (0, 0, 0), (0, 0, W, bh))
            pygame.draw.rect(s, (0, 0, 0), (0, H - bh, W, bh))
        if self.pr_fin:
            t = self.pr_fin['t']
            fade = max(0.0, 1 - t / 2.0)
            if fade > 0:
                dim = pygame.Surface((W, H), pygame.SRCALPHA)
                dim.fill((0, 0, 0, int(255 * fade)))
                s.blit(dim, (0, 0))
            a = min(1.0, max(0.0, (t - 0.8) / 0.7), max(0.0, (5.0 - t) / 0.8))
            if a > 0:
                F.blit(s, 'med', self.pr_fin['title'], 60, H - 250, (240, 225, 190), alpha=255 * a)
                pygame.draw.line(s, (int(200 * a), int(170 * a), int(110 * a)), (60, H - 214), (60 + 360 * a, H - 214), 1)
                F.blit(s, 'small', self.pr_fin['sub'], 60, H - 206, (210, 200, 185), alpha=255 * a)
        if self.pr_fade:
            t = self.pr_fade['t']
            a = min(1.0, t / 1.2, max(0.0, (7.0 - t) / 1.5))
            dim = pygame.Surface((W, H), pygame.SRCALPHA)
            dim.fill((4, 4, 10, int(255 * a)))
            s.blit(dim, (0, 0))
            for i, ln in enumerate(self.pr_fade['lines']):
                la = min(1.0, max(0.0, (t - 1.4 - i * 1.2) / 0.8), max(0.0, (5.6 - t) / 0.6))
                if la > 0:
                    F.blit(s, 'sub', ln, W / 2, H / 2 - 20 + i * 40, (220, 210, 195), 'c', alpha=255 * la)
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
