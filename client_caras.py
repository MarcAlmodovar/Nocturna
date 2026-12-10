# -*- coding: utf-8 -*-
"""Caras junto a lo que se dice (2026-12-10): el retrato de quien habla al lado del texto, en el cuadro de los vecinos
(client_vecinos.vc_draw_dlg), en el del prólogo (client_prologo.pr_draw_dlg) y en lo que dicen los jefes
(client_jefes.jf_draw_sub). Las caras están diseñadas en caras.py (y las de los jefes que no son personas, en
retrato_bestias.py).
"""
import pygame
import caras
import retrato
import retrato_bestias
import ui


class CarasUI:
    def cf_key(self, who):
        """La clave de la cara: de un vecino (su dict), de una clave o de un nombre."""
        if isinstance(who, dict):
            k = who.get('face') or who.get('k')
            if k and (k in caras.DISENO or k in caras.ALIAS or k in caras.BESTIAS):
                return k
            return caras.de_nombre(who.get('name', ''))
        if who in caras.DISENO or who in caras.ALIAS or who in caras.BESTIAS:
            return who
        return caras.de_nombre(who)

    def cf_img(self, k, w, h):
        """El retrato de k a ese tamaño (o None si no tiene cara)."""
        cache = self.__dict__.setdefault('_cf', {})
        key = (k, w, h)
        if key not in cache:
            img = None
            if k in caras.BESTIAS:
                img = retrato_bestias.render(k, (w, h))
            elif k:
                c = caras.cara(k)
                if c:
                    img = retrato.render(c[0], 'caballero', (w, h), True, c[2], c[1])[0]
            cache[key] = img
        return cache[key]

    def cf_draw(self, s, who, x, y, w=112, h=134, alpha=255):
        """Dibuja la cara de quien habla con su marco. Devuelve True si había cara."""
        img = self.cf_img(self.cf_key(who), w, h)
        if img is None:
            return False
        if alpha < 255:
            img = img.copy()
            img.set_alpha(int(alpha))
        s.blit(img, (x, y))
        pygame.draw.rect(s, ui.GOLD, (x - 1, y - 1, w + 2, h + 2), 1)
        return True
