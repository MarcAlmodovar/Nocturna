# -*- coding: utf-8 -*-
"""Modo historia: magia en el cliente (mixin de GameClient).

PM y hechizo elegido en el HUD, pestañas de la gracia (memorizar hechizos y repartir frascos), Mirla (su dibujo y su menú
de almas), iconos de hechizos y almas, proyectiles y efectos de los hechizos.
"""
import math
import random
import pygame
import gfx
import gfx34
import ui
import magia as M
import personaje as pj
from data import WEAPON_CATS, RARITY_COLORS, move_names

W, H = 1280, 720
PY = gfx34.PROJ_Y
BLUE = (90, 150, 255)

MIRLA_STYLE = dict(helm='capucha', head=(74, 92, 60), skin=(214, 172, 140), bw=0.95, shw=0.95, armw=0.9, armc=(92, 112, 74),
                   handc=(214, 172, 140), legc=(70, 62, 52), bootc=(58, 46, 36), cape=(64, 82, 54), robe=True, sash=(150, 110, 60),
                   eyes=(40, 60, 40))
MIRLA_LINES = {
    'hola': '¿Hueles eso? No es sangre. Es alma. Los Primeros hicieron a Manolo con las suyas; yo solo sé hacerlo con almas pequeñas.',
    'nada': 'Tráeme el alma de algo grande que haya caído a tus pies. Cada alma recuerda cómo luchaba su dueño, y yo puedo darle esa forma.',
    'almas': 'Trae, deja que la escuche... Sí. Recuerda cada golpe. Elige qué forma quieres que tome.',
    'hecho': 'Ya está. No le cuentes a nadie de dónde ha salido: en Solmeria queman por menos.',
    'don': 'Espera. Mírame. Eso que llevas dentro no es un alma... Es un Resquicio, y no te está pudriendo. Eso no puede '
           'ser. Los Primeros decían que solo la sangre de Manolo... No. Olvida lo que he dicho.',
    'ciervo': 'Esta alma no es de un hombre: es del bosque. Los Primeros dejaron a ese ciervo guardando la linde... Lo siento '
              'por él. Pero ya que la traes, que sirva para algo.',
}


def _shade(c, k):
    return (max(0, min(255, int(c[0] * k))), max(0, min(255, int(c[1] * k))), max(0, min(255, int(c[2] * k))))


_icons = {}


def spell_icon(key, size=44):
    """Icono de un hechizo: un sello redondo con el dibujo de su familia."""
    ck = ('sp', key, size)
    if ck in _icons:
        return _icons[ck]
    sp = M.SPELLS[key]
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    c = sp['col']
    cx = cy = size / 2
    R = size / 2 - 2
    for i in range(6):
        pygame.draw.circle(s, _shade(c, 0.12 + 0.05 * i) + (255,), (cx, cy), R * (1 - i * 0.06))
    pygame.draw.circle(s, _shade(c, 0.9) + (255,), (cx, cy), R, 2)
    k = size / 44
    fam = sp['fam']
    L = lambda pts, w=2, col=c: pygame.draw.lines(s, col, False, [(cx + x * k, cy + y * k) for x, y in pts], max(1, int(w * k)))
    if fam == 'estrella':
        pts = []
        for i in range(10):
            r = 13 if i % 2 == 0 else 5
            a = -math.pi / 2 + i * math.pi / 5
            pts.append((cx + math.cos(a) * r * k, cy + math.sin(a) * r * k))
        pygame.draw.polygon(s, (235, 245, 255), pts)
        if key == 'lluvia':
            for dx, dy in ((-12, 10), (11, 9), (0, 14)):
                pygame.draw.circle(s, (220, 235, 255), (cx + dx * k, cy + dy * k), max(1, int(2 * k)))
        if key == 'rayo_lentes':
            pygame.draw.circle(s, (255, 255, 255), (cx, cy), int(5 * k))
            pygame.draw.circle(s, c, (cx, cy), int(16 * k), max(1, int(k)))
        if key == 'gran_saeta':
            pygame.draw.circle(s, (255, 255, 255), (cx, cy), int(4 * k))
    elif fam == 'luna':
        pygame.draw.circle(s, (230, 240, 255), (cx, cy), int(13 * k))
        pygame.draw.circle(s, _shade(c, 0.25), (cx + 6 * k, cy - 3 * k), int(12 * k))
    elif fam == 'hielo':
        for i in range(3):
            a = i * math.pi / 3
            L([(math.cos(a) * -13, math.sin(a) * -13), (math.cos(a) * 13, math.sin(a) * 13)], 2, (230, 250, 255))
    elif fam == 'cura':
        if key == 'diezmo':
            for sg in (-1, 1):
                pts = [(sg * (4 + 10 * math.sin(u / 8 * 2.4)), -12 + 22 * u / 8) for u in range(9)]
                L(pts, 3, (240, 90, 80))
        else:
            pts = [(cx, cy - 14 * k), (cx + 9 * k, cy + 2 * k), (cx + 6 * k, cy + 10 * k), (cx, cy + 13 * k), (cx - 6 * k, cy + 10 * k),
                   (cx - 9 * k, cy + 2 * k)]
            pygame.draw.polygon(s, (255, 220, 130), pts)
            pygame.draw.polygon(s, (255, 250, 220), [(cx, cy - 4 * k), (cx + 4 * k, cy + 6 * k), (cx - 4 * k, cy + 6 * k)])
    elif fam == 'lanza':
        if key == 'dagas_heraldo':
            for o in (-8, 0, 8):
                L([(o - 3, 12), (o + 3, -12)], 3, (255, 230, 140))
        else:
            L([(-12, 12), (12, -12)], 3, (255, 230, 140))
            pygame.draw.polygon(s, (255, 250, 220), [(cx + 14 * k, cy - 14 * k), (cx + 5 * k, cy - 11 * k), (cx + 11 * k, cy - 5 * k)])
    elif fam == 'onda':
        for r in (5, 10, 15):
            pygame.draw.circle(s, (255, 240, 190), (cx, cy), int(r * k), max(1, int(k)))
    elif fam == 'filo':
        L([(-10, 12), (10, -12)], 3, (230, 230, 240))
        L([(-6, 2), (2, 10)], 2, (255, 220, 120))
        for dx, dy in ((8, -2), (-2, -10), (12, 6)):
            pygame.draw.circle(s, (255, 240, 170), (cx + dx * k, cy + dy * k), max(1, int(1.6 * k)))
    elif fam == 'juicio':
        for o in (-8, 0, 8):
            pygame.draw.rect(s, (255, 230, 150), (cx + (o - 2) * k, cy - 14 * k, 4 * k, 26 * k))
    elif fam == 'fuego':
        pts = [(cx, cy - 15 * k), (cx + 9 * k, cy + 3 * k), (cx + 4 * k, cy + 13 * k), (cx - 4 * k, cy + 13 * k), (cx - 9 * k, cy + 3 * k)]
        pygame.draw.polygon(s, (255, 140, 50), pts)
        pygame.draw.polygon(s, (255, 230, 130), [(cx, cy - 4 * k), (cx + 4 * k, cy + 10 * k), (cx - 4 * k, cy + 10 * k)])
    _icons[ck] = s
    return s


def soul_icon(key, size=44, t=0.0):
    """Icono de un alma de jefe: una llama redonda con hebras que giran."""
    ck = ('so', key, size, int(t * 8) % 16)
    if ck in _icons:
        return _icons[ck]
    c = M.SOULS[key]['col']
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    cx, cy = size / 2, size / 2 + 2
    k = size / 44
    for i in range(8):
        pygame.draw.circle(s, c + (18 + i * 10,), (cx, cy), (16 - i * 1.6) * k)
    pygame.draw.circle(s, (255, 255, 255, 230), (cx, cy), 4 * k)
    ph = (int(t * 8) % 16) / 16 * math.tau
    for j in range(3):
        a0 = ph + j * math.tau / 3
        pts = [(cx + math.cos(a0 + u * 0.35) * (6 + u * 1.6) * k, cy + math.sin(a0 + u * 0.35) * (6 + u * 1.6) * k - u * 0.8 * k) for u in range(8)]
        pygame.draw.lines(s, _shade(c, 1.3) + (220,), False, pts, max(1, int(1.5 * k)))
    _icons[ck] = s
    return s


def catalyst_info(cat):
    c = M.CATALYSTS[cat]
    return f"{M.SCHOOL_NAME[c['school']]}s · Potencia {c['pot']}"


class MagiaUI:
    def mg_ui_init(self):
        self.mg_mirla = None        # menú de Mirla abierto: {'sel', 'opt', 'line'}
        self.mg_fx = []
        self.mg_hit = []

    # ================================================================ HUD
    def mg_draw_fp_bar(self, s, me, bx, by, bw):
        mfp = max(1, me.get('mfp', 1))
        f = me.get('fp', 0) / mfp
        pygame.draw.rect(s, (12, 16, 32), (bx, by, bw * 0.85, 6))
        pygame.draw.rect(s, BLUE, (bx, by, int(bw * 0.85 * max(0, f)), 6))
        pygame.draw.rect(s, (40, 60, 110), (bx, by, bw * 0.85, 6), 1)

    def mg_draw_hud(self, s, me, x0, y0, sz):
        """A la izquierda de la barra: el hechizo elegido (X) y los frascos azules (B)."""
        F = self.F
        att = me.get('att') or []
        gap = 6
        bx = x0 - 22 - 2 * (sz + gap)
        ui.panel(s, (bx - 8, y0 - 10, 2 * (sz + gap) + 10, sz + 20), 180)
        # hechizo
        r = pygame.Rect(bx, y0, sz, sz)
        pygame.draw.rect(s, (24, 22, 30), r)
        ws = me.get('ws') or []
        cw = ws[me.get('sl', 0)] if me.get('sl', 0) < len(ws) else None
        holding = bool(cw) and cw['c'] in M.CATALYSTS
        if att:
            key = att[me.get('spi', 0) % len(att)]
            sp = M.SPELLS[key]
            ic = spell_icon(key, sz - 6)
            if not holding or M.CATALYSTS.get(cw['c'], {}).get('school') != sp['school']:
                ic = ic.copy()
                ic.set_alpha(90)
            s.blit(ic, (r.x + 3, r.y + 3))
            pygame.draw.rect(s, sp['col'] if holding else (80, 76, 80), r, 2)
            F.blit(s, 'tiny', str(sp['fp']), r.right - 3, r.bottom - 15, (150, 190, 255) if me.get('fp', 0) >= sp['fp'] else (255, 120, 110), 'tr')
            if holding:
                F.blit(s, 'tiny', sp['n'], r.centerx, r.y - 16, (200, 215, 255), 'tc')
            if len(att) > 1:
                F.blit(s, 'tiny', f"{me.get('spi', 0) % len(att) + 1}/{len(att)}", r.x + sz - 3, r.y + 1, (200, 200, 220), 'tr')
        else:
            pygame.draw.rect(s, (60, 56, 60), r, 1)
        F.blit(s, 'tiny', 'X', r.x + 3, r.y + 1, (230, 220, 200))
        # frasco azul
        r2 = pygame.Rect(bx + sz + gap, y0, sz, sz)
        pygame.draw.rect(s, (24, 22, 30), r2)
        n = me.get('bfl', 0)
        self.mg_flask_icon(s, r2.centerx, r2.centery + 2, sz / 52, n > 0)
        pygame.draw.rect(s, BLUE if n > 0 else (70, 66, 70), r2, 2)
        F.blit(s, 'tiny', 'B', r2.x + 3, r2.y + 1, (230, 220, 200))
        F.blit(s, 'uib', f"{n}/{me.get('fbl', 0)}", r2.right - 3, r2.bottom - 20, (220, 235, 255), 'tr')

    def mg_flask_icon(self, s, cx, cy, k, full=True):
        col = (80, 140, 255) if full else (60, 60, 70)
        pygame.draw.rect(s, (200, 190, 170), (cx - 3 * k, cy - 17 * k, 6 * k, 6 * k))
        pygame.draw.circle(s, (40, 40, 50), (cx, cy + 2 * k), 12 * k)
        pygame.draw.circle(s, col, (cx, cy + 3 * k), 10 * k)
        pygame.draw.circle(s, (230, 240, 255), (cx - 4 * k, cy - 2 * k), 2.5 * k)

    # ================================================================ objetos
    def mg_item_icon(self, it, size):
        if it['t'] == 'h':
            return spell_icon(it['k'], size)
        if it['t'] == 'o':
            return soul_icon(it['k'], size, self.t)
        return None

    def mg_card_text(self, it):
        if it['t'] == 'h':
            sp = M.SPELLS[it['k']]
            return f"{M.SCHOOL_NAME[sp['school']]} aprendido  ·  se memoriza en una gracia"
        if it['t'] == 'o':
            return 'Alma de jefe  ·  llévasela a Mirla, en Brezal'
        if it['t'] == 'w' and it['c'] in M.CATALYSTS:
            return f"Catalizador  ·  {catalyst_info(it['c'])}"
        return None

    # ================================================================ gracia: memorizar y repartir frascos
    def mg_grace_button(self, s, r, text, act, sel=False, on=True, font='ui'):
        r = pygame.Rect(r)
        hov = r.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(s, (54, 44, 30) if (hov or sel) and on else (22, 19, 26), r, border_radius=4)
        pygame.draw.rect(s, (255, 220, 150) if (hov or sel) and on else _shade(ui.GOLD, 0.6), r, 1 + int(hov or sel), border_radius=4)
        if text:
            self.F.blit(s, font, text, r.centerx, r.centery, (250, 240, 215) if on else (110, 100, 95), 'c')
        if on:
            self.st_g_hit.append((r, act))

    def mg_grace_list(self):
        return list(self.me.get('sps') or [])

    def mg_grace_do(self, act):
        """Acciones de las pestañas de magia de la gracia. Devuelve True si la ha tratado."""
        g = self.st_g
        me = self.me
        if act == 'mem':
            g['tab'], g['sel'], g['scroll'] = 'mem', 0, 0
        elif act == 'fl':
            g['tab'], g['sel'] = 'fl', 0
            g['blue'] = me.get('fbl', 0)
        elif isinstance(act, tuple) and act[0] == 'att':
            att = list(me.get('att') or [])
            key = act[1]
            if key in att:
                att.remove(key)
            else:
                used = sum(M.SPELLS[k]['sl'] for k in att)
                if used + M.SPELLS[key]['sl'] > me.get('msl', 2):
                    self.notify('No te queda memoria: quita otro hechizo antes', (255, 160, 140))
                    self.sfx.play('ui', 0.2)
                    return True
                att.append(key)
            me['att'] = att
            self.pending_ev.append(['attune', att])
        elif isinstance(act, tuple) and act[0] == 'blue':
            g['blue'] = max(0, min(me.get('mfl', 0), g.get('blue', 0) + act[1]))
        elif act == 'fl_ok':
            self.pending_ev.append(['fsplit', g.get('blue', 0)])
            self.sfx.play('grace', 0.5)
            g['tab'], g['sel'] = 'menu', 0
            return True
        else:
            return False
        self.sfx.play('ui', 0.4)
        return True

    def mg_grace_key(self, k):
        g = self.st_g
        if g['tab'] == 'mem':
            lst = self.mg_grace_list()
            if not lst:
                return
            if k in (pygame.K_UP, pygame.K_w):
                g['sel'] = (g['sel'] - 1) % len(lst)
            elif k in (pygame.K_DOWN, pygame.K_s):
                g['sel'] = (g['sel'] + 1) % len(lst)
            elif k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.mg_grace_do(('att', lst[g['sel']]))
        elif g['tab'] == 'fl':
            if k in (pygame.K_LEFT, pygame.K_a):
                self.mg_grace_do(('blue', -1))
            elif k in (pygame.K_RIGHT, pygame.K_d):
                self.mg_grace_do(('blue', 1))
            elif k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.mg_grace_do('fl_ok')

    def mg_draw_grace(self, s, me, x0, y0, w_, h_):
        F = self.F
        g = self.st_g
        mpos = pygame.mouse.get_pos()
        if g['tab'] == 'mem':
            lst = self.mg_grace_list()
            att = me.get('att') or []
            used = sum(M.SPELLS[k]['sl'] for k in att)
            msl = me.get('msl', 2)
            F.blit(s, 'small', 'Memoriza los hechizos que quieras llevar. Cuantos más puntos de Mente, más memoria.', W / 2, y0 + 58,
                   (210, 200, 180), 'tc')
            # memoria
            F.blit(s, 'uib', 'Memoria', x0 + 30, y0 + 86, (255, 215, 140))
            for i in range(msl):
                c = (150, 190, 255) if i < used else (50, 54, 70)
                pygame.draw.circle(s, c, (x0 + 120 + i * 22, y0 + 96), 7)
                pygame.draw.circle(s, (200, 210, 240), (x0 + 120 + i * 22, y0 + 96), 7, 1)
            F.blit(s, 'small', f"{used}/{msl}", x0 + 128 + msl * 22, y0 + 88, (220, 215, 205))
            if not lst:
                F.blit(s, 'ui', 'Aún no conoces ningún hechizo.', x0 + 30, y0 + 140, (200, 190, 180))
                F.blit(s, 'small', 'Se encuentran por el mundo: en ruinas, capillas, torres... Mirla, en Brezal, puede sacarlos de un alma.',
                       x0 + 30, y0 + 170, (170, 165, 155))
            g['sel'] = min(g['sel'], max(0, len(lst) - 1))
            if g['sel'] < g['scroll']:
                g['scroll'] = g['sel']
            elif g['sel'] >= g['scroll'] + 8:
                g['scroll'] = g['sel'] - 7
            pc = me.get('pc') or {'a': {}}
            for j, key in enumerate(lst[g['scroll']:g['scroll'] + 8]):
                i = j + g['scroll']
                sp = M.SPELLS[key]
                r = pygame.Rect(x0 + 24, y0 + 122 + j * 50, 400, 44)
                if r.collidepoint(mpos):
                    g['sel'] = i
                self.mg_grace_button(s, r, '', ('att', key), g['sel'] == i)
                s.blit(spell_icon(key, 36), (r.x + 6, r.y + 4))
                on = key in att
                F.blit(s, 'ui', sp['n'], r.x + 52, r.y + 4, (250, 235, 200) if on else (190, 182, 170))
                miss = M.meets(pc['a'], sp['req'])
                F.blit(s, 'tiny', f"{M.SCHOOL_NAME[sp['school']]}  ·  {sp['fp']} PM  ·  {sp['sl']} hueco{'s' if sp['sl'] > 1 else ''}",
                       r.x + 52, r.y + 25, (255, 150, 130) if miss else (170, 175, 200))
                pygame.draw.rect(s, (24, 22, 30), (r.right - 34, r.y + 11, 22, 22))
                pygame.draw.rect(s, (200, 190, 150), (r.right - 34, r.y + 11, 22, 22), 1)
                if on:
                    pygame.draw.lines(s, (150, 230, 160), False, [(r.right - 30, r.y + 22), (r.right - 24, r.y + 29), (r.right - 15, r.y + 14)], 3)
            # detalle
            if lst:
                key = lst[g['sel']]
                sp = M.SPELLS[key]
                dx = x0 + 450
                s.blit(spell_icon(key, 64), (dx, y0 + 122))
                F.blit(s, 'med', sp['n'], dx + 76, y0 + 124, sp['col'])
                F.blit(s, 'small', M.SCHOOL_NAME[sp['school']] + ('  ·  con bastón' if sp['school'] == 'h' else '  ·  con sello'),
                       dx + 76, y0 + 158, (200, 195, 185))
                yy = y0 + 200
                req = '   '.join(f"{pj.ATTR_NAMES[a]} {v}" for a, v in sp['req'].items())
                miss = M.meets(pc['a'], sp['req'])
                F.blit(s, 'ui', f"Coste: {sp['fp']} PM      Requisitos: {req}", dx, yy, (255, 150, 130) if miss else (220, 215, 205))
                from client import wrap
                yy += 34
                for ln in wrap(sp['desc'], F.f['ui'], 400):
                    F.blit(s, 'ui', ln, dx, yy, (235, 230, 220))
                    yy += 22
                yy += 12
                for ln in wrap(sp['story'], F.f['small'], 400):
                    F.blit(s, 'small', ln, dx, yy, (175, 168, 155))
                    yy += 19
            self.mg_grace_button(s, (x0 + 24, y0 + h_ - 62, 140, 36), 'Volver', 'back')
            F.blit(s, 'tiny', '↑↓ elegir   [Enter] / clic memorizar u olvidar   [Esc] Volver', W / 2, y0 + h_ - 18, (160, 150, 140), 'tc')
            return
        # repartir frascos
        tot = me.get('mfl', 0)
        blue = g.get('blue', me.get('fbl', 0))
        red = tot - blue
        F.blit(s, 'small', 'Reparte tus frascos: los rojos curan vida y los azules devuelven puntos de magia.', W / 2, y0 + 58,
               (210, 200, 180), 'tc')
        cx = W / 2
        yy = y0 + 150
        sz = 54
        x_ = cx - (tot * (sz + 8)) / 2
        for i in range(tot):
            r = pygame.Rect(x_ + i * (sz + 8), yy, sz, sz)
            pygame.draw.rect(s, (24, 22, 30), r)
            isb = i >= red
            if isb:
                self.mg_flask_icon(s, r.centerx, r.centery + 2, 1.0, True)
            else:
                k = 1.0
                pygame.draw.rect(s, (200, 190, 170), (r.centerx - 3 * k, r.centery - 15 * k, 6 * k, 6 * k))
                pygame.draw.circle(s, (40, 40, 50), (r.centerx, r.centery + 4), 12)
                pygame.draw.circle(s, (220, 70, 60), (r.centerx, r.centery + 5), 10)
                pygame.draw.circle(s, (255, 220, 210), (r.centerx - 4, r.centery), 2.5)
            pygame.draw.rect(s, BLUE if isb else (220, 80, 70), r, 2)
        F.blit(s, 'med', f"{red} de vida", cx - 180, yy + 90, (240, 120, 110), 'tc')
        F.blit(s, 'med', f"{blue} de PM", cx + 180, yy + 90, (140, 180, 255), 'tc')
        self.mg_grace_button(s, (cx - 60, yy + 86, 44, 36), '◀', ('blue', -1), on=blue > 0)
        self.mg_grace_button(s, (cx + 16, yy + 86, 44, 36), '▶', ('blue', 1), on=blue < tot)
        st = me.get('stats', {})
        F.blit(s, 'small', f"Cada uno cura un {st.get('flask', 0.45) * 100:.0f}% de la vida", cx - 180, yy + 130, (200, 190, 180), 'tc')
        F.blit(s, 'small', f"Cada uno devuelve {M.blue_amount(me.get('mfp', 50))} PM", cx + 180, yy + 130, (190, 200, 230), 'tc')
        F.blit(s, 'small', 'Encontrar más frascos (o reforzarlos) es cosa del camino: aquí solo decides cómo repartirlos.', cx, yy + 190,
               (165, 158, 148), 'tc')
        self.mg_grace_button(s, (cx - 130, y0 + h_ - 110, 260, 44), 'Confirmar  [Enter]', 'fl_ok', on=blue != me.get('fbl', 0))
        self.mg_grace_button(s, (x0 + 24, y0 + h_ - 62, 140, 36), 'Volver', 'back')
        F.blit(s, 'tiny', '◀▶ repartir   [Enter] Confirmar   [Esc] Volver', W / 2, y0 + h_ - 18, (160, 150, 140), 'tc')

    # ================================================================ Mirla
    def mg_npc_items(self, ox, oy):
        """Mirla para dibujarla en orden con lo demás."""
        out = []
        for kind, x, y in self.me.get('npc') or []:
            if kind == 'mirla' and -80 < x - ox < W + 80 and -40 < y - oy < H + 160:
                out.append((y, 4, (lambda s, ox_, oy_, li, gl, x=x, y=y: self.mg_draw_mirla_npc(s, x, y, ox_, oy_, li))))
        return out

    def mg_draw_mirla_npc(self, s, x, y, ox, oy, lights):
        sx, sy = x - ox, y - oy
        d = math.hypot(self.px - x, self.py - y)
        face = math.atan2(self.py - y, self.px - x) if d < 260 else math.pi / 2 + 0.3 * math.sin(self.t * 0.4)
        # su cesta de hierbas
        bx, by = sx + 18, sy + 4
        gfx34.shadow(s, bx, by + 2, 11, 4, 80)
        pygame.draw.ellipse(s, (110, 80, 44), (bx - 10, by - 10, 20, 12))
        pygame.draw.rect(s, (130, 94, 52), (bx - 9, by - 4, 18, 8))
        for i, c in enumerate(((90, 150, 70), (130, 170, 80), (170, 110, 160))):
            pygame.draw.circle(s, c, (bx - 5 + i * 5, by - 8), 3)
        pygame.draw.arc(s, (100, 72, 40), (bx - 8, by - 20, 16, 18), 0, math.pi, 2)
        gfx34.shadow(s, sx, sy + 2, 11, 4, 90)
        gfx34.draw_humanoid(s, sx, sy, face, (92, 112, 74), (190, 160, 90), '_mirla', self.t, 1.0, None, None, False, False, None,
                            styles={'_mirla': MIRLA_STYLE})
        lights.append((x, y, 140, (220, 230, 180)))
        if d < 260:
            self.F.blit(s, 'tiny', 'Mirla, la herbolaria', sx, sy - 66, (220, 230, 190), 'tc')

    def mg_prompt(self, x, y):
        for kind, nx, ny in self.me.get('npc') or []:
            if kind == 'mirla' and (nx - x) ** 2 + (ny - y) ** 2 < 85 ** 2:
                return '[E] Hablar con Mirla'
        return ''

    def mg_open_mirla(self):
        souls = self.me.get('bsouls') or []
        first = not getattr(self, 'mg_met', False)
        self.mg_met = True
        line = 'hola' if first else ('almas' if souls else 'nada')
        if not first and 'ciervo' in souls:
            line = 'ciervo'
        if (self.me.get('dn') or []) and not getattr(self, 'mg_don_said', False):
            line = 'don'                # la primera vez que la ves con un Don dentro
            self.mg_don_said = True
        self.mg_mirla = {'sel': 0, 'opt': 0, 'line': line, 'conf': None}
        self.sfx.play('ui', 0.5)

    def mg_mirla_event(self, ev):
        m = self.mg_mirla
        souls = self.me.get('bsouls') or []
        if ev.type == pygame.KEYDOWN:
            k = ev.key
            if k in (pygame.K_ESCAPE, pygame.K_e, pygame.K_TAB):
                if m['conf'] is not None and k == pygame.K_ESCAPE:
                    m['conf'] = None
                else:
                    self.mg_mirla = None
                return
            if not souls:
                return
            if k in (pygame.K_UP, pygame.K_w):
                m['sel'] = (m['sel'] - 1) % len(souls)
                m['conf'] = None
            elif k in (pygame.K_DOWN, pygame.K_s):
                m['sel'] = (m['sel'] + 1) % len(souls)
                m['conf'] = None
            elif k in (pygame.K_LEFT, pygame.K_a):
                m['opt'] = (m['opt'] - 1) % 3
                m['conf'] = None
            elif k in (pygame.K_RIGHT, pygame.K_d):
                m['opt'] = (m['opt'] + 1) % 3
                m['conf'] = None
            elif k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.mg_mirla_do(('pick', m['opt']))
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for r, act in self.mg_hit:
                if r.collidepoint(ev.pos):
                    self.mg_mirla_do(act)
                    break
            self.lmb = False

    def mg_mirla_do(self, act):
        m = self.mg_mirla
        souls = self.me.get('bsouls') or []
        if act == 'close':
            self.mg_mirla = None
            return
        if act[0] == 'soul':
            m['sel'], m['conf'] = act[1], None
        elif act[0] == 'pick' and souls:
            if m['conf'] == act[1] and m['opt'] == act[1]:
                opt = act[1]
                self.pending_ev.append(['soul', m['sel'] % len(souls), 'runas' if opt == 2 else opt])
                m['line'] = 'hecho'
                m['conf'] = None
                m['sel'] = 0
                self.sfx.play('grace', 0.7)
                return
            m['opt'], m['conf'] = act[1], act[1]
        self.sfx.play('ui', 0.4)

    def mg_draw_mirla(self, s, me):
        """Menú de Mirla: lo que dice, tus almas y en qué puede convertirlas."""
        F = self.F
        m = self.mg_mirla
        hit = self.mg_hit = []
        mpos = pygame.mouse.get_pos()
        souls = me.get('bsouls') or []
        w_, h_ = 1000, 580
        x0, y0 = W / 2 - w_ / 2, H / 2 - h_ / 2
        ui.panel(s, (x0, y0, w_, h_), 242)
        # Mirla de cuerpo entero
        fr = pygame.Rect(x0 + 18, y0 + 18, 200, 260)
        pygame.draw.rect(s, (26, 32, 22), fr)
        for i in range(6):
            pygame.draw.ellipse(s, (34 + i * 6, 44 + i * 7, 28 + i * 4), fr.inflate(-i * 26, -i * 30).move(0, 20))
        self.mg_draw_portrait_props(s, fr)
        gfx34.draw_humanoid(s, fr.centerx, fr.bottom - 22, math.pi / 2 + 0.2 * math.sin(self.t * 0.5), (92, 112, 74), (190, 160, 90), '_mirla',
                            self.t, 3.6, None, None, False, False, None, styles={'_mirla': MIRLA_STYLE})
        pygame.draw.rect(s, _shade(ui.GOLD, 0.7), fr, 1)
        F.blit(s, 'med', 'Mirla', x0 + 20, fr.bottom + 8, (220, 235, 190))
        F.blit(s, 'small', 'la herbolaria de los Descendientes', x0 + 20, fr.bottom + 38, (180, 190, 160))
        from client import wrap
        yy = fr.bottom + 70
        for ln in wrap('«' + MIRLA_LINES[m['line']] + '»', F.f['small'], 200):
            F.blit(s, 'small', ln, x0 + 20, yy, (225, 220, 200))
            yy += 19
        # almas
        lx = x0 + 250
        F.blit(s, 'uib', 'Tus almas', lx, y0 + 20, (255, 215, 140))
        if not souls:
            F.blit(s, 'ui', 'No llevas ninguna alma.', lx, y0 + 56, (200, 190, 180))
            F.blit(s, 'small', 'Los grandes enemigos te dan la suya al caer.', lx, y0 + 84, (170, 165, 155))
        m['sel'] = min(m['sel'], max(0, len(souls) - 1))
        for i, key in enumerate(souls[:7]):
            S = M.SOULS[key]
            r = pygame.Rect(lx, y0 + 50 + i * 58, 300, 52)
            sel = i == m['sel']
            hov = r.collidepoint(mpos)
            pygame.draw.rect(s, (44, 38, 30) if sel or hov else (20, 18, 24), r, border_radius=4)
            pygame.draw.rect(s, S['col'] if sel else _shade(ui.GOLD, 0.5), r, 1 + sel, border_radius=4)
            s.blit(soul_icon(key, 44, self.t), (r.x + 4, r.y + 4))
            F.blit(s, 'ui', S['n'], r.x + 56, r.centery, (250, 235, 200), 'ml')
            hit.append((r, ('soul', i)))
        if souls:
            key = souls[m['sel']]
            S = M.SOULS[key]
            ty = y0 + 60 + min(7, len(souls)) * 58
            for ln in wrap(S['story'], F.f['small'], 300):
                F.blit(s, 'small', ln, lx, ty, (180, 172, 160))
                ty += 19
            # lo que puede salir
            ox_ = x0 + 580
            F.blit(s, 'uib', 'Qué forma darle', ox_, y0 + 20, (255, 215, 140))
            for j in range(3):
                r = pygame.Rect(ox_, y0 + 50 + j * 150, 400, 140)
                sel = m['opt'] == j
                hov = r.collidepoint(mpos)
                if hov:
                    m['opt'] = j
                    sel = True
                pygame.draw.rect(s, (40, 34, 28) if sel else (20, 18, 24), r, border_radius=5)
                pygame.draw.rect(s, (255, 220, 150) if sel else _shade(ui.GOLD, 0.5), r, 1 + sel, border_radius=5)
                hit.append((r, ('pick', j)))
                if j == 2:
                    s.blit(soul_icon(key, 52, self.t), (r.x + 10, r.y + 12))
                    F.blit(s, 'ui', 'Consumir el alma', r.x + 74, r.y + 14, (245, 235, 210))
                    F.blit(s, 'small', f"Te da {S['runes']} runas. El alma se pierde.", r.x + 74, r.y + 42, (210, 200, 180))
                else:
                    kind, what = S['opts'][j]
                    if kind == 'w':
                        c = WEAPON_CATS[what]
                        s.blit(gfx.weapon_icon(what, 56, 4, ''), (r.x + 8, r.y + 10))
                        F.blit(s, 'ui', c['name'], r.x + 74, r.y + 10, RARITY_COLORS[4])
                        combo, heavy, art = move_names(what)
                        F.blit(s, 'tiny', f"Arma  ·  {'  '.join(f'{pj.ATTR_NAMES[a][:3]} {g}' for a, g in pj.scaling(what).items())}",
                               r.x + 74, r.y + 34, (190, 185, 175))
                        yy = r.y + 52
                        for ln in wrap(f"Combo: {combo}", F.f['tiny'], 316) + wrap(f"Fuerte: {heavy}   ·   [C] {art}", F.f['tiny'], 316):
                            F.blit(s, 'tiny', ln, r.x + 74, yy, (215, 210, 200))
                            yy += 15
                        yy += 6
                        for ln in wrap(c.get('udesc', ''), F.f['tiny'], 316)[:max(0, (r.bottom - 8 - yy) // 15)]:
                            F.blit(s, 'tiny', ln, r.x + 74, yy, (170, 165, 155))
                            yy += 15
                    else:
                        sp = M.SPELLS[what]
                        s.blit(spell_icon(what, 56), (r.x + 8, r.y + 10))
                        F.blit(s, 'ui', sp['n'], r.x + 74, r.y + 10, sp['col'])
                        req = '  '.join(f"{pj.ATTR_NAMES[a]} {v}" for a, v in sp['req'].items())
                        F.blit(s, 'tiny', f"{M.SCHOOL_NAME[sp['school']]}  ·  {sp['fp']} PM  ·  {req}", r.x + 74, r.y + 34, (190, 185, 175))
                        yy = r.y + 54
                        for ln in wrap(sp['desc'], F.f['tiny'], 316)[:3]:
                            F.blit(s, 'tiny', ln, r.x + 74, yy, (215, 210, 200))
                            yy += 15
                        if what in (me.get('sps') or []):
                            F.blit(s, 'tiny', 'Ya lo conoces', r.right - 10, r.y + 12, (255, 160, 140), 'tr')
                if m['conf'] == j:
                    F.blit(s, 'uib', '¿Seguro? Pulsa otra vez para confirmar', r.centerx, r.bottom - 22, (255, 230, 150), 'tc',
                           alpha=180 + 75 * math.sin(self.t * 6))
        r = pygame.Rect(x0 + 20, y0 + h_ - 52, 140, 36)
        pygame.draw.rect(s, (22, 19, 26), r, border_radius=4)
        pygame.draw.rect(s, _shade(ui.GOLD, 0.6), r, 1, border_radius=4)
        F.blit(s, 'ui', 'Irse', r.centerx, r.centery, (240, 230, 210), 'c')
        hit.append((r, 'close'))
        F.blit(s, 'tiny', '↑↓ alma   ◀▶ forma   [Enter] elegir (dos veces para confirmar)   [Esc] irse', W / 2, y0 + h_ - 18,
               (160, 150, 140), 'tc')

    def mg_draw_portrait_props(self, s, fr):
        """Detrás de Mirla: manojos de hierbas colgando a secar y su caldero."""
        for i, (hx, c) in enumerate(((0.18, (110, 150, 80)), (0.38, (150, 120, 170)), (0.62, (170, 160, 80)), (0.82, (100, 140, 100)))):
            x = fr.x + fr.w * hx
            pygame.draw.line(s, (90, 70, 50), (x, fr.y), (x, fr.y + 22), 1)
            for j in range(5):
                pygame.draw.line(s, c, (x, fr.y + 22), (x - 8 + j * 4, fr.y + 46 + (j % 2) * 6), 2)
            pygame.draw.circle(s, (140, 100, 60), (x, fr.y + 22), 3)
        cx, cy = fr.right - 40, fr.bottom - 26
        pygame.draw.ellipse(s, (30, 28, 30), (cx - 24, cy - 18, 48, 30))
        pygame.draw.ellipse(s, (70, 130, 70), (cx - 19, cy - 16, 38, 10))
        for j in range(3):
            yy = cy - 22 - ((self.t * 18 + j * 12) % 36)
            pygame.draw.circle(s, (150, 190, 140), (cx - 6 + j * 6 + 3 * math.sin(self.t * 2 + j), yy), 3, 1)

    # ================================================================ efectos y proyectiles
    def mg_event(self, ev):
        _, kind, x, y, a, b, pid = ev[:7]
        P = self.parts
        if kind == 'cast':
            sp = M.SPELLS.get(b)
            col = sp['col'] if sp else (200, 200, 255)
            self.mg_fx.append(['cast', x, y, a, 0.0, 0.25, col])
            self.sfx.play('cast' if 'cast' in getattr(self.sfx, 'sounds', {'cast': 1}) else 'swing', 0.5)
        elif kind == 'azul':
            P.burst(x, y - 20, 20, (120, 170, 255), spd=90, life=0.8, size=3)
            self.sfx.play('heal', 0.5)
        elif kind == 'fallo':
            P.burst(x, y - 20, 6, (120, 120, 140), spd=40, life=0.4, size=2)
        elif kind == 'cura':
            self.mg_fx.append(['ring', x, y, a, 0.0, 0.7, (255, 220, 140)])
            for i in range(30):
                ang = random.uniform(0, math.tau)
                rr = random.uniform(0, a)
                P.add(x + math.cos(ang) * rr, y + math.sin(ang) * rr * PY, 0, -random.uniform(40, 90), 1.2, 3, (255, 220, 140), 1)
            self.sfx.play('heal', 0.6)
        elif kind == 'onda':
            self.mg_fx.append(['ring', x, y, a, 0.0, 0.4, (255, 240, 190)])
            self.shake = max(self.shake, 4)
        elif kind == 'bendicion':
            P.burst(x, y - 24, 26, (255, 230, 150), spd=70, life=1.0, size=3)
        elif kind == 'diezmo':
            self.mg_fx.append(['tithe', x, y, a, 0.0, 0.35, (230, 70, 60)])
        elif kind == 'martillo':
            self.mg_fx.append(['hammer', x, y, a, 0.0, 0.45, (255, 220, 120)])
        elif kind == 'alma':
            for i in range(40):
                ang = random.uniform(0, math.tau)
                P.add(x + math.cos(ang) * 60, y + math.sin(ang) * 30 - 20, -math.cos(ang) * 80, -math.sin(ang) * 40 - 30, 0.9, 3,
                      (255, 230, 180), 1)
            self.sfx.play('grace', 0.6)
        return True

    def mg_update(self, dt):
        keep = []
        for f in self.mg_fx:
            f[4] += dt
            if f[4] < f[5]:
                keep.append(f)
        self.mg_fx = keep

    def mg_draw_fx(self, s, ox, oy):
        for kind, x, y, a, tt, dur, col in self.mg_fx:
            p = tt / dur
            sx, sy = x - ox, y - oy
            if kind == 'cast':
                hx, hy = sx + math.cos(a) * 20, sy + math.sin(a) * 20 * PY - 22
                r = 6 + 14 * p
                lay = pygame.Surface((int(r * 2 + 4), int(r * 2 + 4)), pygame.SRCALPHA)
                pygame.draw.circle(lay, col + (int(200 * (1 - p)),), (r + 2, r + 2), r)
                s.blit(lay, (hx - r - 2, hy - r - 2), special_flags=pygame.BLEND_RGBA_ADD)
            elif kind == 'ring':
                r = a * (0.3 + 0.8 * p)
                pygame.draw.ellipse(s, col, (sx - r, sy - r * PY, 2 * r, 2 * r * PY), max(1, int(5 * (1 - p))))
            elif kind == 'tithe':
                for j in range(2):
                    ang = p * math.tau + j * math.pi
                    pts = []
                    for u in range(9):
                        aa = ang + u * 0.12
                        rr = a * (0.75 + 0.25 * u / 8)
                        pts.append((sx + math.cos(aa) * rr, sy + math.sin(aa) * rr * PY - 14))
                    pygame.draw.lines(s, col, False, pts, 4)
                    pygame.draw.lines(s, (255, 200, 190), False, pts, 1)
            elif kind == 'hammer':
                al = int(220 * (1 - p))
                lay = pygame.Surface((80, 140), pygame.SRCALPHA)
                pygame.draw.rect(lay, (255, 240, 190, al), (36, 10 + 30 * p, 8, 90))
                pygame.draw.rect(lay, (255, 214, 100, al), (18, 80 + 30 * p, 44, 30))
                s.blit(lay, (sx - 40, sy - 120))

    def mg_draw_proj(self, s, kind, x, y, sx, sy, a, vx, vy, glows, lights):
        """Proyectiles de los hechizos. Devuelve True si lo ha dibujado."""
        if kind not in ('saeta', 'gran_saeta', 'lanza_luz'):
            return False
        ca, sa = math.cos(a), math.sin(a) * PY
        sy -= 18
        if kind == 'lanza_luz':
            L = 30
            pygame.draw.line(s, (255, 220, 120), (sx - ca * 40, sy - sa * 40), (sx - ca * 10, sy - sa * 10), 2)
            pygame.draw.line(s, (255, 245, 210), (sx - ca * 18, sy - sa * 18), (sx + ca * L * 0.5, sy + sa * L * 0.5), 3)
            pygame.draw.polygon(s, (255, 255, 235), [(sx + ca * L * 0.8, sy + sa * L * 0.8), (sx + ca * 8 - sa * 5, sy + sa * 8 + ca * 5),
                                                     (sx + ca * 8 + sa * 5, sy + sa * 8 - ca * 5)])
            glows.append((x, y - 18, 40, (200, 160, 60)))
            lights.append((x, y, 110, (255, 220, 140)))
            return True
        big = kind == 'gran_saeta'
        r = 9 if big else 5
        tail = 60 if big else 34
        for i in range(6):
            f = i / 6
            pygame.draw.circle(s, (120 + int(100 * (1 - f)), 170 + int(70 * (1 - f)), 255),
                               (sx - ca * tail * f, sy - sa * tail * f), max(1, r * (1 - f * 0.8)))
        pygame.draw.circle(s, (255, 255, 255), (sx, sy), max(2, r - 2))
        glows.append((x, y - 18, 34 if big else 22, (80, 120, 220)))
        lights.append((x, y, 130 if big else 90, (150, 190, 255)))
        return True
