# -*- coding: utf-8 -*-
"""Modo historia: la casa del jugador en el cliente (mixin de GameClient). Datos en casas.py, servidor en server_casas.py.

Levanta la casa en el mapa cuando llega el estado del servidor (y la vuelve a dibujar), pone los tejados de los módulos,
los avisos de los muebles, los trofeos encima de los pedestales, los libros de la biblioteca (lo que sabes de los jefes
vencidos), la opción de comprar en el diálogo de Casiano (el mayordomo del Patrono, en Arena Eterna) y el menú de la
constructora para encargar módulos.
"""
import math
import pygame
import casas as CA
import jefes
from data import TILE, D_BED, D_HEARTH, D_ANVIL, D_ALTAR, D_HERBS, D_SHELF, D_PEDESTAL
from ui import panel

W, H = 1280, 720
GOLD = (240, 210, 140)

USE_TEXT = {
    'dormir': 'Has dormido en tu casa. Al morir despertarás aquí.',
    'fuego': 'Descansas junto al fuego. Frascos llenos.',
    'rezar1': 'Santa Brea escucha a quien no le pide hogueras. Llevarás un frasco más.',
    'rezar': 'Rezas un rato. Se está en paz.',
    'hierbas': 'Coges hierbas del jardín: un frasco más.',
    'hierbas_lleno': 'Ya llevas los frascos llenos.',
}
DEED = ('Casiano te da la escritura del solar, doblada en tres. El lacre no es el del Patrono: es una ramita de brezo. '
        '«El dueño prefiere no figurar», dice. «Cobra a tiempo y no pregunta. Como usted.» Has visto ese lacre antes: '
        'debajo de un «No», en las cartas de la castellana del Castillo Gris.')
TROPHY = {  # color y forma del recuerdo de cada jefe en su pedestal
    'ulric': ((150, 150, 160), 'yelmo'), 'gaspar': ((200, 170, 90), 'copa'), 'bestia': ((200, 60, 50), 'piedra'),
    'corvina': ((40, 36, 48), 'pluma'), 'ciervo': ((110, 150, 80), 'asta'),
    'lisandro': ((220, 186, 90), 'collar'),
}


class HogarUI:
    def ca_ui_init(self):
        self.ca_state = None
        self.ca_furn = []
        self._cs_dyn = []
        self.ca_menu = None         # {'slot', 'sel'}: el menú de la constructora
        self.ca_books = 0

    # ------------------------------------------------------------ estado
    def ca_set(self, state):
        st = CA.clean(state)
        if st == self.ca_state and getattr(self, '_ca_gm', None) is self.gm:
            return
        self.ca_state = st
        self._ca_gm = self.gm
        changed = self.gm.set_over(CA.cells(st))
        for (gx, gy) in changed:
            for ty in range(gy * 64, gy * 64 + 64, 8):
                for tx in range(gx * 64, gx * 64 + 64, 8):
                    self.terrain.invalidate(tx, ty)
            if hasattr(self, 'story_decor_changed'):
                self.story_decor_changed(gx * 64 + 32, gy * 64 + 32)
        self.ca_furn = CA.furniture(st)
        self._cs_dyn = [[rect, sty, seed, None, place] for (rect, sty, seed, place) in CA.roofs(st)]

    def ca_owned(self, plot=CA.HOME):
        return CA.owned(self.ca_state, plot)

    def ca_near(self, x, y, kinds, rad=62):
        best, bd = None, rad * rad
        for f in self.ca_furn:
            if f[2] in kinds:
                d2 = (f[0] - x) ** 2 + (f[1] - y) ** 2
                if d2 < bd:
                    best, bd = f, d2
        return best

    # ------------------------------------------------------------ avisos y [E]
    def ca_prompt(self, x, y):
        if not self.story or not self.ca_furn:
            return None
        f = self.ca_near(x, y, (D_BED, D_HEARTH, D_ANVIL, D_ALTAR, D_SHELF, D_PEDESTAL)) or self.ca_near(x, y, (D_HERBS,), 80)
        if f is None:
            return None
        d = f[2]
        if d == D_BED:
            return '[E] Dormir (despertarás aquí)'
        if d == D_HEARTH:
            return '[E] Descansar junto al fuego'
        if d == D_ANVIL:
            return '[E] Forjar en tu yunque'
        if d == D_ALTAR:
            return '[E] Rezar a Santa Brea' + ('' if (self.ca_state or {}).get('bless') else '  (un frasco más)')
        if d == D_HERBS:
            return '[E] Coger hierbas (un frasco)'
        if d == D_SHELF:
            return '[E] Leer'
        if d == D_PEDESTAL:
            k = self.ca_trophy_of(f)
            return f"[E] Mirar el recuerdo de {jefes.DEFS[k]['n']}" if k else 'Un pedestal vacío'
        return None

    def ca_trophy_of(self, f):
        """Qué jefe va en este pedestal: por orden, el primero vencido en el primero (de izquierda a derecha)."""
        peds = sorted((p for p in self.ca_furn if p[2] == D_PEDESTAL), key=lambda q: (q[1], q[0]))
        done = [k for k in (self.me.get('jd') or []) if k in jefes.LORE]
        i = peds.index(f) if f in peds else -1
        return done[i] if 0 <= i < len(done) else None

    def ca_key_e(self):
        """[E] junto a una estantería o un trofeo: se lee en el cliente. Devuelve True si lo ha atendido."""
        if not self.story or not self.ca_furn:
            return False
        f = self.ca_near(self.px, self.py, (D_SHELF, D_PEDESTAL))
        if f is None:
            return False
        if f[2] == D_SHELF:
            # los libros que te has llevado (client_escritos) y lo que sabes de los jefes caídos, uno cada vez
            done = [('b', k) for k in self.es_books()] + [('j', k) for k in (self.me.get('jd') or []) if k in jefes.LORE]
            if not done:
                self.ca_say('Estantería', 'Los estantes esperan. Aquí guardarás los libros que encuentres y lo que vayas '
                                          'sabiendo de los que caigan.')
            else:
                kind, k = done[self.ca_books % len(done)]
                self.ca_books += 1
                if kind == 'b':
                    name, text = self.es_book_text(k)
                    self.ca_say(f'Libro: {name}', text)
                else:
                    L = jefes.LORE[k]
                    self.ca_say(f"Libro: {jefes.DEFS[k]['n']}", L.get('lore', '') + ('  —  «' + L['epitaph'] + '»' if L.get('epitaph') else ''))
            return True
        k = self.ca_trophy_of(f)
        if k:
            L = jefes.LORE[k]
            self.ca_say(jefes.DEFS[k]['n'], '«' + L.get('epitaph', '') + '»')
        return True

    def ca_say(self, who, text):
        """Un texto en el cuadro de diálogo de los vecinos (sin vecino: no se para nadie). who puede ser (nombre, cara):
        la cara de caras.py que se pone (II-f3: Aldren, sin la capucha, a mitad de lo que cuenta)."""
        from client_vecinos import line_time
        n = {'name': who, 'x': self.px, 'y': self.py}
        if isinstance(who, tuple):
            n['name'], n['face'] = who
        self.vc_dlg = {'n': n, 'text': text, 't': 0.0, 'dur': line_time(text) + 2.0}

    def ca_pev(self, pe):
        k = pe[1]
        if k == 'hierbas_no':
            self.notify(f'Las hierbas aún no han vuelto a crecer ({pe[2] // 60 + 1} min)')
        elif k in USE_TEXT:
            self.notify(USE_TEXT[k], (240, 220, 160))
            if k in ('dormir', 'fuego', 'rezar1'):
                self.sfx.play('grace', 0.5)

    def ca_ev(self, ev):
        _, what, k, pid = ev[:4]
        if what == 'buy':
            nm = CA.PLOTS[k]['name']
            self.banner('CASA NUEVA', nm[:1].upper() + nm[1:])
            self.sfx.play('grace', 0.7)
            if pid == self.myid:
                # la escritura: el lacre no es del Patrono (casas.py: el de Remedios, el Primer Velo)
                self.ca_say('La escritura', DEED)
        elif what == 'mod':
            self.notify(f"La constructora ha levantado: {CA.MODULES[k]['name']}", (240, 220, 160))
            self.sfx.play('ui_open', 0.6)

    # ------------------------------------------------------------ vecinos que venden o construyen
    def ca_vc_option(self, n):
        """Opción extra en el diálogo de un vecino: comprar el terreno o abrir el menú de la constructora."""
        if n.get('sells') and not self.ca_owned(n['sells']):
            pl = CA.PLOTS[n['sells']]
            return ('buy', n['sells'], pl['price'])
        if n.get('builds') and self.ca_owned():
            return ('menu',)
        return None

    def ca_choose(self, opt):
        if opt[0] == 'ebano':
            self.eb_open()                   # Ébano canta: subir de nivel (client_ebano)
            return
        if opt[0] == 'a2':
            self.a2_choose(opt)              # Acto II (client_llama)
            return
        if opt[0] == 'mol':
            self.pending_ev.append(['mol', 'acepto'])
            self.vc_dlg = None
            return
        if opt[0] == 'buy':
            if self.me.get('ru', 0) < opt[2]:
                self.notify(f'Te faltan runas: cuesta {opt[2]}', (255, 150, 130))
                self.sfx.play('ui_err', 0.6)
            else:
                self.pending_ev.append(['casa', 'buy', opt[1]])
            self.vc_dlg = None
        elif opt[0] == 'menu':
            self.vc_dlg = None
            self.ca_menu = {'slot': 0, 'sel': 0}
            self.sfx.play('ui_open', 0.6)

    # ------------------------------------------------------------ el menú de la constructora
    def ca_menu_event(self, ev):
        m = self.ca_menu
        if ev.type == pygame.KEYDOWN:
            k = ev.key
            if k in (pygame.K_ESCAPE, pygame.K_e, pygame.K_BACKSPACE):
                self.ca_menu = None
            elif k in (pygame.K_LEFT, pygame.K_a):
                m['slot'] = (m['slot'] - 1) % (CA.GRID_W * CA.GRID_H)
            elif k in (pygame.K_RIGHT, pygame.K_d):
                m['slot'] = (m['slot'] + 1) % (CA.GRID_W * CA.GRID_H)
            elif k in (pygame.K_UP, pygame.K_w):
                m['sel'] = (m['sel'] - 1) % len(CA.MOD_ORDER)
            elif k in (pygame.K_DOWN, pygame.K_s):
                m['sel'] = (m['sel'] + 1) % len(CA.MOD_ORDER)
            elif k in (pygame.K_RETURN, pygame.K_SPACE):
                self.ca_build()
            self.sfx.play('ui', 0.3)
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for kind, i, r in getattr(self, '_ca_hits', ()):
                if r.collidepoint(ev.pos):
                    if kind == 'slot':
                        m['slot'] = i
                    elif kind == 'mod':
                        if m['sel'] == i:
                            self.ca_build()
                        m['sel'] = i
                    elif kind == 'ok':
                        self.ca_build()
                    self.sfx.play('ui', 0.3)
                    break
            else:
                pass

    def ca_build(self):
        m = self.ca_menu
        mk = CA.MOD_ORDER[m['sel']]
        cur = (self.ca_state or {}).get(CA.HOME) or {}
        if cur.get(str(m['slot'])) == mk:
            return
        price = CA.MODULES[mk]['price']
        if self.me.get('ru', 0) < price:
            self.notify(f'Te faltan runas: cuesta {price}', (255, 150, 130))
            self.sfx.play('ui_err', 0.6)
            return
        self.pending_ev.append(['casa', 'mod', m['slot'], mk])

    def ca_draw_menu(self, s):
        m = self.ca_menu
        if not m:
            return
        shade = pygame.Surface((W, H), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 150))
        s.blit(shade, (0, 0))
        bx, by, bw, bh = 140, 80, 1000, 560
        panel(s, (bx, by, bw, bh), 235, title='La casa de la calle del Patrono', F=self.F)
        self.F.blit(s, 'small', 'Maestra Ilduara, constructora del Gremio: «Elige el sitio y el cuarto. Yo pongo las manos; '
                    'tú, las runas.»', bx + bw // 2, by + 62, (220, 210, 190), 'tc')
        hits = []
        cur = (self.ca_state or {}).get(CA.HOME) or {}
        # la cuadrícula del solar (vista desde arriba, la calle abajo)
        gx, gy, cw, ch = bx + 40, by + 120, 120, 96
        self.F.blit(s, 'small', 'El solar', gx, gy - 22, GOLD)
        for i in range(CA.GRID_W * CA.GRID_H):
            c, r = i % CA.GRID_W, i // CA.GRID_W
            rr = pygame.Rect(gx + c * (cw + 6), gy + r * (ch + 6), cw, ch)
            mk = cur.get(str(i))
            col = (70, 60, 50) if mk else (40, 38, 36)
            pygame.draw.rect(s, col, rr, border_radius=6)
            pygame.draw.rect(s, GOLD if m['slot'] == i else (110, 96, 80), rr, 3 if m['slot'] == i else 1, border_radius=6)
            self.F.blit(s, 'small', CA.MODULES[mk]['name'] if mk else 'vacío', rr.centerx, rr.centery - 8,
                        (236, 226, 206) if mk else (130, 120, 110), 'tc')
            hits.append(('slot', i, rr))
        self.F.blit(s, 'tiny', 'la calle queda abajo', gx + (cw * 3 + 12) / 2, gy + 2 * (ch + 6) + 4, (160, 150, 140), 'tc')
        # la lista de cuartos
        lx, ly = bx + 470, by + 120
        self.F.blit(s, 'small', 'Cuartos', lx, ly - 22, GOLD)
        for i, mk in enumerate(CA.MOD_ORDER):
            md = CA.MODULES[mk]
            rr = pygame.Rect(lx, ly + i * 40, 500, 36)
            sel = m['sel'] == i
            if sel:
                pygame.draw.rect(s, (80, 66, 44), rr, border_radius=5)
            pygame.draw.rect(s, GOLD if sel else (90, 80, 70), rr, 1, border_radius=5)
            self.F.blit(s, 'ui', md['name'], rr.x + 12, rr.y + 6, (240, 230, 210))
            ok = self.me.get('ru', 0) >= md['price']
            self.F.blit(s, 'small', f"◈ {md['price']}", rr.right - 12, rr.y + 9, (255, 214, 120) if ok else (255, 130, 110), 'tr')
            hits.append(('mod', i, rr))
        md = CA.MODULES[CA.MOD_ORDER[m['sel']]]
        # descripción y botón
        dy = by + 120 + 2 * (ch + 6) + 40
        words, rows, line = md['desc'].split(), [], ''
        for wd in words:
            t = (line + ' ' + wd).strip()
            if self.F.f['small'].size(t)[0] > 380 and line:
                rows.append(line)
                line = wd
            else:
                line = t
        rows.append(line)
        self.F.blit(s, 'ui', md['name'], gx, dy, GOLD)
        for j, row in enumerate(rows):
            self.F.blit(s, 'small', row, gx, dy + 28 + j * 20, (226, 218, 200))
        okr = pygame.Rect(gx, by + bh - 70, 380, 40)
        same = cur.get(str(m['slot'])) == CA.MOD_ORDER[m['sel']]
        pygame.draw.rect(s, (60, 80, 50) if not same else (50, 48, 46), okr, border_radius=6)
        pygame.draw.rect(s, GOLD, okr, 1, border_radius=6)
        txt = 'Ya está hecho' if same else (f"Levantar aquí ({md['price']} runas)" if not cur.get(str(m['slot'])) else
                                            f"Cambiarlo por este ({md['price']} runas)")
        self.F.blit(s, 'ui', txt, okr.centerx, okr.y + 9, (240, 236, 220), 'tc')
        hits.append(('ok', 0, okr))
        self.F.blit(s, 'small', f"Runas: {self.me.get('ru', 0)}", bx + bw - 24, by + bh - 60, (255, 214, 120), 'tr')
        self.F.blit(s, 'tiny', '←→ sitio · ↑↓ cuarto · Intro levantar · Esc salir', bx + bw - 24, by + bh - 34, (170, 160, 150), 'tr')
        self._ca_hits = hits

    # ------------------------------------------------------------ dibujo: los trofeos
    def ca_items(self, ox, oy):
        out = []
        if not self.story or not self.ca_furn:
            return out
        for f in self.ca_furn:
            if f[2] != D_PEDESTAL or not (-60 < f[0] - ox < W + 60 and -80 < f[1] - oy < H + 60):
                continue
            k = self.ca_trophy_of(f)
            if k:
                out.append((f[1] + 18, 4, (lambda s, ox_, oy_, li, gl, f=f, k=k: self.ca_draw_trophy(s, f, k, ox_, oy_, li))))
        return out

    def ca_draw_trophy(self, s, f, k, ox, oy, lights):
        x, y = f[0] - ox, f[1] + 16 - 48 + 8 - oy
        col, shape = TROPHY.get(k, ((190, 180, 160), 'copa'))
        bob = math.sin(self.t * 1.5 + f[0]) * 1.2
        if shape == 'yelmo':
            pygame.draw.ellipse(s, col, (x - 9, y - 30 + bob, 18, 20))
            pygame.draw.rect(s, (30, 30, 34), (x - 6, y - 22 + bob, 12, 3))
            pygame.draw.line(s, (200, 60, 50), (x, y - 32 + bob), (x, y - 40 + bob), 3)
        elif shape == 'collar':
            # el collar de oro de Lisandro, abierto, con dos eslabones de la cadena
            pygame.draw.ellipse(s, col, (x - 10, y - 30 + bob, 20, 12), 3)
            pygame.draw.circle(s, (250, 226, 130), (x, y - 19 + bob), 3)
            for j in range(2):
                pygame.draw.ellipse(s, (150, 150, 160), (x + 8 + j * 5, y - 22 + bob + j * 4, 6, 4), 1)
        elif shape == 'asta':
            # un trozo de la cornamenta del Ciervo, con su musgo, apoyado en el pedestal
            for sd in (-1, 1):
                pts = [(x, y - 16 + bob), (x + sd * 6, y - 28 + bob), (x + sd * 4, y - 40 + bob)]
                pygame.draw.lines(s, (200, 186, 150), False, pts, 3)
                pygame.draw.line(s, (200, 186, 150), pts[1], (x + sd * 13, y - 34 + bob), 2)
            pygame.draw.circle(s, col, (x, y - 18 + bob), 5)
        elif shape == 'pluma':
            # la pluma de la castellana, de pie en un tintero
            pygame.draw.rect(s, (30, 28, 36), (x - 5, y - 20 + bob, 10, 8))
            pygame.draw.polygon(s, col, [(x, y - 20 + bob), (x + 7, y - 36 + bob), (x + 3, y - 46 + bob), (x - 2, y - 34 + bob)])
            pygame.draw.line(s, (150, 30, 60), (x, y - 20 + bob), (x + 4, y - 44 + bob), 1)
        elif shape == 'piedra':
            # el Resquicio del molino, apagado, en un cuenco de harina
            pygame.draw.ellipse(s, (226, 220, 204), (x - 10, y - 19 + bob, 20, 8))
            pygame.draw.polygon(s, col, [(x, y - 32 + bob), (x + 6, y - 24 + bob), (x, y - 17 + bob), (x - 6, y - 24 + bob)])
            pygame.draw.line(s, (255, 150, 130), (x - 2, y - 28 + bob), (x + 1, y - 25 + bob), 1)
        else:
            pygame.draw.polygon(s, col, [(x - 9, y - 32 + bob), (x + 9, y - 32 + bob), (x + 4, y - 20 + bob), (x - 4, y - 20 + bob)])
            pygame.draw.rect(s, col, (x - 2, y - 20 + bob, 4, 8))
            pygame.draw.rect(s, col, (x - 7, y - 13 + bob, 14, 3))
        lights.append((f[0], f[1] - 30, 50, (255, 230, 170)))
