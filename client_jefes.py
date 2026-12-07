# -*- coding: utf-8 -*-
"""Modo historia (H3): jefes en el cliente (mixin de GameClient).

- Dibujo de los jefes con poses: el servidor dice qué pose y cuánto lleva; aquí se pasa suavemente de una pose a otra
  (preparación lenta, golpe rapidísimo, espera temblando) moviendo manos y armas del muñeco de gfx34.
- Muro de niebla de las arenas, aviso [E], frases de los jefes como subtítulos, tajos y dagas de luz.
"""
import math
import pygame
import gfx
import gfx34
from gfx import shade, mix
import jefes as J

W, H = 1280, 720
PY = gfx34.PROJ_Y

# fotograma clave: mano derecha y mano izquierda = (ángulo respecto a la mirada, distancia, altura, ángulo del arma,
# arma hacia arriba (+) o hacia abajo (-)); cuerpo = (inclinación, agacharse, salto, giro)
_I = {'gaspar': ((0.9, 11, -2, 0.7, -0.35), (-0.9, 10, 0, -0.3, 0.0)),
      'ulric': ((1.0, 12, 0, 0.5, -0.2), (-1.0, 12, 0, -0.5, -0.2))}
KF = {
    'gaspar': {
        'over_w': ((0.25, 5, 24, 0.0, 1.0), (-0.9, 9, 2, -0.4, 0.0), (-3, 0, 0, 0)),
        'over_h': ((0.25, 4, 28, 0.0, 1.0), (-1.0, 9, 3, -0.4, 0.0), (-5, 0, 0, 0)),
        'over_s': ((0.05, 24, -6, 0.0, -0.75), (-1.2, 8, 0, -0.6, 0.0), (9, 5, 0, 0)),
        'over_r': ((0.15, 22, -8, 0.1, -0.8), (-1.1, 8, 0, -0.5, 0.0), (5, 3, 0, 0)),
        'side_w': ((2.3, 12, 6, 2.7, 0.1), (-0.6, 9, 2, -0.2, 0.0), (-2, 0, 0, -0.4)),
        'side_s': ((-1.5, 18, 4, -1.7, 0.0), (-1.9, 8, 0, -2.4, 0.0), (6, 2, 0, 0.5)),
        'back_w': ((-1.6, 14, 6, -2.2, 0.1), (-1.2, 8, 0, -1.0, 0.0), (0, 0, 0, 0.5)),
        'back_s': ((1.7, 18, 4, 2.0, 0.0), (-0.8, 8, 0, -0.6, 0.0), (5, 2, 0, -0.4)),
        'stab_w': ((1.0, 10, -2, 0.8, -0.4), (-1.5, 6, 4, -2.9, 0.0), (-3, 2, 0, -0.5)),
        'stab_s': ((1.2, 9, -2, 1.0, -0.4), (-0.05, 26, 4, 0.0, 0.0), (10, 3, 0, 0.4)),
        'thr_w': ((1.0, 10, -2, 0.8, -0.4), (-2.2, 9, 18, -2.6, 0.5), (-3, 0, 0, -0.4)),
        'thr_s': ((1.0, 10, -2, 0.8, -0.4), (-0.2, 22, 10, -0.1, 0.1), (5, 0, 0, 0.3)),
        'jump_w': ((0.2, 6, 22, 0.0, 1.0), (-1.0, 9, 2, -0.5, 0.0), (0, 8, 0, 0)),
        'jump_a': ((0.2, 6, 26, 0.0, 1.0), (-1.0, 9, 4, -0.5, 0.0), (0, 0, 38, 0)),
        'jump_s': ((0.05, 24, -8, 0.0, -0.8), (-1.2, 8, 0, -0.6, 0.0), (8, 8, 0, 0)),
        'stagger': ((1.2, 12, -6, 1.0, -0.8), (-1.2, 12, -6, -1.0, -0.8), (-5, 8, 0, 0)),
        'kneel': ((0.6, 16, -10, 0.4, -0.9), (-0.8, 8, -4, -0.4, -0.5), (3, 13, 0, 0)),
        'taunt': ((1.0, 10, -2, 0.9, -0.5), (-0.4, 10, 14, -0.8, 0.6), (-2, 0, 0, 0)),
        'summon': ((1.0, 10, -2, 0.9, -0.5), (-0.3, 8, 32, -0.2, 1.0), (-4, 0, 0, 0)),
        'gold_w': ((1.0, 10, -2, 0.9, -0.4), (-0.2, 5, 28, 0.0, 1.0), (-4, 0, 0, 0)),
        'gold_s': ((1.0, 10, -2, 0.9, -0.4), (-0.05, 26, -6, 0.0, -0.75), (9, 6, 0, 0)),
    },
    'ulric': {
        'cross_w': ((1.9, 14, 16, 2.0, 0.5), (-1.9, 14, 16, -2.0, 0.5), (-3, 0, 0, 0)),
        'cross_s': ((-0.5, 20, 2, -1.0, 0.0), (0.5, 20, 2, 1.0, 0.0), (8, 2, 0, 0)),
        'side_w': ((2.3, 12, 8, 2.6, 0.2), (-0.9, 10, 2, -0.7, 0.0), (-2, 0, 0, -0.4)),
        'side_s': ((-1.3, 19, 2, -1.6, 0.0), (-1.0, 10, 0, -0.9, 0.0), (6, 2, 0, 0.4)),
        'back_w': ((0.9, 10, 2, 0.7, 0.0), (-2.3, 12, 8, -2.6, 0.2), (-2, 0, 0, 0.4)),
        'back_s': ((1.0, 10, 0, 0.9, 0.0), (1.3, 19, 2, 1.6, 0.0), (6, 2, 0, -0.4)),
        'reap_w': ((1.6, 20, 0, 1.6, 0.0), (-1.6, 20, 0, -1.6, 0.0), (0, 9, 0, 0)),
        'reap_s': ((1.6, 21, 0, 1.6, 0.0), (-1.6, 21, 0, -1.6, 0.0), (0, 8, 0, 0)),
        'hook_w': ((2.0, 10, 10, 2.4, 0.3), (-2.0, 10, 10, -2.4, 0.3), (-4, 5, 0, 0)),
        'hook_s': ((0.3, 22, 4, 0.1, 0.0), (-0.3, 22, 4, -0.1, 0.0), (10, 2, 0, 0)),
        'jump_w': ((2.4, 10, 16, 2.7, 0.6), (-2.4, 10, 16, -2.7, 0.6), (0, 9, 0, 0)),
        'jump_a': ((2.4, 10, 20, 2.7, 0.7), (-2.4, 10, 20, -2.7, 0.7), (0, 0, 44, 0)),
        'jump_s': ((0.4, 22, -6, 0.2, -0.6), (-0.4, 22, -6, -0.2, -0.6), (8, 10, 0, 0)),
        'over_r': ((0.6, 16, -6, 0.3, -0.7), (-0.6, 16, -6, -0.3, -0.7), (4, 4, 0, 0)),
        'stagger': ((1.2, 12, -6, 1.0, -0.8), (-1.2, 12, -6, -1.0, -0.8), (-5, 8, 0, 0)),
        'kneel': ((0.6, 16, -10, 0.4, -0.9), (-0.6, 16, -10, -0.4, -0.9), (3, 13, 0, 0)),
        'taunt': ((0.6, 12, 16, 0.4, 0.7), (-1.0, 12, 0, -0.5, -0.2), (-2, 0, 0, 0)),
        'summon': ((1.2, 10, 30, 0.8, 1.0), (-1.2, 10, 30, -0.8, 1.0), (-4, 0, 0, 0)),
    },
}
BODY0 = (0, 0, 0, 0)

# estilo del muñeco de cada jefe
STYLE = {
    'ulric': dict(helm='capucha', head=(36, 30, 34), skin=(196, 150, 120), bw=1.25, shw=1.3, armw=1.5, armc=(196, 150, 120),
                  handc=(64, 46, 36), legc=(50, 44, 40), bootc=(36, 30, 26), cape=None, sash=(120, 30, 26), eyes=(16, 12, 12)),
    'gaspar': dict(helm='yelmo', head=(150, 152, 165), bw=1.15, shw=1.3, armw=1.3, armc=(112, 116, 128), handc=(150, 152, 165),
                   legc=(80, 84, 96), bootc=(60, 62, 72), cape=(64, 68, 86), pauldron=True, pauldc=(160, 164, 178), robe=True,
                   sash=(196, 160, 70)),
}
GOLDL = (255, 222, 120)


def _ease_in_out(t):
    return t * t * (3 - 2 * t)


def _ease_out(t):
    return 1 - (1 - t) ** 3


def _lerp(a, b, t):
    return a + (b - a) * t


def _lerp_kf(a, b, t):
    return tuple(tuple(_lerp(x, y, t) for x, y in zip(pa, pb)) for pa, pb in zip(a, b))


class JefesUI:
    # ---------------------------------------------------------------- estado
    def jf_init(self):
        self.jf = {}            # id de jefe -> estado de la animación
        self.jf_sub = None      # [nombre, frase, tiempo]
        self.jf_fx = []
        self.jf_fog = None

    def jf_kf(self, kind, pose):
        base = _I.get(kind, _I['gaspar'])
        k = KF.get(kind, {}).get(pose)
        if k is None:
            return (base[0], base[1], BODY0)
        return k

    def jf_state(self, v, kind, dt):
        """Fotograma clave actual del jefe v (pasa suavemente de la pose anterior a la nueva)."""
        d = v.d
        pose = J.POSES[d[14]] if len(d) > 16 and 0 <= d[14] < len(J.POSES) else 'idle'
        pp, pdur = (d[15], d[16]) if len(d) > 16 else (1.0, 1.0)
        st = self.jf.get(d[0])
        if st is None:
            kf = self.jf_kf(kind, pose)
            st = self.jf[d[0]] = {'pose': pose, 'pp': pp, 'pdur': pdur, 'from': kf, 'cur': kf, 'srv': pp, 'spin': 0.0}
        if pose != st['pose']:
            st['from'] = st['cur']
            st['pose'], st['pp'], st['pdur'], st['srv'] = pose, pp, max(0.05, pdur), pp
        elif abs(pp - st['srv']) > 1e-6:
            st['srv'] = pp
            st['pp'] = max(st['pp'], pp) if pp - st['pp'] < 0.25 else pp
        else:
            st['pp'] = min(1.0, st['pp'] + dt / st['pdur'])
        p = st['pp']
        if pose.endswith('_s') or pose in ('jump_s',):
            e = _ease_out(min(1.0, p / 0.35))        # el golpe cae de golpe
        elif pose.endswith('_w') or pose in ('summon', 'kneel', 'jump_a'):
            e = _ease_in_out(p)
        else:
            e = _ease_out(min(1.0, p * st['pdur'] / 0.3))
        target = self.jf_kf(kind, pose)
        st['cur'] = _lerp_kf(st['from'], target, e)
        st['spin'] = p * math.tau * 2 if pose == 'reap_s' else 0.0
        return st, pose, p

    # ---------------------------------------------------------------- dibujo del jefe
    def jf_draw(self, s, v, sx, sy, data, flash, lights, glows):
        d = v.d
        kind = d[1]
        fl = d[8]
        p2 = bool(fl & 1024)
        dt = getattr(self, 'jf_dt', 1 / 60)
        st, pose, pp = self.jf_state(v, kind, dt)
        R, L, B = st['cur']
        lean, crouch, jump, spin = B
        face = v.face + spin + st['spin']
        k = J.DEFS.get(kind, {}).get('scale', 1.6)
        t = self.t
        if pose == 'over_h':
            sx += math.sin(t * 60) * 0.8           # tiembla con el martillo en alto
        if pose == 'jump_a':
            jump *= math.sin(min(1.0, pp) * math.pi) * 1.2 + 0.0
        x = sx + math.cos(face) * lean * k
        y = sy + math.sin(face) * lean * k * PY
        gfx34.shadow(s, sx, sy + 2 * k, 13 * k, 5 * k, 90)
        y -= jump * k
        col = data['col']
        col2 = data['col2']
        sty = dict(STYLE.get(kind, {}))
        sty['crouch'] = crouch
        if kind == 'ulric' and p2:
            sty['eyes'] = (255, 60, 50)       # con rabia, los ojos le brillan bajo la capucha
        if kind == 'gaspar' and v.mv > 0.4:
            y += abs(math.sin(t * 3.2)) * 2.5 * k        # cojea
        hands = {}

        def hand_pos(hx, shy, kk, f):
            out = []
            for h in (R, L):
                ha, hd, hz, wa, wup = h
                a = f + ha
                px = hx + math.cos(a) * hd * kk
                py = shy + math.sin(a) * hd * kk * PY + 5 * kk - hz * kk
                sa = gfx34.screen_ang(f + wa)
                if wup > 0:
                    sa = sa + _adelta(sa, -math.pi / 2) * wup
                elif wup < 0:
                    sa = sa + _adelta(sa, math.pi / 2) * (-wup)
                out.append(((px, py), sa))
            hands['r'], hands['l'] = out
            return out[0][0], out[1][0], out[0][1], out[1][1]
        sty['hands'] = hand_pos
        sty['wdraw'] = lambda s_, side, hand, a, kk, C: self.jf_weapon(s_, kind, side, hand, a, kk, C, pose, p2, glows)
        if p2:
            glows.append((v.x, v.y - 20, 70 * k / 1.6, (200, 160, 60) if kind == 'gaspar' else (170, 30, 30)))
        lights.append((v.x, v.y, 220, (255, 220, 160) if kind == 'gaspar' else (200, 120, 110)))
        gfx34.draw_humanoid(s, x, y, face, col, col2, '_jefe', t, k, None, None, flash, v.mv > 0.4, None,
                            styles={'_jefe': sty})

    def jf_weapon(self, s, kind, side, hand, a, k, C, pose, p2, glows):
        hx, hy = hand
        if kind == 'ulric':
            self.jf_sickle(s, hx, hy, a, k, C, p2, side)
            return
        if side == 'r':
            gfx.draw_weapon(s, 'martillo', hx, hy, a, k * 1.05)
            return
        if p2 and pose in ('summon', 'gold_w', 'gold_s'):
            self.jf_gold_hammer(s, hx, hy, a, k, C, glows)
            return
        gfx.draw_weapon(s, 'daga', hx, hy, a, k * 0.75)
        if p2:
            ca, sa = math.cos(a), math.sin(a)
            pygame.draw.line(s, GOLDL, (hx + ca * 4 * k, hy + sa * 4 * k), (hx + ca * 18 * k, hy + sa * 18 * k), max(1, int(k)))

    def jf_sickle(self, s, x, y, a, k, C, p2, side):
        k *= 1.35
        ca, sa = math.cos(a), math.sin(a)
        P = lambda f, sd=0: (x + (f * ca - sd * sa) * k, y + (f * sa + sd * ca) * k)
        pygame.draw.line(s, C((86, 60, 40)), P(-3), P(9), max(2, int(2.4 * k)))
        sg = 1 if side == 'r' else -1
        steel = (200, 196, 190) if not p2 else (220, 150, 140)
        pts = []
        for i in range(10):
            u = i / 9
            ang = -0.4 + 2.6 * u
            pts.append(P(9 + 9 * math.sin(ang) + 2, sg * (-1 + 9 * (1 - math.cos(ang)) * 0.9)))
        inner = [P(9 + 6 * math.sin(-0.4 + 2.4 * (i / 9)) + 2, sg * (1.2 + 5.6 * (1 - math.cos(-0.4 + 2.4 * (i / 9))) * 0.9)) for i in range(9, -1, -1)]
        pygame.draw.polygon(s, C(steel), pts + inner)
        pygame.draw.lines(s, C((255, 255, 255) if not p2 else (255, 120, 110)), False, pts, 1)
        if p2:
            pygame.draw.lines(s, C((150, 20, 20)), False, inner, max(1, int(k)))

    def jf_gold_hammer(self, s, x, y, a, k, C, glows):
        ca, sa = math.cos(a), math.sin(a)
        P = lambda f, sd=0: (x + (f * ca - sd * sa) * k, y + (f * sa + sd * ca) * k)
        pygame.draw.line(s, C((255, 240, 190)), P(-6), P(34), max(2, int(2.6 * k)))
        head = [P(30, -9), P(42, -9), P(42, 9), P(30, 9)]
        pygame.draw.polygon(s, C((255, 214, 100)), head)
        pygame.draw.polygon(s, C((255, 250, 220)), [P(32, -6), P(40, -6), P(40, -1), P(32, -1)])
        hx, hy = P(36)
        R = int(16 * k)
        tw = pygame.Surface((2 * R, 2 * R), pygame.SRCALPHA)
        for i in range(6):
            pygame.draw.circle(tw, (255, 226, 140, 16), (R, R), int(R * (1 - i / 7)))
        s.blit(tw, (hx - R, hy - R))
        pygame.draw.polygon(s, C((255, 214, 100)), head)
        pygame.draw.polygon(s, C((255, 250, 220)), [P(32, -6), P(40, -6), P(40, -1), P(32, -1)])
        pygame.draw.lines(s, (255, 255, 235), True, head, 1)

    # ---------------------------------------------------------------- niebla
    def jf_fog_sprite(self, tint=None):
        """Columna de niebla blanquecina (varias, en círculo, hacen el muro)."""
        key = tint or 0
        cache = self.__dict__.setdefault('jf_fogc', {})
        if key not in cache:
            w, h = 46, 120
            sp = pygame.Surface((w, h), pygame.SRCALPHA)
            base = tint or (232, 230, 222)
            for y in range(h):
                v = y / (h - 1)
                vert = min(1.0, v / 0.55) ** 1.6 * min(1.0, (1 - v) / 0.12)
                for x in range(w):
                    u = (x - (w - 1) / 2) / ((w - 1) / 2)
                    hor = max(0.0, 1 - u * u) ** 1.4
                    streak = 0.85 + 0.15 * math.sin(x * 0.9 + y * 0.11)
                    al = 175 * vert * hor * streak
                    if al > 1:
                        c = mix(base, (255, 255, 255), 0.35 * hor * vert)
                        sp.set_at((x, y), (int(c[0]), int(c[1]), int(c[2]), int(al)))
            cache[key] = sp
        return cache[key]

    def jf_draw_fog(self, s, ox, oy, front):
        """Muro de niebla de cada arena sin vencer (más denso y dorado durante la pelea)."""
        ja = self.me.get('ja') or []
        for k, state, inside in ja:
            if state == 2 or k not in J.ARENAS:
                continue
            a = J.ARENAS[k]
            R = a['r']
            if not (-R - 200 < a['x'] - ox < W + R + 200 and -R - 200 < a['y'] - oy < H + R + 200):
                continue
            n = int(R * math.tau / 22)
            sp = self.jf_fog_sprite((250, 226, 170) if state == 1 else None)
            for i in range(n):
                ang = i / n * math.tau + math.sin(self.t * 0.3 + i) * 0.01
                if (math.sin(ang) > 0) != front:
                    continue
                wx = a['x'] + math.cos(ang) * R
                wy = a['y'] + math.sin(ang) * R
                sx, sy = wx - ox, wy - oy
                if not (-60 < sx < W + 60 and -100 < sy < H + 100):
                    continue
                bob = math.sin(self.t * 1.3 + i * 0.7) * 6
                al = 185 + 60 * math.sin(self.t * 0.9 + i * 1.3)
                sp.set_alpha(int(al))
                s.blit(sp, (sx - sp.get_width() / 2, sy - sp.get_height() + 14 + bob))

    def jf_clamp(self, x, y):
        """El muro de niebla no deja pasar: dentro de la pelea no se sale, desde fuera solo se entra con [E]."""
        for k, state, inside in self.me.get('ja') or []:
            if state == 2 or k not in J.ARENAS:
                continue
            a = J.ARENAS[k]
            dx, dy = x - a['x'], y - a['y']
            d = math.hypot(dx, dy) or 1
            if inside and d > a['r'] - 14:
                return a['x'] + dx / d * (a['r'] - 14), a['y'] + dy / d * (a['r'] - 14)
            if not inside and d < a['r'] + 8:
                return a['x'] + dx / d * (a['r'] + 8), a['y'] + dy / d * (a['r'] + 8)
        return x, y

    def jf_prompt(self, x, y):
        for k, state, inside in self.me.get('ja') or []:
            if state == 2 or inside or k not in J.ARENAS:
                continue
            a = J.ARENAS[k]
            d = math.hypot(x - a['x'], y - a['y'])
            if a['r'] - 30 < d < a['r'] + 70:
                return '[E] Atravesar la niebla'
        return ''

    # ---------------------------------------------------------------- sucesos
    def jf_event(self, ev):
        k = ev[0]
        if k == 'jsay':
            kind, text = ev[1], ev[2]
            name = J.DEFS.get(kind, {}).get('n', '').split(',')[0]
            self.jf_sub = [name, text, 4.5 + len(text) * 0.03]
            return True
        if k == 'jsw':
            x, y, ang, rng, half, kind, p2 = ev[1:8]
            col = (255, 235, 200) if kind == 'gaspar' else (230, 220, 220)
            if p2:
                col = (255, 214, 110) if kind == 'gaspar' else (240, 90, 80)
            self.jf_fx.append(['arc', x, y, ang, rng, half, 0.0, 0.22, col])
            self.sfx.play('swing', 0.7)
            return True
        if k == 'jspin':
            x, y, r, kind = ev[1:5]
            self.jf_fx.append(['spin', x, y, 0.0, r, 0.0, 0.0, 0.3, (230, 200, 200)])
            self.sfx.play('swing', 0.6)
            return True
        if k == 'jfight':
            on = ev[3]
            if on:
                self.sfx.play('bell', 0.6)
            return True
        if k == 'jfogin':
            self.sfx.play('grace', 0.35)
            self.parts.burst(ev[1], ev[2] - 20, 24, (240, 235, 220), spd=120, life=0.9, size=4)
            return True
        if k == 'jdag':
            self.sfx.play('swing', 0.35)
            return True
        if k == 'jdown':
            kind, x, y, retreat = ev[1:5]
            if retreat:
                self.jf_fx.append(['pillar', x, y, 0.0, 0, 0, 0.0, 1.6, GOLDL])
            self.sfx.play('bell', 0.8)
            return True
        return False

    def jf_update(self, dt):
        self.jf_dt = dt
        if self.jf_sub:
            self.jf_sub[2] -= dt
            if self.jf_sub[2] <= 0:
                self.jf_sub = None
        keep = []
        for f in self.jf_fx:
            f[6] += dt
            if f[6] < f[7]:
                keep.append(f)
        self.jf_fx = keep
        alive = {v.d[0] for v in self.ents.values()}
        for i in [i for i in self.jf if i not in alive]:
            del self.jf[i]

    def jf_draw_fx(self, s, ox, oy):
        for kind, x, y, ang, rng, half, tt, dur, col in self.jf_fx:
            p = tt / dur
            sx, sy = x - ox, y - oy - gfx34.LIFT
            if kind == 'arc':
                # media luna del tajo, aplastada como el suelo en la vista 3/4
                a0, a1 = ang - half, ang + half
                n = 16
                outer, inner = [], []
                w = 1 - p
                for i in range(n + 1):
                    u = i / n
                    a = a0 + (a1 - a0) * u
                    th = math.sin(u * math.pi) * (16 * w + 3)
                    outer.append((sx + math.cos(a) * rng, sy + math.sin(a) * rng * PY))
                    inner.append((sx + math.cos(a) * (rng - th), sy + math.sin(a) * (rng - th) * PY))
                c = mix(col, (255, 255, 255), 0.3 * w)
                pygame.draw.polygon(s, c, outer + inner[::-1])
                pygame.draw.lines(s, (255, 255, 255), False, outer, max(1, int(3 * w)))
            elif kind == 'spin':
                r = rng * (0.6 + 0.5 * p)
                pygame.draw.ellipse(s, col, (sx - r, sy - r * PY, 2 * r, 2 * r * PY), max(1, int(6 * (1 - p))))
            elif kind == 'pillar':
                a = int(200 * (1 - p))
                w = 40 + 40 * p
                lay = pygame.Surface((int(w * 2), 420), pygame.SRCALPHA)
                for i in range(8):
                    pygame.draw.rect(lay, col + (max(0, a - i * 22),), (w - w * (1 - i / 8), 0, w * 2 * (1 - i / 8), 420))
                s.blit(lay, (sx - w, sy - 400), special_flags=pygame.BLEND_RGBA_ADD)

    def jf_draw_sub(self, s):
        if not self.jf_sub:
            return
        name, text, tl = self.jf_sub
        a = min(1.0, tl / 0.6)
        y = H - 196 - (0 if not getattr(self, '_bb', False) else 10)
        txt = f'«{text}»'
        w_ = max(self.F.f['ui'].size(txt)[0], self.F.f['small'].size(name)[0]) + 40
        bg = pygame.Surface((w_, 52), pygame.SRCALPHA)
        bg.fill((0, 0, 0, int(140 * a)))
        s.blit(bg, (W / 2 - w_ / 2, y - 6))
        self.F.blit(s, 'small', name, W / 2, y, (230, 196, 120), 'tc', alpha=255 * a)
        self.F.blit(s, 'ui', txt, W / 2, y + 20, (240, 236, 226), 'tc', alpha=255 * a)

    def jf_draw_dagger(self, s, x, y, sx, sy, a, vx, vy, glows, lights):
        """Daga de luz: tiembla en el aire mientras espera y deja estela al salir."""
        moving = abs(vx) + abs(vy) > 50
        if not moving:
            sx += math.sin(self.t * 50 + x) * 1.2
        ca, sa = math.cos(a), math.sin(a * 1.0)
        L = 20
        tip = (sx + ca * L, sy + sa * L * PY)
        tail = (sx - ca * 8, sy - sa * 8 * PY)
        if moving:
            pygame.draw.line(s, (255, 236, 170), (sx - ca * 46, sy - sa * 46 * PY), tail, 3)
        pygame.draw.polygon(s, (255, 236, 150), [tip, (sx - sa * 4, sy + ca * 4 * PY), tail, (sx + sa * 4, sy - ca * 4 * PY)])
        pygame.draw.line(s, (255, 255, 240), tail, tip, 1)
        glows.append((x, y, 40, (200, 170, 70)))
        lights.append((x, y, 90, (255, 220, 140)))


def _adelta(a, b):
    """Cuánto hay que girar de a a b (por el camino corto)."""
    return (b - a + math.pi) % math.tau - math.pi
