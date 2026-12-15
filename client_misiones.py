# -*- coding: utf-8 -*-
"""Modo historia: el Diario, el registro de misiones (mixin de GameClient). Datos en misiones.py.

- [J] lo abre y lo cierra (con mando: Y desde el mapa). ↑↓ eligen misión, Intro la sigue (su objetivo sale arriba).
- A la izquierda, las misiones: en curso, rumores (lo que has oído y aún no has aceptado) y cumplidas.
- A la derecha, la elegida: quién, dónde, lo que toca hacer ahora y las entradas del diario, como las escribiría el
  protagonista, de la más antigua a la más nueva.
- Cuando empieza o se cumple una misión, o hay una entrada nueva, sale un aviso.
"""
import pygame
import misiones as MS
import prologo as PR
import molino as MO
import castillo as CG
import llama as LL
import jefes
from ui import panel, GOLD

W, H = 1280, 720


class MisionesUI:
    def qs_init(self):
        self.show_quest = False
        self.qs_sel = 0
        self.qs_track = None        # la misión que sigues (su objetivo va arriba); None = la primera en curso
        self.qs_seen = None         # {k: (estado, nº de entradas)} para los avisos
        self.qs_hits = []

    # ------------------------------------------------------------ estado
    def qs_val(self, src):
        if src == 'pro':
            p = self.pr()
            return p['s'] if p else 'hecho'
        if src == 'mol':
            return self.mol_stage()
        if src == 'a2':
            return self.a2_stage()
        if src == 'cg':
            return self.cg_stage()
        return None

    def qs_cond(self, cond):
        if not cond or not self.story:
            return False
        for part in cond.split(' & '):
            if '==' in part:                                 # 'a2==martir|huida': la etapa es una de esas
                src, sts = part.split('==')
                if self.qs_val(src) not in sts.split('|'):
                    return False
            elif '>=' in part:
                src, st = part.split('>=')
                order = {'pro': PR.STAGES, 'mol': MO.STAGES, 'cg': CG.STAGES, 'a2': LL.STAGES}[src]
                v = self.qs_val(src)
                if v not in order or order.index(v) < order.index(st):
                    return False
            elif part.startswith('me:'):                     # una marca de la partida ('me:a2o': sabes tu origen)
                if not self.me.get(part[3:]):
                    return False
            elif part.startswith('jd:'):
                if part[3:] not in (self.me.get('jd') or []):
                    return False
            elif part.startswith('at:'):
                if part[3:] not in (self.me.get('at') or []):
                    return False
            elif part.startswith('ct:'):
                if part[3:] not in self.ct_opened():
                    return False
            elif part.startswith('pe:'):
                if part[3:] not in self.pe_opened():
                    return False
            elif part.startswith('open:'):
                if part[5:] not in self.cg_opened():
                    return False
            elif part.startswith('casa:'):
                if not self.ca_owned(part[5:]):
                    return False
        return True

    def qs_status(self, q):
        if self.qs_cond(q['done']):
            return 'done'
        if self.qs_cond(q['start']):
            return 'active'
        if self.qs_cond(q.get('rumor')):
            return 'rumor'
        return None

    def qs_entries(self, q):
        return [t for c, t in q['entries'] if self.qs_cond(c)]

    def qs_list(self):
        """[(sección, misión)] en el orden de la pantalla."""
        st = {q['k']: self.qs_status(q) for q in MS.QUESTS}
        out = []
        for sec, _ in MS.SECTIONS:
            for q in MS.QUESTS:
                if st[q['k']] == sec:
                    out.append((sec, q))
        return out

    def qs_goal_of(self, q):
        """(texto, punto) de lo que toca ahora en la misión q, o None."""
        g = q.get('goal')
        if g == 'mol':
            return self.mol_goal()
        if g == 'a2':
            return self.a2_goal()
        if g == 'cg':
            return self.cg_goal()
        if g == 'torre':
            return self.cg_goal_torre()
        if g == 'bosque':
            return self.qs_goal_bosque()
        if g == 'oro':
            return self.de_goal()                     # Acto III (client_desierto.py)
        if g == 'osric':
            a = jefes.ARENAS['puertas']
            return 'Sigue a las barcas hasta donde se acaba el agua, y luego a pie, a las Puertas de la Necrópolis', \
                (a['x'] - a['r'] - 60, a['y'])
        if g == 'bastian':
            a = jefes.ARENAS['nave']
            return 'Sube por la Necrópolis hasta la Catedral de la Llama Velada', (a['box'][0] - 160, a['y'])
        if g == 'lab':
            import catedral as CT
            if 'sacristia' not in self.ct_opened():
                return 'Abre la reja de la sacristía con la llave de Bastian', CT.px('D', (CT.SURFACE,))[2]
            a = jefes.ARENAS['presbiterio']
            if abs(self.px - a['x']) < 1200 and abs(self.py - a['y']) < 1200:
                return 'La Madre Ilse, en el presbiterio', (a['x'], a['y'])
            return 'Baja por la escalera de la sacristía y busca a la Madre', CT.px('^', ('ct_coro',))[0]
        if g == 'reina':
            import hundida as HU
            if not self.hu_in_city(self.px, self.py):
                return 'Ve a la Ciudad hundida, al noroeste del camino de las barcas', HU.px('G')[0]
            a = jefes.ARENAS.get('trono')
            return 'La Reina Ahogada respira en el Salón del Trono del Palacio', \
                ((a['x'], a['y']) if a else HU.px('A')[0])
        if g == 'pro':
            p = self.pr()
            t = PR.GOALS.get(p['s']) if p else None
            return (t, None) if t else None
        return None

    def qs_goal_bosque(self):
        """El perro del Rey: primero el claro del Ciervo, en la linde del Bosque Umbrío; luego, la Perrera Real."""
        jd = self.me.get('jd') or []
        if 'ciervo' not in jd:
            a = jefes.ARENAS['claro']
            u = 1 / (112 ** 2 + 156 ** 2) ** 0.5          # el camino llega al claro por el sureste
            d = a['r'] + 60
            return 'Entra en el Bosque Umbrío por el camino del castillo', (a['x'] + 112 * u * d, a['y'] + 156 * u * d)
        return self.pe_goal()

    def qs_tracked_goal(self):
        """El objetivo que va arriba: el de la misión que sigues; si no, el de la primera en curso que tenga uno."""
        qs = [q for sec, q in self.qs_list() if sec == 'active']
        if self.qs_track:
            qs.sort(key=lambda q: q['k'] != self.qs_track)
        for q in qs:
            g = self.qs_goal_of(q)
            if g:
                return g
        return None

    # ------------------------------------------------------------ avisos
    def qs_update(self, dt):
        if not self.story or not self.me:
            return
        now = {q['k']: (self.qs_status(q), len(self.qs_entries(q))) for q in MS.QUESTS}
        if self.qs_seen is None:
            self.qs_seen = now          # al cargar la partida no se avisa de lo que ya había
            return
        for q in MS.QUESTS:
            old, new = self.qs_seen.get(q['k'], (None, 0)), now[q['k']]
            if new == old:
                continue
            if new[0] == 'done' and old[0] != 'done':
                self.banner('MISIÓN CUMPLIDA', q['name'], 4.0)
                self.sfx.play('grace', 0.5)
            elif new[0] == 'active' and old[0] != 'active':
                self.banner('MISIÓN NUEVA', q['name'], 4.0)
                self.sfx.play('bell', 0.4)
            elif new[0] == 'rumor' and old[0] is None:
                self.notify('Diario: has oído algo («' + q['name'] + '»)  [J]', (220, 205, 170))
            elif new[1] > old[1]:
                self.notify('Diario: «' + q['name'] + '»  [J]', (220, 205, 170))
        self.qs_seen = now

    # ------------------------------------------------------------ teclas
    def qs_can_open(self):
        """El Diario se abre en el juego y desde el mapa, no encima de otros menús ni de las escenas."""
        if self.show_quest:
            return True
        return not (self.grace_menu or self.show_inv or self.shop or self.smith or self.mg_mirla or self.ar_smith or
                    self.ca_menu or self.me.get('dead') or self.pr_blocking() or self.cine)

    def qs_toggle(self):
        self.show_quest = not self.show_quest
        if self.show_quest:
            self.show_map = self.show_inv = self.show_help = False
            lst = self.qs_list()
            keys = [q['k'] for _, q in lst]
            self.qs_sel = keys.index(self.qs_track) if self.qs_track in keys else 0
            self.sfx.play('ui')

    def qs_key(self, k):
        """Teclas con el Diario abierto. True si la ha usado."""
        n = len(self.qs_list())
        if k in (pygame.K_ESCAPE, pygame.K_j):
            self.show_quest = False
        elif k in (pygame.K_UP, pygame.K_w) and n:
            self.qs_sel = (self.qs_sel - 1) % n
        elif k in (pygame.K_DOWN, pygame.K_s) and n:
            self.qs_sel = (self.qs_sel + 1) % n
        elif k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_e) and n:
            sec, q = self.qs_list()[min(self.qs_sel, n - 1)]
            if sec == 'active':
                self.qs_track = None if self.qs_track == q['k'] else q['k']
                self.sfx.play('ui')
        return True

    def qs_click(self, pos):
        for i, r in self.qs_hits:
            if r.collidepoint(pos):
                if self.qs_sel == i:
                    self.qs_key(pygame.K_RETURN)
                self.qs_sel = i
                return True
        return False

    # ------------------------------------------------------------ dibujo
    def qs_draw(self, s):
        F = self.F
        shade = pygame.Surface((W, H), pygame.SRCALPHA)
        shade.fill((4, 4, 10, 170))
        s.blit(shade, (0, 0))
        bx, by, bw, bh = 110, 60, 1060, 600
        panel(s, (bx, by, bw, bh), 240, title='Diario', F=F)
        lst = self.qs_list()
        self.qs_hits = []
        # la lista
        lx, ly = bx + 30, by + 66
        i = 0
        for sec, label in MS.SECTIONS:
            items = [(j, q) for j, (sc, q) in enumerate(lst) if sc == sec]
            if not items:
                continue
            F.blit(s, 'small', label, lx, ly, GOLD)
            pygame.draw.line(s, (110, 90, 60), (lx, ly + 22), (lx + 300, ly + 22), 1)
            ly += 30
            for j, q in items:
                r = pygame.Rect(lx - 6, ly - 3, 316, 30)
                sel = j == self.qs_sel
                if sel:
                    pygame.draw.rect(s, (70, 56, 38), r, border_radius=5)
                    pygame.draw.rect(s, GOLD, r, 1, border_radius=5)
                col = {'active': (240, 230, 210), 'rumor': (200, 190, 170), 'done': (150, 140, 130)}[sec]
                mark = '◆' if (sec == 'active' and (self.qs_track == q['k'] or (self.qs_track is None and j == 0))) else \
                    ('✓' if sec == 'done' else ('…' if sec == 'rumor' else '◇'))
                F.blit(s, 'small', mark, lx + 4, ly + 2, GOLD if mark == '◆' else col)
                F.blit(s, 'ui', q['name'], lx + 26, ly, col)
                if q['kind'] == 'side':
                    F.blit(s, 'tiny', 'secundaria', r.right - 8, ly + 6, (150, 140, 120), 'tr')
                self.qs_hits.append((j, r))
                ly += 34
                i += 1
            ly += 12
        if not lst:
            F.blit(s, 'ui', 'Todavía no hay nada escrito.', lx, ly, (180, 170, 160))
        # la misión elegida
        px_, pw = bx + 370, bw - 400
        pygame.draw.line(s, (90, 76, 56), (px_ - 20, by + 60), (px_ - 20, by + bh - 50), 1)
        if lst:
            self.qs_sel = min(self.qs_sel, len(lst) - 1)
            sec, q = lst[self.qs_sel]
            y = by + 62
            F.blit(s, 'med', q['name'], px_, y, (244, 230, 200))
            y += 40
            F.blit(s, 'small', f"{q['who']}  ·  {q['where']}", px_, y, (190, 176, 150))
            y += 34
            from client import wrap
            if sec == 'active':
                g = self.qs_goal_of(q)
                if g:
                    r = pygame.Rect(px_ - 8, y - 4, pw, 32)
                    pygame.draw.rect(s, (50, 40, 26), r, border_radius=5)
                    pygame.draw.polygon(s, GOLD, [(px_ + 4, y + 12), (px_ + 10, y + 6), (px_ + 16, y + 12), (px_ + 10, y + 18)])
                    F.blit(s, 'ui', g[0], px_ + 26, y + 2, (250, 236, 200))
                    y += 46
            texts = [q['rumor_text']] if sec == 'rumor' else self.qs_entries(q)
            for n, t in enumerate(texts):
                last = n == len(texts) - 1
                for row in wrap(t, F.f['ui'], pw - 30):
                    F.blit(s, 'ui', row, px_ + 14, y, (232, 222, 204) if last else (178, 168, 152))
                    y += 24
                pygame.draw.circle(s, (130, 110, 80), (px_ + 3, y - 24 * len(wrap(t, F.f['ui'], pw - 30)) + 11), 2)
                y += 12
                if y > by + bh - 70:
                    break
            if sec == 'rumor':
                F.blit(s, 'small', 'Solo lo has oído. Quizá alguien te lo pida.', px_, y + 6, (160, 150, 130))
            elif sec == 'done':
                F.blit(s, 'small', 'Cumplida.', px_, y + 6, (170, 200, 150))
        foot = '[↑↓] elegir   [Intro] seguir esta misión   [J] cerrar'
        F.blit(s, 'tiny', foot, bx + bw / 2, by + bh - 28, (170, 160, 140), 'tc')
