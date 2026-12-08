# -*- coding: utf-8 -*-
"""Modo historia: el HUD propio y el inventario por categorías.

HUD (elegido por el usuario: «barras arriba, cruz abajo»): arriba a la izquierda el medallón de la luna con tu retrato y
las barras de vida, PM y aguante, que se alargan al subir esos atributos; abajo a la izquierda la cruz (hechizo arriba,
arte del arma a la izquierda, arma a la derecha, objeto abajo) con los frascos; abajo a la derecha las runas en su marco
lunar.

Inventario (como en los Souls): a la izquierda las casillas del equipo por categorías; eliges una y en el centro salen
las cosas que tienes de esa clase; a la derecha, la ficha de lo que señalas o, si no señalas nada, tu personaje.
"""
import math
import pygame
from data import WEAPON_CATS, RARITY_COLORS, CHAR_TF, move_names
import gfx
import ui
import magia as M
import personaje as pj
import armaduras as ar
from contenido_d import CONSUMABLES

W, H = 1280, 720
SILVER = (206, 210, 228)
MOON = (232, 226, 200)
INK = (12, 12, 22)
FRAME = (92, 94, 118)

# casillas del inventario: (clave, nombre, fila)
ROWS = [('Armas', ['arma']), ('Armadura', ['a:' + sl for sl in ar.SLOTS]), ('Objetos', ['obj']),
        ('Hechizos', ['hech']), ('Almas y materiales', ['clave'])]
CAT_NAMES = {'arma': 'Arma', 'obj': 'Objeto rápido', 'hech': 'Hechizos', 'clave': 'Almas y materiales'}
CAT_NAMES.update({'a:' + sl: ar.SLOT_NAMES[sl] for sl in ar.SLOTS})
MATS = {'esquirla': ('Esquirla gris', 'Mejora las armas normales en el herrero (Anselmo, en Brezal).'),
        'esquirla_j': ('Esquirla jurada', 'Mejora las armas de jefe y las de las Órdenes.')}


def _shade(c, k):
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k))


class HudUI:
    # ================================================================ HUD
    def hud_story(self, s, me, c, mychar):
        F = self.F
        self.hud_shade(s, -120, -60, 760, 200, 140)
        self.hud_shade(s, -110, H - 270, 820, 340, 170)
        self.hud_shade(s, W - 330, H - 110, 400, 160, 150)
        self.hud_bars(s, me, mychar)
        self.hud_cross(s, me, c)
        self.hud_runes(s, me)
        # estados
        ix = 104
        for k_, tleft in list(me.get('stt', {}).items()) + list(me.get('bf', {}).items()):
            name = {'burn': ('Ardiendo', (255, 130, 40)), 'poison': ('Envenenado', (130, 220, 60)), 'slow': ('Ralentizado', (150, 210, 255)),
                    'bleedb': ('Hemorragia', (220, 40, 50)), 'furia': ('Furia', (255, 70, 50)), 'tormenta': ('Tormenta', (130, 150, 255))}.get(k_)
            if not name:
                continue
            w_, h_ = F.blit(s, 'tiny', f"{name[0]} {tleft:.0f}s", ix, 100, name[1])
            ix += w_ + 12
        if me.get('inv'):
            F.blit(s, 'tiny', 'Invisible', ix, 100, (190, 150, 255))

    def hud_moon(self, s, x, y, r, col=MOON, bg=None):
        """Media luna (con el mordisco transparente: se ve lo que hay detrás)."""
        r = int(r)
        cache = self.__dict__.setdefault('_moons', {})
        img = cache.get((r, col))
        if img is None:
            img = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(img, col, (r + 1, r + 1), r)
            pygame.draw.circle(img, (0, 0, 0, 0), (r + 1 + r * 0.45, r + 1 - r * 0.25), r * 0.86)
            cache[(r, col)] = img
        s.blit(img, (x - r - 1, y - r - 1))

    def hud_shade(self, s, x, y, w, h, a=150):
        """Sombra suave detrás de un trozo del HUD, para que se lea encima del bosque."""
        cache = self.__dict__.setdefault('_shades', {})
        img = cache.get((w, h, a))
        if img is None:
            img = pygame.Surface((w, h), pygame.SRCALPHA)
            for i in range(14):          # de fuera a dentro, cada vez más oscuro (draw reemplaza el alfa, no lo suma)
                k = i / 14
                pygame.draw.ellipse(img, (4, 4, 10, int(a * (i + 1) / 14)), (w * k / 2, h * k / 2, w * (1 - k), h * (1 - k)))
            cache[(w, h, a)] = img
        s.blit(img, (x, y))

    def hud_bar(self, s, x, y, w, h, frac, col, back, trail=None, hi=None):
        pygame.draw.rect(s, (6, 6, 10), (x - 2, y - 2, w + 4, h + 4))
        pygame.draw.rect(s, back, (x, y, w, h))
        if trail is not None and trail > frac:
            pygame.draw.rect(s, (226, 206, 160), (x, y, int(w * min(1.0, trail)), h))
        fw = int(w * max(0.0, min(1.0, frac)))
        pygame.draw.rect(s, col, (x, y, fw, h))
        if fw > 2:
            pygame.draw.rect(s, hi or _shade(col, 1.35), (x, y, fw, max(1, h // 3)))
        pygame.draw.rect(s, FRAME, (x - 2, y - 2, w + 4, h + 4), 1)
        # remate de plata al final de la barra
        ex, ey = x + w + 4, y + h / 2
        pygame.draw.polygon(s, SILVER, [(ex - 3, ey), (ex + 2, ey - h / 2 - 2), (ex + 7, ey), (ex + 2, ey + h / 2 + 2)])

    def hud_bars(self, s, me, mychar):
        F = self.F
        ex, ey = 54, 56
        # medallón: retrato dentro de un anillo de plata con la luna encima
        gfx.add_glow(s, ex, ey, 62, (30, 34, 70))
        pygame.draw.circle(s, INK, (ex, ey), 41)
        pc = me.get('pc')
        if pc and self.myid in self.st_looks:
            s.blit(self.story_hud_portrait(self.st_looks[self.myid]), (ex - 38, ey - 38))
        pygame.draw.circle(s, SILVER, (ex, ey), 41, 2)
        pygame.draw.circle(s, _shade(SILVER, 0.5), (ex, ey), 45, 1)
        # la luna del medallón crece con la vida que te queda
        f = me['hp'] / max(1, me['mhp'])
        self.hud_moon(s, ex - 30, ey - 30, 12, _shade(MOON, 0.55 + 0.45 * f))
        # nivel en una gema
        gx, gy = ex + 30, ey + 32
        pts = [(gx, gy - 14), (gx + 14, gy), (gx, gy + 14), (gx - 14, gy)]
        pygame.draw.polygon(s, INK, pts)
        pygame.draw.polygon(s, SILVER, pts, 1)
        F.blit(s, 'small', str(me['lvl']), gx, gy, (255, 236, 190), 'c')
        # barras: su largo depende del máximo (crecen al subir de nivel)
        bx = 104
        mhp, mfp, mst = max(1, me['mhp']), max(1, me.get('mfp', 1)), max(1, me['mst'])
        whp = int(min(560, max(170, 90 + mhp * 0.6)))
        wfp = int(min(440, max(90, 60 + mfp * 1.1)))
        wst = int(min(460, max(110, 60 + mst * 1.3)))
        self.hud_bar(s, bx, 26, whp, 14, f, (168, 30, 38), (40, 10, 14), trail=self.hp_trail, hi=(224, 64, 64))
        F.blit(s, 'tiny', f"{int(me['hp'])}", bx + whp + 16, 26, (230, 200, 190))
        self.hud_bar(s, bx, 48, wfp, 8, me.get('fp', 0) / mfp, (58, 104, 220), (10, 16, 34), hi=(120, 170, 255))
        self.hud_bar(s, bx, 64, wst, 8, me['st'] / mst, (64, 150, 74), (10, 24, 12), hi=(120, 210, 120))
        # despertar: una línea fina que se llena
        tf = CHAR_TF.get(mychar)
        if tf:
            y = 80
            w = wst
            if me.get('tf', 0) > 0:
                pygame.draw.rect(s, (200, 180, 255), (bx, y, int(w * me['tf'] / tf[3]), 3))
                F.blit(s, 'tiny', f"¡{tf[0]}!  {me['tf']:.0f}s", bx + w + 16, y - 6, (230, 210, 255))
            elif me.get('tfcd', 0) <= 0:
                pygame.draw.rect(s, (40, 34, 60), (bx, y, w, 3))
                pygame.draw.rect(s, (150, 120, 230), (bx, y, int(w * min(1.0, me.get('tfm', 0))), 3))
                if me.get('tfm', 0) > 0:
                    F.blit(s, 'tiny', f"Despertar: {tf[1]}", bx + w + 16, y - 6, (170, 160, 200))

    def hud_slot(self, s, cx, cy, sz, key=None, glow=None):
        r = pygame.Rect(cx - sz / 2, cy - sz / 2, sz, sz)
        bg = pygame.Surface((sz, sz), pygame.SRCALPHA)
        bg.fill((10, 10, 18, 225))
        s.blit(bg, r)
        if glow:
            gfx.add_glow(s, cx, cy, int(sz * 0.6), glow)
        pygame.draw.rect(s, FRAME, r, 1)
        # esquinas de plata
        for (x, y, dx, dy) in ((r.x, r.y, 1, 1), (r.right - 1, r.y, -1, 1), (r.x, r.bottom - 1, 1, -1), (r.right - 1, r.bottom - 1, -1, -1)):
            pygame.draw.line(s, SILVER, (x, y), (x + 8 * dx, y), 2)
            pygame.draw.line(s, SILVER, (x, y), (x, y + 8 * dy), 2)
        if key:
            ui.keycap(s, self.F, key, r.x - 6, r.y - 8)
        return r

    def hud_cross(self, s, me, c):
        F = self.F
        sz, d = 54, 58
        cx, cy = 104, H - 104
        ws = me.get('ws') or []
        cw = ws[0] if ws else None
        # centro: la luna
        gfx.add_glow(s, cx, cy, 30, (40, 44, 90))
        self.hud_moon(s, cx, cy, 10, MOON)
        # arriba: hechizo
        att = me.get('att') or []
        r = self.hud_slot(s, cx, cy - d, sz, 'X')
        holding = bool(cw) and cw['c'] in M.CATALYSTS
        if att:
            from client_magia import spell_icon
            key = att[me.get('spi', 0) % len(att)]
            sp = M.SPELLS[key]
            ic = spell_icon(key, sz - 8)
            if not holding or M.CATALYSTS.get(cw['c'], {}).get('school') != sp['school']:
                ic = ic.copy()
                ic.set_alpha(90)
            s.blit(ic, (r.x + 4, r.y + 4))
            F.blit(s, 'tiny', str(sp['fp']), r.right - 3, r.bottom - 15, (150, 190, 255) if me.get('fp', 0) >= sp['fp'] else (255, 120, 110), 'tr')
            if len(att) > 1:
                F.blit(s, 'tiny', f"{me.get('spi', 0) % len(att) + 1}/{len(att)}", r.right - 3, r.y + 2, (200, 200, 220), 'tr')
            if holding:
                F.blit(s, 'tiny', sp['n'], r.right + 8, r.y + 4, (200, 215, 255))
        # izquierda: arte del arma
        r = self.hud_slot(s, cx - d, cy, sz, 'C')
        ac, am = me.get('ac', 0), me.get('am', 1)
        if cw and not holding:
            gfx.add_glow(s, r.centerx, r.centery, 20, (50, 80, 130))
            s.blit(gfx.weapon_icon(cw['c'], sz - 18, cw['r'], cw['e']), (r.x + 9, r.y + 9))
            pygame.draw.circle(s, (180, 220, 255), (r.right - 9, r.y + 9), 4)
            if ac > 0:
                self.hud_cd(s, r, ac / max(0.01, am), ac)
        # derecha: el arma
        r = self.hud_slot(s, cx + d, cy, sz)
        if cw:
            s.blit(gfx.weapon_icon(cw['c'], sz - 6, cw['r'], cw['e']), (r.x + 3, r.y + 3))
            pygame.draw.rect(s, _shade(RARITY_COLORS[cw['r']], 0.9), r.inflate(-4, -4), 1)
        # abajo: objeto rápido
        r = self.hud_slot(s, cx, cy + d, sz, '4')
        cs = me.get('cs') or []
        if cs:
            from client_d import cons_icon
            sel = me.get('csel')
            k, n, cd = next((q for q in cs if q[0] == sel), cs[0])
            s.blit(cons_icon(k, sz - 10), (r.x + 5, r.y + 5))
            if not CONSUMABLES[k][5]:
                F.blit(s, 'uib', str(n), r.right - 3, r.bottom - 20, (255, 255, 255), 'tr')
            if cd > 0:
                self.hud_cd(s, r, 1.0, cd)
            if len(cs) > 1:
                ui.keycap(s, F, '5', r.x - 6, r.bottom - 12)
        # frascos (rojo y azul) debajo del arma
        fx, fy = cx + d + sz / 2 + 14, cy + d - 2
        self.hud_flask(s, fx, fy, (210, 50, 40), me['fl'], me['mfl'] - me.get('fbl', 0), 'F')
        if me.get('fbl', 0):
            self.hud_flask(s, fx + 52, fy, (70, 130, 255), me.get('bfl', 0), me.get('fbl', 0), 'B')
        # nombre del arma y sus ataques
        tx, ty = cx + d + sz / 2 + 14, cy - 34
        if cw:
            F.blit(s, 'small', cw['n'], tx, ty, RARITY_COLORS[cw['r']])
            combo, heavy, art = move_names(cw['c'])
            F.blit(s, 'tiny', f"{combo}  ·  fuerte: {heavy}  ·  [C] {art}", tx, ty + 18, (190, 186, 178))
        # habilidades del origen y el caballo, pequeñas
        ab = [('Q', me['qc'] / max(0.01, me['qm']) if me['qc'] > 0 else 0, me['qc'], c['col2']),
              ('R', 1 - me['ug'] / 100, None, (255, 200, 90))]
        if not (self.story and self.pr_stage() in __import__('prologo').NO_HORSE):
            ab.append(('V', me.get('hcd', 0) / 20 if me.get('hcd', 0) > 0 else 0, me.get('hcd', 0), (90, 230, 220)))
        for j, (key, cdf, cdt, col) in enumerate(ab):
            r = pygame.Rect(tx + j * 48, cy + 4, 40, 40)
            pygame.draw.rect(s, (14, 14, 22), r)
            clip = s.get_clip()
            s.set_clip(r)
            self.draw_ability_icon(s, key, r.x - 8, r.y - 8, 56, mychar=me.get('char', 'vanguardia'))
            s.set_clip(clip)
            if cdf > 0:
                self.hud_cd(s, r, cdf, cdt)
            pygame.draw.rect(s, col if cdf <= 0 else (70, 66, 70), r, 1)
            F.blit(s, 'tiny', key, r.x + 3, r.y + 1, (230, 220, 200))
            if key == 'R' and cdf > 0:
                F.blit(s, 'tiny', f"{me['ug']:.0f}%", r.centerx, r.bottom - 14, (255, 220, 150), 'tc')
        if self.story:
            self.dn_hud(s, tx + len(ab) * 48, cy + 4)          # el Don divino [G]

    def hud_cd(self, s, r, frac, secs):
        sz = r.w
        ov = pygame.Surface((sz, r.h), pygame.SRCALPHA)
        pts = [(sz / 2, r.h / 2)] + [(sz / 2 + math.sin(-i / 24 * math.tau * frac) * sz, r.h / 2 - math.cos(-i / 24 * math.tau * frac) * sz)
                                       for i in range(25)]
        pygame.draw.polygon(ov, (0, 0, 0, 170), pts)
        s.blit(ov, r)
        if secs:
            self.F.blit(s, 'uib', f"{secs:.0f}", r.centerx, r.centery, (255, 255, 255), 'c')

    def hud_flask(self, s, x, y, col, n, mx, key):
        F = self.F
        full = n > 0
        c_ = col if full else (60, 58, 64)
        pygame.draw.rect(s, (190, 176, 150), (x + 7, y, 8, 6))
        pygame.draw.circle(s, (30, 28, 36), (x + 11, y + 17), 12)
        pygame.draw.circle(s, c_, (x + 11, y + 18), 10)
        pygame.draw.circle(s, (255, 240, 230), (x + 7, y + 14), 2)
        F.blit(s, 'uib', f"{n}", x + 27, y + 6, (255, 236, 220) if full else (150, 140, 140))
        F.blit(s, 'tiny', f"/{mx}  {key}", x + 27 + F.f['uib'].size(str(n))[0], y + 10, (170, 165, 160))

    def hud_runes(self, s, me):
        F = self.F
        ru, cost = me['ru'], me['cost']
        r = pygame.Rect(W - 236, H - 66, 220, 50)
        bg = pygame.Surface(r.size, pygame.SRCALPHA)
        bg.fill((8, 8, 16, 190))
        s.blit(bg, r)
        pygame.draw.rect(s, FRAME, r, 1)
        pygame.draw.line(s, SILVER, (r.x + 50, r.y), (r.right - 50, r.y), 1)
        gfx.add_glow(s, r.x + 26, r.centery, 24, (60, 60, 110))
        self.hud_moon(s, r.x + 26, r.centery, 14, MOON)
        F.blit(s, 'big', f"{ru:,}".replace(',', '.'), r.right - 12, r.y + 4, (240, 230, 200), 'tr')
        mxl = 713
        if me['lvl'] < mxl:
            ok = ru >= cost
            F.blit(s, 'tiny', f"siguiente nivel: {cost:,}".replace(',', '.'), r.x + 48, r.bottom - 15,
                   (140, 255, 160) if ok else (160, 155, 150))
            if ok:
                F.blit(s, 'tiny', 'Sube de nivel en un Lugar de Gracia', r.right, r.y - 16, (140, 255, 160), 'tr',
                       alpha=150 + 100 * math.sin(self.t * 4))
        # talismanes, si llevas alguno
        tals = [t for t in (me.get('ta') or []) if t]
        for i, tl in enumerate(tals):
            x = r.x - 46 - i * 44
            pygame.draw.rect(s, (14, 14, 22), (x, r.y + 6, 38, 38))
            s.blit(gfx.talisman_icon(tl['k'], 34, tl['r']), (x + 2, r.y + 8))
            pygame.draw.rect(s, RARITY_COLORS[tl['r']], (x, r.y + 6, 38, 38), 1)

    # ================================================================ inventario
    def inv_reset(self):
        self.inv_cat = None
        self.inv_scroll = 0

    def inv_entries(self, me, cat):
        """Lo que hay para elegir en una casilla: lista de (icono-objeto, acción o None, etiqueta, marcado)."""
        out = []
        if cat == 'arma':
            ws = me.get('ws') or []
            if ws and ws[0]:
                out.append((ws[0], None, 'En la mano', True))
            for i, w in enumerate(me.get('wbag') or []):
                out.append((w, ('wbag', i), '', False))
        elif cat.startswith('a:'):
            sl = cat[2:]
            cur = (me.get('arm') or {}).get(sl)
            if cur:
                out.append((cur, ('unequip', sl), 'Puesta  ·  clic para quitártela', True))
            for i, it in enumerate(me.get('bag') or []):
                if it['sl'] == sl:
                    out.append((it, ('equip', i), '', False))
        elif cat == 'obj':
            sel = me.get('csel')
            for k, n, cd in me.get('cs') or []:
                it = {'t': 'c', 'k': k, 'n': CONSUMABLES[k][0] + (f'  x{n}' if not CONSUMABLES[k][5] else ''), 'r': 2}
                out.append((it, ('csel', k), 'En la casilla' if k == sel else '', k == sel))
        elif cat == 'hech':
            att = me.get('att') or []
            for k in me.get('sps') or []:
                out.append((M.item_spell(k), None, 'Memorizado' if k in att else '', k in att))
        elif cat == 'clave':
            for b in me.get('bsouls') or []:
                out.append((M.item_soul(b), None, 'Mirla, en Brezal, la convierte en un arma', False))
            mats = me.get('mats') or {}
            for k, (n, _) in MATS.items():
                if mats.get(k):
                    out.append(({'t': 'm', 'k': k, 'n': f"{n}  x{mats[k]}", 'r': 1}, None, '', False))
        return out

    def inv_slot_item(self, me, cat):
        if cat == 'arma':
            ws = me.get('ws') or []
            return ws[0] if ws else None
        if cat.startswith('a:'):
            return (me.get('arm') or {}).get(cat[2:])
        if cat == 'obj':
            cs = me.get('cs') or []
            sel = me.get('csel')
            q = next((q for q in cs if q[0] == sel), cs[0] if cs else None)
            return {'t': 'c', 'k': q[0], 'n': CONSUMABLES[q[0]][0], 'r': 2} if q else None
        if cat == 'hech':
            att = me.get('att') or []
            return M.item_spell(att[0]) if att else None
        if cat == 'clave':
            b = me.get('bsouls') or []
            return M.item_soul(b[0]) if b else None
        return None

    def inv_icon(self, it, size):
        if it['t'] == 'm':
            ic = pygame.Surface((size, size), pygame.SRCALPHA)
            c = size / 2
            col = (180, 184, 196) if it['k'] == 'esquirla' else (230, 200, 120)
            pygame.draw.polygon(ic, col, [(c, c - size * 0.35), (c + size * 0.22, c), (c, c + size * 0.35), (c - size * 0.22, c)])
            pygame.draw.polygon(ic, (255, 255, 255), [(c, c - size * 0.35), (c + size * 0.22, c), (c, c + size * 0.35), (c - size * 0.22, c)], 1)
            return ic
        return self.story_item_icon(it, size)

    def inv_click(self, pos):
        for r, act in getattr(self, 'st_inv_hit', []):
            if pygame.Rect(r).collidepoint(pos):
                if act[0] == 'cat':
                    self.inv_cat = None if self.inv_cat == act[1] else act[1]
                    self.inv_scroll = 0
                elif act[0] == 'scroll':
                    self.inv_scroll = max(0, self.inv_scroll + act[1])
                else:
                    self.pending_ev.append(list(act))
                self.sfx.play('ui')
                break
        self.lmb = False

    def inv_key(self, ev):
        """Escape y retroceso cierran primero la categoría abierta."""
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE) and getattr(self, 'inv_cat', None):
            self.inv_cat = None
            self.sfx.play('ui', 0.5)
            return True
        return False

    def inv_wheel(self, d):
        self.inv_scroll = max(0, getattr(self, 'inv_scroll', 0) - d)

    def inv_draw(self, s, me):
        F = self.F
        hit = self.st_inv_hit = []
        mpos = pygame.mouse.get_pos()
        cat = getattr(self, 'inv_cat', None)
        w_, h_ = 1120, 620
        x0, y0 = W / 2 - w_ / 2, H / 2 - h_ / 2
        ui.panel(s, (x0, y0, w_, h_), 244)
        pc = me.get('pc') or {'o': 'caballero', 'a': {a: 10 for a in pj.ATTRS}, 'n': self.name}
        tip = None
        # ---- izquierda: las casillas
        lx = x0 + 22
        self.hud_moon(s, lx + 8, y0 + 30, 9, MOON)
        F.blit(s, 'med', 'Equipo', lx + 24, y0 + 16, (240, 228, 196))
        y = y0 + 58
        sz = 62
        for title, keys in ROWS:
            F.blit(s, 'tiny', title, lx, y, (170, 162, 150))
            y += 16
            for j, k in enumerate(keys):
                r = pygame.Rect(lx + j * (sz + 10), y, sz, sz)
                hov = r.collidepoint(mpos)
                on = k == cat
                pygame.draw.rect(s, (44, 38, 34) if hov or on else (18, 16, 24), r)
                it = self.inv_slot_item(me, k)
                if it:
                    s.blit(self.inv_icon(it, sz - 8), (r.x + 4, r.y + 4))
                    if hov and not cat:
                        tip = it
                else:
                    self.hud_moon(s, r.centerx, r.centery, 10, (60, 58, 70))
                col = SILVER if on else (RARITY_COLORS[it['r']] if it and it['t'] in ('w', 'a') else FRAME)
                pygame.draw.rect(s, col, r, 2 if on or hov else 1)
                if k in ('hech', 'clave'):
                    n = len(me.get('att') or []) if k == 'hech' else len(me.get('bsouls') or []) + sum(1 for v in (me.get('mats') or {}).values() if v)
                    if n > 1:
                        F.blit(s, 'tiny', f"+{n - 1}", r.right - 3, r.bottom - 15, (220, 215, 205), 'tr')
                hit.append((r, ('cat', k)))
                if hov:
                    F.blit(s, 'tiny', CAT_NAMES[k], lx + 300, y + sz - 14, (220, 210, 190), 'tr')
            y += sz + 14
        # ---- centro: lo que tienes de esa clase
        mx_ = x0 + 340
        mw = 400
        pygame.draw.line(s, _shade(FRAME, 0.8), (mx_ - 12, y0 + 18), (mx_ - 12, y0 + h_ - 30), 1)
        if cat:
            F.blit(s, 'med', CAT_NAMES[cat], mx_, y0 + 16, (240, 228, 196))
            ents = self.inv_entries(me, cat)
            vis = 9
            self.inv_scroll = min(getattr(self, 'inv_scroll', 0), max(0, len(ents) - vis))
            sc = self.inv_scroll
            for i, (it, act, lab, mark) in enumerate(ents[sc:sc + vis]):
                r = pygame.Rect(mx_, y0 + 56 + i * 54, mw, 50)
                hov = r.collidepoint(mpos)
                pygame.draw.rect(s, (46, 40, 34) if hov and act else (24, 22, 30) if not mark else (34, 32, 44), r, border_radius=4)
                pygame.draw.rect(s, RARITY_COLORS[it['r']] if mark else (60, 56, 64), r, 1, border_radius=4)
                s.blit(self.inv_icon(it, 42), (r.x + 4, r.y + 4))
                F.blit(s, 'small', it['n'], r.x + 54, r.y + 6, RARITY_COLORS[it['r']])
                sub = lab or self.inv_sub(it)
                F.blit(s, 'tiny', sub, r.x + 54, r.y + 28, (200, 192, 170) if mark else (165, 160, 152))
                if mark:
                    self.hud_moon(s, r.right - 16, r.centery, 7, MOON)
                if act:
                    hit.append((r, act))
                if hov:
                    tip = it
            if len(ents) > vis:
                F.blit(s, 'tiny', f"{sc + 1}-{min(len(ents), sc + vis)} de {len(ents)}  ·  rueda para ver más", mx_, y0 + 56 + vis * 54 + 2,
                       (160, 152, 140))
            if not ents:
                F.blit(s, 'small', self.inv_empty(cat), mx_, y0 + 60, (150, 145, 138))
            foot = {'arma': 'Clic en un arma de la bolsa para llevarla en la mano.',
                    'obj': 'Clic para ponerlo en la casilla de abajo de la cruz.  [4] usar  ·  [5] cambiar',
                    'hech': 'Los hechizos se memorizan descansando en un Lugar de Gracia.',
                    'clave': 'Las almas de jefe las convierte Mirla, en Brezal; las esquirlas, Anselmo el herrero.'}.get(
                cat, 'Clic en una pieza para ponértela.')
            F.blit(s, 'tiny', foot, mx_, y0 + h_ - 52, (170, 162, 150))
        else:
            F.blit(s, 'med', 'Elige una casilla', mx_, y0 + 16, (200, 190, 170))
            from client import wrap
            txt = ('Como en los viejos cuentos de la Guardia: llevas un arma en la mano y lo demás va en la bolsa. '
                   'Entra en una casilla para ver lo que tienes de esa clase y cambiarlo.')
            for j, ln in enumerate(wrap(txt, F.f['small'], mw)):
                F.blit(s, 'small', ln, mx_, y0 + 60 + j * 20, (175, 168, 158))
        # ---- derecha: ficha o personaje
        rx = x0 + 770
        rw = w_ - (rx - x0) - 22
        pygame.draw.line(s, _shade(FRAME, 0.8), (rx - 12, y0 + 18), (rx - 12, y0 + h_ - 30), 1)
        if tip:
            self.inv_tip(s, me, tip, rx, y0 + 18, rw, pc)
        else:
            self.inv_sheet(s, me, rx, y0 + 18, rw, pc)
        F.blit(s, 'tiny', '[Tab] cerrar  ·  [Esc] atrás  ·  flechas y [Intro] también', W / 2, y0 + h_ - 20, (160, 150, 140), 'tc')

    def inv_sub(self, it):
        t = it['t']
        if t == 'w':
            c = WEAPON_CATS[it['c']]
            return f"Daño {it['d']:.0f}  ·  {'catalizador' if c.get('cat') else c['name'].lower()}"
        if t == 'a':
            return f"Defensa {it['d'] * 100:.1f}%  ·  Peso {it['w']:.1f}"
        if t == 'c':
            return CONSUMABLES[it['k']][1]
        if t == 'h':
            sp = M.SPELLS[it['k']]
            return f"{M.SCHOOL_NAME[sp['school']]}  ·  {sp['fp']} PM"
        if t == 'm':
            return MATS[it['k']][1]
        return ''

    def inv_empty(self, cat):
        if cat == 'arma':
            return 'No llevas más armas.'
        if cat == 'obj':
            return 'No llevas objetos. Se encuentran por el mundo y en los mercaderes.'
        if cat == 'hech':
            return 'No conoces ningún hechizo.'
        if cat == 'clave':
            return 'Nada todavía.'
        return 'No tienes otra pieza para este hueco. Se compran a los mercaderes.'

    def inv_tip(self, s, me, it, x, y, w, pc):
        from client import wrap
        F = self.F
        t = it['t']
        if t == 'w':
            self.ar_weapon_tip(s, it, x, y, w, pc['a'])
            return
        s.blit(self.inv_icon(it, 72), (x, y))
        F.blit(s, 'uib', it['n'], x + 84, y + 8, RARITY_COLORS[it['r']])
        y += 86
        lines = []
        if t == 'a':
            cur = (me.get('arm') or {}).get(it['sl'])
            F.blit(s, 'small', f"{ar.SLOT_NAMES[it['sl']]}  ·  Defensa {it['d'] * 100:.1f}%  ·  Peso {it['w']:.1f}", x, y, (220, 215, 205))
            y += 22
            if cur and cur is not it and cur != it:
                dd = (it['d'] - cur['d']) * 100
                dw = it['w'] - cur['w']
                F.blit(s, 'small', f"vs. puesta: {'+' if dd >= 0 else ''}{dd:.1f}% defensa, {'+' if dw >= 0 else ''}{dw:.1f} peso", x, y,
                       (140, 255, 160) if dd >= 0 else (255, 150, 130))
                y += 22
            lines = [ar.SETS[it['set']]['who']]
        elif t == 'c':
            lines = [CONSUMABLES[it['k']][1]]
        elif t == 'h':
            sp = M.SPELLS[it['k']]
            F.blit(s, 'small', f"{M.SCHOOL_NAME[sp['school']]}  ·  {sp['fp']} PM  ·  {sp['sl']} hueco{'s' if sp['sl'] > 1 else ''}", x, y,
                   (200, 215, 255))
            y += 22
            lines = [sp.get('desc', ''), sp.get('story', '')]
        elif t == 'o':
            so = M.SOULS.get(it['k'], {})
            lines = [so.get('story', ''), 'Mirla, en Brezal, la convierte en un arma con los ataques del jefe.']
        elif t == 'm':
            lines = [MATS[it['k']][1]]
        y += 8
        for txt in lines:
            for ln in wrap(txt or '', F.f['small'], w):
                F.blit(s, 'small', ln, x, y, (180, 174, 164))
                y += 18
            y += 8

    def inv_sheet(self, s, me, x, y, w, pc):
        import heroe
        F = self.F
        lk = self.st_looks.get(self.myid)
        o = pj.ORIGINS.get(pc['o'], pj.ORIGINS['caballero'])
        fr = pygame.Rect(x, y, 120, 150)
        pygame.draw.rect(s, (14, 12, 20), fr)
        pygame.draw.ellipse(s, (30, 26, 24), (fr.centerx - 34, fr.bottom - 26, 68, 14))
        if lk:
            ws = me.get('ws') or [None]
            heroe.draw_hero(s, fr.centerx, fr.bottom - 18, math.pi / 2 + 0.35 * math.sin(self.t * 0.6), lk[1], lk[0], self.t, 1.9,
                            ws[0]['c'] if ws[0] else None, moving=False, arm=me.get('arm') and ar.vis(me['arm']))
        pygame.draw.rect(s, FRAME, fr, 1)
        F.blit(s, 'med', pc.get('n', ''), fr.right + 12, y + 2, (250, 235, 200))
        F.blit(s, 'small', o['name'], fr.right + 12, y + 34, (210, 200, 190))
        F.blit(s, 'small', f"Nivel {me['lvl']}", fr.right + 12, y + 54, (210, 200, 190))
        yy = y + 76
        for i, a in enumerate(pj.ATTRS):
            xx = fr.right + 12 + (i % 2) * 92
            F.blit(s, 'tiny', f"{pj.ATTR_NAMES[a][:5]}.", xx, yy + (i // 2) * 17, (180, 175, 165))
            F.blit(s, 'tiny', str(pc['a'].get(a, 10)), xx + 80, yy + (i // 2) * 17, (245, 238, 220), 'tr')
        st = me.get('stats', {})
        yy = y + 168
        rows = [('Vida', f"{int(me['hp'])}/{int(me['mhp'])}"), ('PM', f"{int(me.get('fp', 0))}/{int(me.get('mfp', 0))}"),
                ('Aguante', int(me['mst'])), ('Daño', f"x{st.get('dmg', 1):.2f}"), ('Reducción de daño', f"{st.get('dr', 0) * 100:.0f}%"),
                ('Crítico', f"{st.get('crit', 0) * 100:.0f}%"),
                ('Frascos', f"{me['fl']}/{me['mfl'] - me.get('fbl', 0)}  ·  azules {me.get('bfl', 0)}/{me.get('fbl', 0)}"), ('Runas', me['ru'])]
        for i, (k_, v_) in enumerate(rows):
            F.blit(s, 'small', k_, x, yy + i * 19, (200, 195, 185))
            F.blit(s, 'small', str(v_), x + w, yy + i * 19, (245, 238, 220), 'tr')
        # carga y voltereta
        eq = me.get('eq') or [0, 1]
        roll = ar.ROLLS.get(me.get('roll', 'media'), ar.ROLLS['media'])
        yy += len(rows) * 19 + 14
        F.blit(s, 'uib', 'Carga', x, yy, (255, 215, 140))
        f = eq[0] / max(1, eq[1])
        colr = (120, 220, 140) if f <= 0.3 else (220, 210, 120) if f <= 0.7 else (230, 150, 80) if f <= 1.0 else (230, 70, 60)
        pygame.draw.rect(s, (24, 20, 26), (x, yy + 24, w, 10))
        pygame.draw.rect(s, colr, (x, yy + 24, int(w * min(1.0, f)), 10))
        for q in (0.3, 0.7):
            pygame.draw.line(s, (90, 84, 80), (x + w * q, yy + 22), (x + w * q, yy + 36))
        pygame.draw.rect(s, (90, 84, 80), (x, yy + 24, w, 10), 1)
        F.blit(s, 'small', f"{eq[0]:.1f} / {eq[1]:.1f}", x, yy + 40, (220, 215, 205))
        F.blit(s, 'small', f"Voltereta {roll['name'].lower()}", x + w, yy + 40, colr, 'tr')
