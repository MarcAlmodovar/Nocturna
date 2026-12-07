# -*- coding: utf-8 -*-
"""Modo historia: armas en el cliente (mixin de GameClient).

Anselmo, el herrero de Brezal (su dibujo, su yunque y su menú para reforzar armas), iconos de las esquirlas, la ficha de
cada arma con su historia (inventario y herrero) y los efectos de los movimientos nuevos (server_armas.AR_MOVES).
"""
import math
import random
import pygame
import gfx
import gfx34
import ui
import armas_historia as AH
import personaje as pj
from data import WEAPON_CATS, RARITY_COLORS, move_names, ELEM_COLORS

W, H = 1280, 720
PY = gfx34.PROJ_Y


def _shade(c, k):
    return (max(0, min(255, int(c[0] * k))), max(0, min(255, int(c[1] * k))), max(0, min(255, int(c[2] * k))))


def _beard(s, x, hy, dx, dy, back, ex, hr, k, C):
    """Pelo corto canoso y barba de herrero (Anselmo)."""
    grey = (170, 166, 160)
    pygame.draw.arc(s, C(grey), (x - hr, hy - hr, 2 * hr, 2 * hr), math.pi * 0.85, math.pi * 2.15, max(1, int(2 * k)))
    if not back:
        pts = [(ex - 5 * k, hy + 1 * k), (ex + 5 * k, hy + 1 * k), (ex + 3 * k, hy + 7 * k), (ex, hy + 9 * k), (ex - 3 * k, hy + 7 * k)]
        pygame.draw.polygon(s, C(grey), pts)
        pygame.draw.line(s, C((120, 116, 110)), (ex - 3 * k, hy + 2.5 * k), (ex + 3 * k, hy + 2.5 * k), max(1, int(k)))


ANSELMO_STYLE = dict(skin=(200, 150, 112), bw=1.12, shw=1.12, armw=1.15, armc=(200, 150, 112), handc=(80, 60, 44), legc=(70, 60, 54),
                     bootc=(50, 40, 32), sash=(120, 80, 50), hair_fn=_beard, eyes=(40, 34, 30))
ANSELMO_LINES = {
    'hola': 'Forjaba para la Guardia Gris, en el Castillo. Un día me pidieron grilletes del tamaño de una muñeca de niño. '
            'Desde entonces arreglo lo que la Guardia rompe.',
    'nada': 'Tráeme esquirlas de hierro gris y te dejo esa arma como nueva. Más allá de +5 el hierro gris no aguanta: '
            'necesito el de la Forja de los Juramentos.',
    'hecho': 'Ahí la tienes. Cuídala: el hierro recuerda cómo lo tratan.',
}


def mat_icon(k, size=44):
    """Esquirla: un trozo de metal en bruto, gris o al rojo."""
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    c = AH.MATS[k]['col']
    m = size / 44
    pts = [(10, 30), (16, 12), (26, 8), (34, 18), (32, 32), (22, 36)]
    pts = [(x * m, y * m) for x, y in pts]
    pygame.draw.polygon(s, _shade(c, 0.6), [(x + 2 * m, y + 2 * m) for x, y in pts])
    pygame.draw.polygon(s, c, pts)
    pygame.draw.polygon(s, _shade(c, 1.3), [pts[1], pts[2], (22 * m, 18 * m)])
    pygame.draw.lines(s, _shade(c, 0.5), True, pts, max(1, int(m)))
    if k == 'esquirla_j':
        for x, y in ((18, 24), (26, 20), (24, 30)):
            pygame.draw.circle(s, (255, 220, 120), (x * m, y * m), max(1, int(1.6 * m)))
    return s


class ArmasUI:
    def ar_ui_init(self):
        self.ar_smith = None      # menú de Anselmo abierto: {'sel', 'line', 'conf'}
        self.ar_hit = []
        self.ar_marks = {}        # id de enemigo -> tiempo hasta el que lleva la marca de la deuda

    # ================================================================ objetos
    def ar_item_icon(self, it, size):
        if it['t'] == 'm':
            return mat_icon(it['k'], size)
        return None

    def ar_card_text(self, it):
        if it['t'] == 'm':
            return 'Material de mejora  ·  para el herrero de Brezal'
        if it['t'] == 'w' and WEAPON_CATS.get(it['c'], {}).get('hw'):
            return f"{AH.WEAPONS[it['c']]['fac']}  ·  su historia, en el inventario [Tab]"
        return None

    def ar_weapon_tip(self, s, w, x, y, wmax, attrs, compact=False):
        """Ficha de un arma: daño, requisitos, escalado, ataques, qué hace y su historia. Devuelve la y final."""
        from client import wrap
        F = self.F
        c = WEAPON_CATS[w['c']]
        F.blit(s, 'uib', w['n'], x, y, RARITY_COLORS[w['r']])
        y += 24
        fac = AH.WEAPONS.get(w['c'], {}).get('fac') or ('Arma de jefe' if w['c'].startswith('u_') else 'Catalizador' if c.get('cat') else '')
        F.blit(s, 'tiny', f"{fac}  ·  Daño {w['d']:.0f}  ·  {'Cuerpo a cuerpo' if c['kind'] == 'melee' else 'A distancia'}", x, y, (200, 195, 185))
        y += 18
        req = AH.req_of(w['c'])
        if req:
            xx = x
            F.blit(s, 'tiny', 'Requisitos:', xx, y, (200, 195, 185))
            xx += 74
            for a_, v in req.items():
                ok = attrs.get(a_, 10) >= v
                t_ = f"{pj.ATTR_NAMES[a_]} {v}"
                F.blit(s, 'tiny', t_, xx, y, (210, 205, 195) if ok else (255, 120, 100))
                xx += F.f['tiny'].size(t_)[0] + 12
            y += 16
        F.blit(s, 'tiny', 'Escalado: ' + '  '.join(f"{pj.ATTR_NAMES[a_]} {g}" for a_, g in pj.scaling(w['c']).items()), x, y, (200, 195, 185))
        y += 20
        combo, heavy, art = move_names(w['c'])
        for ln in wrap(f"Combo: {combo}", F.f['tiny'], wmax) + wrap(f"Fuerte: {heavy}   ·   [C] {art}", F.f['tiny'], wmax):
            F.blit(s, 'tiny', ln, x, y, (225, 220, 210))
            y += 15
        hw = AH.WEAPONS.get(w['c'])
        if hw:
            y += 6
            for ln in wrap(hw['desc'], F.f['tiny'], wmax):
                F.blit(s, 'tiny', ln, x, y, (235, 230, 220))
                y += 15
            if not compact:
                y += 6
                for ln in wrap(hw['story'], F.f['tiny'], wmax):
                    F.blit(s, 'tiny', ln, x, y, (170, 164, 152))
                    y += 15
        elif c.get('udesc') and not compact:
            y += 6
            for ln in wrap(c['udesc'], F.f['tiny'], wmax):
                F.blit(s, 'tiny', ln, x, y, (170, 164, 152))
                y += 15
        if w.get('who') and not compact:
            y += 4
            for ln in wrap(w['who'], F.f['tiny'], wmax):
                F.blit(s, 'tiny', ln, x, y, (150, 170, 150))
                y += 15
        return y

    # ================================================================ Anselmo en el mundo
    def ar_npc_items(self, ox, oy):
        out = []
        for kind, x, y in self.me.get('npc2') or []:
            if kind == 'anselmo' and -100 < x - ox < W + 100 and -40 < y - oy < H + 160:
                out.append((y, 4, (lambda s, ox_, oy_, li, gl, x=x, y=y: self.ar_draw_npc(s, x, y, ox_, oy_, li, gl))))
        return out

    def ar_draw_npc(self, s, x, y, ox, oy, lights, glows):
        sx, sy = x - ox, y - oy
        d = math.hypot(self.px - x, self.py - y)
        hit = (self.t % 1.6) < 0.18
        face = math.atan2(self.py - y, self.px - x) if d < 200 else 0.0
        # yunque y forja a su lado
        ax_, ay_ = sx + 26, sy + 2
        gfx34.shadow(s, ax_, ay_ + 3, 16, 5, 90)
        pygame.draw.rect(s, (40, 34, 30), (ax_ - 6, ay_ - 10, 12, 12))
        pygame.draw.polygon(s, (70, 70, 76), [(ax_ - 15, ay_ - 18), (ax_ + 12, ay_ - 18), (ax_ + 18, ay_ - 15), (ax_ + 12, ay_ - 11),
                                              (ax_ - 12, ay_ - 11)])
        pygame.draw.line(s, (120, 120, 128), (ax_ - 15, ay_ - 18), (ax_ + 12, ay_ - 18), 1)
        g = 0.6 + 0.4 * math.sin(self.t * 3)
        pygame.draw.rect(s, (255, int(120 + 80 * g), 40), (ax_ - 6, ay_ - 21, 11, 3))
        lights.append((x + 26, y - 18, 110, (255, 150, 70)))
        if hit and d < 900 and self.rng.random() < 0.5:
            self.parts.burst(x + 26, y - 21, 6, (255, 200, 90), spd=120, life=0.35, size=2)
        gfx34.shadow(s, sx, sy + 2, 12, 4, 90)
        gfx34.draw_humanoid(s, sx, sy, face, (110, 76, 48), (80, 60, 44), '_anselmo', self.t, 1.0, 'martillo',
                            face + (-1.2 if hit else -0.4), False, False, None, styles={'_anselmo': ANSELMO_STYLE})
        if d < 260:
            self.F.blit(s, 'tiny', 'Anselmo, el herrero', sx, sy - 66, (240, 210, 170), 'tc')

    def ar_prompt(self, x, y):
        for kind, nx, ny in self.me.get('npc2') or []:
            if kind == 'anselmo' and (nx - x) ** 2 + (ny - y) ** 2 < 85 ** 2:
                return '[E] Hablar con Anselmo'
        return ''

    # ================================================================ menú del herrero
    def ar_list(self):
        me = self.me
        out = [('w', i, w) for i, w in enumerate(me.get('ws') or []) if w]
        out += [('b', i, w) for i, w in enumerate(me.get('wbag') or []) if w]
        return out

    def ar_open_smith(self):
        first = not getattr(self, 'ar_met', False)
        self.ar_met = True
        self.ar_smith = {'sel': 0, 'line': 'hola' if first else 'nada', 'conf': False}
        self.sfx.play('ui', 0.5)

    def ar_smith_event(self, ev):
        m = self.ar_smith
        lst = self.ar_list()
        if ev.type == pygame.KEYDOWN:
            k = ev.key
            if k in (pygame.K_ESCAPE, pygame.K_e, pygame.K_TAB):
                if m['conf'] and k == pygame.K_ESCAPE:
                    m['conf'] = False
                else:
                    self.ar_smith = None
                return
            if not lst:
                return
            if k in (pygame.K_UP, pygame.K_w):
                m['sel'], m['conf'] = (m['sel'] - 1) % len(lst), False
            elif k in (pygame.K_DOWN, pygame.K_s):
                m['sel'], m['conf'] = (m['sel'] + 1) % len(lst), False
            elif k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.ar_smith_do('forge')
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for r, act in self.ar_hit:
                if r.collidepoint(ev.pos):
                    self.ar_smith_do(act)
                    break
            self.lmb = False

    def ar_smith_do(self, act):
        m = self.ar_smith
        lst = self.ar_list()
        if act == 'close':
            self.ar_smith = None
            return
        if isinstance(act, tuple) and act[0] == 'sel':
            m['sel'], m['conf'] = act[1], False
        elif act == 'forge' and lst:
            where, i, w = lst[m['sel'] % len(lst)]
            ok, _ = self.ar_can_forge(w)
            if not ok:
                self.sfx.play('ui', 0.2)
                return
            if m['conf']:
                self.pending_ev.append(['reforge', where, i])
                m['conf'] = False
                m['line'] = 'hecho'
                self.sfx.play('hit', 0.6)
                return
            m['conf'] = True
        self.sfx.play('ui', 0.4)

    def ar_can_forge(self, w):
        if not w.get('fx'):
            return False, 'Esta arma no se puede reforzar'
        up = w.get('up', 0)
        if up >= AH.MAX_UP:
            return False, 'Ya está al máximo'
        mat, n, runes = AH.up_cost(up)
        mats = self.me.get('mats') or {}
        if mats.get(mat, 0) < n:
            return False, f"Te faltan esquirlas ({AH.MATS[mat]['n'].lower()})"
        if self.me.get('ru', 0) < runes:
            return False, 'No tienes suficientes runas'
        return True, ''

    def ar_draw_smith(self, s, me):
        from client import wrap
        F = self.F
        m = self.ar_smith
        hit = self.ar_hit = []
        mpos = pygame.mouse.get_pos()
        lst = self.ar_list()
        w_, h_ = 1040, 600
        x0, y0 = W / 2 - w_ / 2, H / 2 - h_ / 2
        ui.panel(s, (x0, y0, w_, h_), 242)
        # Anselmo y su fragua
        fr = pygame.Rect(x0 + 18, y0 + 18, 200, 260)
        pygame.draw.rect(s, (30, 22, 18), fr)
        g = 0.7 + 0.3 * math.sin(self.t * 2.5)
        s.set_clip(fr)
        # resplandor de la fragua al fondo, herramientas colgadas y el yunque delante
        for i in range(6):
            pygame.draw.ellipse(s, (int((40 + i * 14) * g), int((20 + i * 7) * g), 10 + i * 2), fr.inflate(-i * 22, -i * 26).move(40, 40))
        for i, (tx, ln) in enumerate(((0.16, 30), (0.3, 24), (0.44, 34))):
            xx = fr.x + fr.w * tx
            pygame.draw.line(s, (90, 86, 84), (xx, fr.y + 8), (xx, fr.y + 8 + ln), 2)
            pygame.draw.rect(s, (110, 106, 104), (xx - 4, fr.y + 8 + ln, 8, 5))
        ax_, ay_ = fr.right - 50, fr.bottom - 30
        pygame.draw.rect(s, (40, 34, 30), (ax_ - 10, ay_ - 4, 20, 26))
        pygame.draw.polygon(s, (70, 70, 76), [(ax_ - 30, ay_ - 16), (ax_ + 22, ay_ - 16), (ax_ + 34, ay_ - 10), (ax_ + 22, ay_ - 4), (ax_ - 26, ay_ - 4)])
        pygame.draw.line(s, (130, 130, 138), (ax_ - 30, ay_ - 16), (ax_ + 22, ay_ - 16), 1)
        pygame.draw.rect(s, (255, int(140 + 60 * g), 50), (ax_ - 14, ay_ - 21, 26, 5))
        hit_t = (self.t % 1.4) < 0.15
        gfx34.draw_humanoid(s, fr.centerx - 30, fr.bottom - 18, 0.15, (110, 76, 48), (80, 60, 44), '_anselmo', self.t, 3.0,
                            'martillo', 0.9 if hit_t else -0.9, False, False, None, styles={'_anselmo': ANSELMO_STYLE})
        if hit_t:
            for _ in range(3):
                aa = random.uniform(-math.pi, 0)
                pygame.draw.circle(s, (255, 220, 120), (ax_ - 2 + math.cos(aa) * random.uniform(6, 20), ay_ - 22 + math.sin(aa) * random.uniform(4, 16)), 2)
        s.set_clip(None)
        pygame.draw.rect(s, _shade(ui.GOLD, 0.7), fr, 1)
        F.blit(s, 'med', 'Anselmo', x0 + 20, fr.bottom + 8, (240, 210, 170))
        F.blit(s, 'small', 'el herrero de Brezal', x0 + 20, fr.bottom + 38, (190, 175, 155))
        yy = fr.bottom + 70
        for ln in wrap('«' + ANSELMO_LINES[m['line']] + '»', F.f['small'], 200):
            F.blit(s, 'small', ln, x0 + 20, yy, (225, 220, 200))
            yy += 19
        # esquirlas que llevas
        mats = me.get('mats') or {}
        my_ = y0 + h_ - 92
        for j, k in enumerate(AH.MATS):
            s.blit(mat_icon(k, 30), (x0 + 20 + j * 100, my_))
            F.blit(s, 'uib', f"x{mats.get(k, 0)}", x0 + 54 + j * 100, my_ + 6, (230, 225, 210))
        # armas
        lx = x0 + 250
        F.blit(s, 'uib', 'Tus armas', lx, y0 + 20, (255, 215, 140))
        if not lst:
            F.blit(s, 'ui', 'No llevas armas.', lx, y0 + 56, (200, 190, 180))
        m['sel'] = min(m['sel'], max(0, len(lst) - 1))
        for j, (where, i, w) in enumerate(lst[:9]):
            r = pygame.Rect(lx, y0 + 50 + j * 52, 320, 46)
            sel = j == m['sel']
            hov = r.collidepoint(mpos)
            pygame.draw.rect(s, (44, 38, 30) if sel or hov else (20, 18, 24), r, border_radius=4)
            pygame.draw.rect(s, RARITY_COLORS[w['r']] if sel else _shade(ui.GOLD, 0.5), r, 1 + sel, border_radius=4)
            s.blit(gfx.weapon_icon(w['c'], 40, w['r'], w['e']), (r.x + 4, r.y + 3))
            F.blit(s, 'small', w['n'], r.x + 52, r.y + 5, RARITY_COLORS[w['r']])
            F.blit(s, 'tiny', ('En la mano ' + str(i + 1)) if where == 'w' else 'En la bolsa', r.x + 52, r.y + 26, (170, 165, 155))
            hit.append((r, ('sel', j)))
        if lst:
            where, i, w = lst[m['sel']]
            dx = x0 + 600
            up = w.get('up', 0)
            yy = self.ar_weapon_tip(s, w, dx, y0 + 20, 410, (me.get('pc') or {'a': {}})['a'], compact=True)
            yy = max(yy + 16, y0 + 300)
            ok, why = self.ar_can_forge(w)
            if w.get('fx') and up < AH.MAX_UP:
                mat, n, runes = AH.up_cost(up)
                c = WEAPON_CATS[w['c']]
                base = c['dmg'] if not c.get('cat') else 10.0
                F.blit(s, 'uib', f"+{up}  →  +{up + 1}", dx, yy, (255, 230, 170))
                F.blit(s, 'ui', f"Daño {w['d']:.0f}  →  {base * AH.up_mult(up + 1):.0f}", dx + 150, yy, (150, 240, 160))
                yy += 34
                s.blit(mat_icon(mat, 30), (dx, yy - 4))
                have = mats.get(mat, 0)
                F.blit(s, 'small', f"{AH.MATS[mat]['n']}  {have}/{n}", dx + 36, yy, (220, 215, 205) if have >= n else (255, 120, 100))
                F.blit(s, 'small', f"◈ {runes}", dx + 330, yy, (255, 214, 120) if me.get('ru', 0) >= runes else (255, 120, 100))
                yy += 40
                r = pygame.Rect(dx, yy, 240, 42)
                hov = r.collidepoint(mpos)
                pygame.draw.rect(s, (60, 44, 28) if hov and ok else (24, 20, 22), r, border_radius=5)
                pygame.draw.rect(s, (255, 200, 120) if ok else (90, 80, 70), r, 1 + (hov and ok), border_radius=5)
                txt = '¿Seguro? Pulsa otra vez' if m['conf'] else 'Reforzar  [Enter]'
                F.blit(s, 'ui', txt, r.centerx, r.centery, (250, 235, 200) if ok else (120, 110, 100), 'c')
                if ok:
                    hit.append((r, 'forge'))
                else:
                    F.blit(s, 'small', why, dx + 254, yy + 12, (255, 150, 130))
            else:
                F.blit(s, 'ui', why if not ok else '', dx, yy, (200, 190, 170))
        r = pygame.Rect(x0 + 20, y0 + h_ - 52, 140, 36)
        pygame.draw.rect(s, (22, 19, 26), r, border_radius=4)
        pygame.draw.rect(s, _shade(ui.GOLD, 0.6), r, 1, border_radius=4)
        F.blit(s, 'ui', 'Irse', r.centerx, r.centery, (240, 230, 210), 'c')
        hit.append((r, 'close'))
        F.blit(s, 'tiny', '↑↓ arma   [Enter] reforzar (dos veces para confirmar)   [Esc] irse', W / 2, y0 + h_ - 18, (160, 150, 140), 'tc')

    # ================================================================ efectos
    def ar_event(self, ev):
        _, kind, x, y, a, b, pid = ev[:7]
        P = self.parts
        if kind == 'imbue':
            col = ELEM_COLORS.get(a, (255, 200, 120))
            P.burst(x, y - 24, 26, col, spd=80, life=0.9, size=3)
            self.sfx.play('fire' if a == 'fuego' else 'cast', 0.5)
        elif kind == 'penitencia':
            P.burst(x, y - 20, 22, (200, 30, 30), spd=110, life=0.7, size=3)
            self.sfx.play('hit', 0.6)
        elif kind == 'deuda':
            self.ar_marks[a] = self.t + 20
            P.burst(x, y - 30, 10, (255, 210, 90), spd=60, life=0.6, size=2)
        elif kind == 'cobro':
            P.burst(x, y - 20, 30, (255, 210, 90), spd=140, life=0.9, size=3)
            self.sfx.play('coin' if 'coin' in getattr(self.sfx, 'sounds', {}) else 'pick', 0.6)
        elif kind == 'humo':
            for _ in range(40):
                aa = random.uniform(0, math.tau)
                rr = random.uniform(0, 70)
                g_ = random.randint(70, 120)
                P.add(x + math.cos(aa) * rr, y + math.sin(aa) * rr * PY - 10, math.cos(aa) * 30, -random.uniform(10, 40), 1.6, 10, (g_, g_, g_ + 6), 0)
            self.sfx.play('swing', 0.5)
        elif kind == 'juramento':
            P.burst(x, y - 26, 20, (240, 240, 255), spd=120, life=0.6, size=2)
            self.sfx.play('cast', 0.5)
        elif kind == 'hierbas':
            for _ in range(18):
                aa = random.uniform(0, math.tau)
                P.add(x + math.cos(aa) * 20, y - 20 + math.sin(aa) * 10, math.cos(aa) * 30, -random.uniform(20, 50), 1.1, 3,
                      random.choice(((110, 170, 80), (150, 200, 100), (90, 140, 70))), 1)
            self.sfx.play('heal', 0.4)
        elif kind == 'forja':
            P.burst(x + 26, y - 20, 40, (255, 200, 90), spd=200, life=0.6, size=3)
            self.shake = max(self.shake, 3)
            self.sfx.play('hit', 0.8)
        return True

    def ar_draw_marks(self, s, ox, oy):
        """Marca de la deuda (Estoque del cobrador) sobre los enemigos marcados."""
        if not self.ar_marks:
            return
        for eid, until in list(self.ar_marks.items()):
            v = self.ents.get(eid)
            if v is None or self.t > until:
                del self.ar_marks[eid]
                continue
            sx, sy = v.x - ox, v.y - oy - 54
            b = 2 * math.sin(self.t * 4)
            pygame.draw.circle(s, (120, 90, 30), (sx, sy + b), 7)
            pygame.draw.circle(s, (255, 214, 110), (sx, sy + b), 6)
            pygame.draw.circle(s, (180, 140, 50), (sx, sy + b), 6, 1)
            self.F.blit(s, 'tiny', '◈', sx, sy + b - 7, (120, 80, 20), 'tc')
