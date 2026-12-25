# -*- coding: utf-8 -*-
"""Piezas de los pueblos (vista 3/4): vallas, pozos, puestos, barriles, cajas, almiares, carros, farolas, bancos,
tablones, yunques, huertos de hierbas y bancales. Se dibujan como la decoración alta: la base en (ax, ay)."""
import pygame
from data import (D_FENCE_H, D_FENCE_V, D_WELL, D_STALL, D_BARREL, D_CRATES, D_HAY, D_CART, D_LAMP, D_BENCH, D_SIGN,
                  D_ANVIL, D_HERBS, D_CROPS, D_FOUNTAIN, D_DUMMY, D_RACK, D_JARS, D_BED, D_TABLE, D_HEARTH, D_SHELF,
                  D_PEDESTAL, D_ALTAR, D_PORTCULLIS, D_GALLOWS, D_LEVER, D_BARS, D_PERCH, D_BOAT, D_STAKE, D_WAX, D_CANDLES, D_ORGAN, D_BELL,
                  D_VAT, D_MOLD, D_ROOF, D_MELT, D_RIB_L, D_RIB_R, D_SKULL, D_DUNE, D_STORM)
import math
import random
from gfx import shade

WOOD = (118, 84, 52)
WOOD_D = (84, 58, 36)
STONE = (134, 128, 120)
AWN = [((176, 52, 44), (236, 222, 196)), ((52, 92, 150), (230, 224, 206)), ((70, 120, 60), (232, 220, 170)),
       ((196, 150, 40), (120, 60, 30)), ((120, 60, 120), (226, 214, 226)), ((180, 90, 40), (240, 220, 180))]


def _surf(w, h):
    return pygame.Surface((int(w), int(h)), pygame.SRCALPHA)


def _shadow(s, x, y, w, h, a=70):
    pygame.draw.ellipse(s, (0, 0, 0, a), (x - w / 2, y - h / 2, w, h))


def prop(d, r, v):
    """(capas, ax, ay) de una pieza de pueblo."""
    f = {D_FENCE_H: _fence_h, D_FENCE_V: _fence_v, D_WELL: _well, D_STALL: _stall, D_BARREL: _barrel, D_CRATES: _crates,
         D_HAY: _hay, D_CART: _cart, D_LAMP: _lamp, D_BENCH: _bench, D_SIGN: _sign, D_ANVIL: _anvil, D_HERBS: _herbs,
         D_CROPS: _crops, D_FOUNTAIN: _fountain, D_DUMMY: _dummy, D_RACK: _rack, D_JARS: _jars,
         D_BED: _bed, D_TABLE: _table, D_HEARTH: _hearth, D_SHELF: _shelf, D_PEDESTAL: _pedestal, D_ALTAR: _altar,
         D_PORTCULLIS: _portcullis, D_GALLOWS: _gallows, D_LEVER: _lever, D_BARS: _bars, D_PERCH: _perch,
         D_BOAT: _boat, D_STAKE: _stake, D_WAX: _wax, D_CANDLES: _candles, D_ORGAN: _organ, D_BELL: _bell, D_VAT: _vat, D_MOLD: _mold, D_ROOF: _roof,
         D_MELT: _melt, D_RIB_L: _rib_l, D_RIB_R: _rib_r, D_SKULL: _skull, D_DUNE: _dune, D_STORM: _storm}[d]
    return f(r, v)


def _fence_h(r, v):
    W_, H_ = 34, 30
    ax, ay = 17, 24
    s = _surf(W_, H_)
    for x in (1, 31):
        pygame.draw.rect(s, WOOD_D, (x, ay - 20, 4, 22))
        pygame.draw.rect(s, shade(WOOD, 1.15), (x, ay - 21, 4, 3))
    for yy in (ay - 16, ay - 8):
        pygame.draw.rect(s, WOOD, (0, yy, W_, 4))
        pygame.draw.line(s, shade(WOOD, 1.25), (0, yy), (W_, yy), 1)
    return ([(s, False)], ax, ay)


def _fence_v(r, v):
    W_, H_ = 12, 62
    ax, ay = 6, 56
    s = _surf(W_, H_)
    # vista 3/4: los travesaños suben hacia el norte, un poste en cada punta
    for yy in (ay - 32, ay):
        pygame.draw.rect(s, WOOD_D, (ax - 2, yy - 20, 4, 22))
        pygame.draw.rect(s, shade(WOOD, 1.15), (ax - 2, yy - 21, 4, 3))
    for off in (16, 8):
        pygame.draw.line(s, WOOD, (ax, ay - 32 - off), (ax, ay - off), 3)
    return ([(s, False)], ax, ay)


def _well(r, v):
    W_, H_ = 52, 70
    ax, ay = 26, 62
    s = _surf(W_, H_)
    _shadow(s, ax + 3, ay, 46, 14)
    pygame.draw.ellipse(s, shade(STONE, 0.7), (ax - 20, ay - 20, 40, 22))
    pygame.draw.rect(s, STONE, (ax - 20, ay - 22, 40, 14))
    pygame.draw.ellipse(s, shade(STONE, 1.15), (ax - 20, ay - 30, 40, 18))
    pygame.draw.ellipse(s, (24, 34, 48), (ax - 14, ay - 27, 28, 12))
    for i in range(5):
        pygame.draw.line(s, shade(STONE, 0.75), (ax - 18 + i * 9, ay - 20), (ax - 18 + i * 9, ay - 9), 1)
    # tejadillo
    for sd in (-1, 1):
        pygame.draw.rect(s, WOOD_D, (ax + sd * 18 - 2, ay - 52, 4, 30))
    pygame.draw.polygon(s, (120, 64, 44), [(ax - 24, ay - 50), (ax, ay - 64), (ax + 24, ay - 50), (ax + 22, ay - 46), (ax - 22, ay - 46)])
    pygame.draw.line(s, (150, 84, 58), (ax - 24, ay - 50), (ax, ay - 64), 2)
    pygame.draw.line(s, WOOD, (ax - 16, ay - 42), (ax + 16, ay - 42), 3)
    pygame.draw.line(s, (60, 50, 40), (ax + 4, ay - 42), (ax + 4, ay - 32), 1)
    pygame.draw.rect(s, (96, 70, 46), (ax + 1, ay - 33, 7, 6))
    return ([(s, False)], ax, ay)


def _fountain(r, v):
    """La fuente de la Balanza (Puerto de Limhaven): pilón redondo de piedra y, en medio, la balanza de bronce del Gremio
    sobre una columna. Los platillos están igualados: «aquí todo se pesa»."""
    W_, H_ = 130, 150
    ax, ay = 65, 132
    s = _surf(W_, H_)
    _shadow(s, ax + 4, ay - 4, 124, 34, 80)
    cy = ay - 22
    st = (150, 144, 134)
    pygame.draw.ellipse(s, shade(st, 0.62), (ax - 58, cy - 20, 116, 48))          # pared del pilón
    pygame.draw.rect(s, shade(st, 0.8), (ax - 58, cy - 26, 116, 26))
    pygame.draw.ellipse(s, shade(st, 0.8), (ax - 58, cy - 4, 116, 30))
    for i in range(9):
        x = ax - 52 + i * 13
        pygame.draw.line(s, shade(st, 0.6), (x, cy - 22 + abs(i - 4) * 0.6), (x, cy + 8 + (4 - abs(i - 4)) * 1.6), 1)
    pygame.draw.ellipse(s, shade(st, 1.12), (ax - 60, cy - 40, 120, 34))          # borde
    pygame.draw.ellipse(s, (36, 70, 98), (ax - 52, cy - 36, 104, 26))             # agua
    pygame.draw.ellipse(s, (58, 104, 136), (ax - 44, cy - 33, 88, 18), 2)
    pygame.draw.ellipse(s, (90, 140, 170), (ax - 20, cy - 28, 40, 8), 1)
    # columna y balanza
    bz = (150, 112, 60)
    pygame.draw.rect(s, shade(st, 0.95), (ax - 7, cy - 82, 14, 58))
    pygame.draw.rect(s, shade(st, 1.15), (ax - 7, cy - 82, 5, 58))
    pygame.draw.rect(s, shade(st, 1.05), (ax - 11, cy - 86, 22, 6))
    pygame.draw.rect(s, shade(st, 0.8), (ax - 11, cy - 30, 22, 6))
    pygame.draw.line(s, bz, (ax, cy - 86), (ax, cy - 118), 3)
    pygame.draw.circle(s, shade(bz, 1.2), (ax, cy - 120), 4)
    pygame.draw.line(s, bz, (ax - 34, cy - 112), (ax + 34, cy - 112), 3)
    for sd in (-1, 1):
        x = ax + sd * 32
        pygame.draw.line(s, shade(bz, 0.8), (x, cy - 112), (x - 8, cy - 94), 1)
        pygame.draw.line(s, shade(bz, 0.8), (x, cy - 112), (x + 8, cy - 94), 1)
        pygame.draw.ellipse(s, bz, (x - 11, cy - 97, 22, 8))
        pygame.draw.ellipse(s, shade(bz, 1.3), (x - 9, cy - 97, 18, 4))
        # caños: el agua cae de los platillos al pilón
        pygame.draw.line(s, (120, 170, 200), (x, cy - 89), (x + sd * 6, cy - 30), 2)
    return ([(s, False)], ax, ay)


def _dummy(r, v):
    """Muñeco de entrenamiento de la escuela de gladiadores: poste, travesaño y un saco de paja lleno de tajos."""
    W_, H_ = 50, 80
    ax, ay = 25, 72
    s = _surf(W_, H_)
    _shadow(s, ax + 3, ay, 30, 10)
    pygame.draw.rect(s, WOOD_D, (ax - 3, ay - 60, 6, 60))
    pygame.draw.rect(s, WOOD, (ax - 18, ay - 50, 36, 5))
    sack = (190, 166, 110)
    pygame.draw.ellipse(s, sack, (ax - 12, ay - 58, 24, 34))
    pygame.draw.ellipse(s, shade(sack, 1.12), (ax - 9, ay - 56, 10, 22))
    pygame.draw.circle(s, sack, (ax, ay - 64), 8)
    for i in range(3 + v % 3):               # tajos
        y = ay - 52 + i * 7
        pygame.draw.line(s, shade(sack, 0.6), (ax - 8, y), (ax + 6, y + 4), 1)
    pygame.draw.line(s, (120, 60, 40), (ax - 9, ay - 41), (ax + 9, ay - 41), 2)
    for sd in (-1, 1):                         # paja que asoma
        pygame.draw.line(s, (220, 196, 120), (ax + sd * 18, ay - 48), (ax + sd * 22, ay - 44), 1)
    return ([(s, False)], ax, ay)


def _rack(r, v):
    """Armero de pared: lanzas, espadas de madera, un escudo redondo y un tridente (la red del reciario cuelga al lado)."""
    W_, H_ = 40, 78
    ax, ay = 20, 70
    s = _surf(W_, H_)
    _shadow(s, ax + 3, ay, 36, 8)
    pygame.draw.rect(s, WOOD_D, (ax - 17, ay - 8, 34, 6))
    pygame.draw.rect(s, WOOD_D, (ax - 17, ay - 50, 34, 4))
    for sd in (-1, 1):
        pygame.draw.rect(s, WOOD, (ax + sd * 15 - 2, ay - 54, 4, 52))
    kinds = ['lanza', 'espada', 'tridente', 'espada', 'lanza']
    for i, x in enumerate(range(ax - 11, ax + 12, 6)):
        k = kinds[(i + v) % len(kinds)]
        if k == 'lanza':
            pygame.draw.line(s, (120, 92, 60), (x, ay - 4), (x, ay - 66), 2)
            pygame.draw.polygon(s, (170, 170, 176), [(x - 2, ay - 64), (x + 2, ay - 64), (x, ay - 72)])
        elif k == 'tridente':
            pygame.draw.line(s, (120, 92, 60), (x, ay - 4), (x, ay - 62), 2)
            pygame.draw.line(s, (170, 170, 176), (x - 3, ay - 62), (x + 3, ay - 62), 1)
            for dx in (-3, 0, 3):
                pygame.draw.line(s, (170, 170, 176), (x + dx, ay - 62), (x + dx, ay - 70), 1)
        else:
            pygame.draw.line(s, (150, 120, 80), (x, ay - 6), (x, ay - 44), 3)
            pygame.draw.line(s, (90, 66, 44), (x - 3, ay - 14), (x + 3, ay - 14), 2)
    pygame.draw.circle(s, (130, 60, 40), (ax + 12, ay - 28), 8)
    pygame.draw.circle(s, (170, 150, 90), (ax + 12, ay - 28), 3)
    return ([(s, False)], ax, ay)


def _jars(r, v):
    """Tinajas de barro para el agua y el aceite, a la sombra de una pared."""
    W_, H_ = 54, 50
    ax, ay = 27, 44
    s = _surf(W_, H_)
    _shadow(s, ax + 3, ay, 48, 12)
    clay = [(176, 104, 64), (190, 124, 80), (160, 96, 62)][v % 3]
    for i, (dx, h, w) in enumerate(((-12, 30, 20), (10, 36, 24), (0, 22, 16))[:2 + v % 2]):
        x = ax + dx
        c = shade(clay, 1.0 - i * 0.05)
        pygame.draw.ellipse(s, c, (x - w / 2, ay - h, w, h))
        pygame.draw.ellipse(s, shade(c, 1.2), (x - w / 2 + 3, ay - h + 4, w / 3, h - 10))
        pygame.draw.ellipse(s, shade(c, 0.7), (x - w / 4, ay - h - 2, w / 2, 6))
        pygame.draw.line(s, shade(c, 0.75), (x - w / 2 + 2, ay - h * 0.55), (x + w / 2 - 2, ay - h * 0.55), 1)
    return ([(s, False)], ax, ay)


# ------------------------------------------------------------------------------------------ muebles de la casa
def _bed(r, v):
    """Cama de madera con colcha de lana y almohada, vista desde arriba en 3/4 (la cabecera contra la pared de atrás)."""
    W_, H_ = 40, 70
    ax, ay = 20, 62
    s = _surf(W_, H_)
    _shadow(s, ax + 3, ay, 38, 10)
    pygame.draw.rect(s, WOOD_D, (ax - 17, ay - 60, 34, 12))                    # cabecera
    pygame.draw.rect(s, shade(WOOD, 1.1), (ax - 17, ay - 60, 34, 3))
    pygame.draw.rect(s, WOOD, (ax - 16, ay - 50, 32, 46))                       # bastidor
    quilt = [(150, 50, 50), (60, 90, 130), (90, 110, 70)][v % 3]
    pygame.draw.rect(s, (226, 220, 204), (ax - 13, ay - 48, 26, 10), border_radius=3)   # almohada
    pygame.draw.rect(s, quilt, (ax - 15, ay - 38, 30, 32), border_radius=2)
    for i in range(3):
        pygame.draw.line(s, shade(quilt, 1.25), (ax - 15, ay - 32 + i * 9), (ax + 14, ay - 32 + i * 9), 1)
    pygame.draw.rect(s, shade(quilt, 0.7), (ax - 15, ay - 8, 30, 4))
    pygame.draw.rect(s, WOOD_D, (ax - 17, ay - 6, 34, 6))                       # pie
    return ([(s, False)], ax, ay)


def _table(r, v):
    W_, H_ = 46, 48
    ax, ay = 23, 40
    s = _surf(W_, H_)
    _shadow(s, ax + 3, ay, 44, 10)
    for x in (ax - 17, ax + 14):
        pygame.draw.rect(s, WOOD_D, (x, ay - 16, 4, 16))
    pygame.draw.rect(s, WOOD, (ax - 20, ay - 30, 40, 16))
    pygame.draw.rect(s, shade(WOOD, 1.2), (ax - 20, ay - 30, 40, 3))
    pygame.draw.rect(s, WOOD_D, (ax - 20, ay - 16, 40, 3))
    # encima: una vela, un cuenco y un pan
    pygame.draw.rect(s, (230, 220, 190), (ax - 12, ay - 38, 4, 9))
    pygame.draw.circle(s, (255, 210, 120), (ax - 10, ay - 40), 2)
    pygame.draw.ellipse(s, (150, 110, 80), (ax - 2, ay - 28, 12, 6))
    pygame.draw.ellipse(s, (200, 160, 100), (ax + 10, ay - 28, 8, 5))
    return ([(s, False)], ax, ay)


def _hearth(r, v):
    """El hogar: chimenea de piedra con su fuego y la olla (la luz y las chispas las pone el mapa)."""
    W_, H_ = 52, 84
    ax, ay = 26, 74
    s = _surf(W_, H_)
    _shadow(s, ax + 3, ay, 50, 10)
    st = (120, 112, 104)
    pygame.draw.rect(s, shade(st, 0.9), (ax - 14, ay - 82, 28, 40))             # tiro
    pygame.draw.rect(s, st, (ax - 24, ay - 46, 48, 46))
    pygame.draw.rect(s, shade(st, 1.15), (ax - 26, ay - 50, 52, 6))
    for y in range(ay - 40, ay - 2, 8):
        pygame.draw.line(s, shade(st, 0.7), (ax - 24, y), (ax + 24, y), 1)
    pygame.draw.rect(s, (26, 18, 14), (ax - 14, ay - 30, 28, 28))
    pygame.draw.ellipse(s, (26, 18, 14), (ax - 14, ay - 38, 28, 16))
    for i, c in enumerate(((255, 120, 40), (255, 190, 80), (255, 240, 170))):
        pygame.draw.polygon(s, c, [(ax - 9 + i * 3, ay - 4), (ax - 2 + i, ay - 22 + i * 5), (ax + 9 - i * 3, ay - 4)])
    pygame.draw.rect(s, (60, 40, 30), (ax - 10, ay - 5, 20, 4))
    pygame.draw.ellipse(s, (40, 38, 40), (ax - 7, ay - 30, 14, 10))             # olla
    return ([(s, False)], ax, ay)


def _shelf(r, v):
    """Estantería llena de libros de lomos de colores (y algún hueco y una calavera)."""
    W_, H_ = 34, 84
    ax, ay = 17, 76
    s = _surf(W_, H_)
    _shadow(s, ax + 3, ay, 34, 8)
    pygame.draw.rect(s, WOOD_D, (ax - 16, ay - 74, 32, 74))
    pygame.draw.rect(s, shade(WOOD, 1.1), (ax - 16, ay - 74, 32, 4))
    rr = random.Random(v * 7 + 3)
    for k in range(4):
        y = ay - 68 + k * 17
        pygame.draw.rect(s, WOOD, (ax - 14, y + 14, 28, 3))
        x = ax - 13
        while x < ax + 12:
            w = rr.randint(3, 5)
            h = rr.randint(10, 14)
            if rr.random() < 0.1:
                x += w
                continue
            c = rr.choice(((140, 40, 40), (40, 70, 120), (60, 100, 60), (150, 120, 60), (90, 60, 90), (190, 180, 160)))
            pygame.draw.rect(s, c, (x, y + 14 - h, w, h))
            pygame.draw.line(s, shade(c, 1.3), (x, y + 16 - h), (x + w - 1, y + 16 - h), 1)
            x += w
    return ([(s, False)], ax, ay)


def _pedestal(r, v):
    """Pedestal de piedra para un trofeo (el trofeo de cada jefe lo pone el cliente encima)."""
    W_, H_ = 34, 56
    ax, ay = 17, 48
    s = _surf(W_, H_)
    _shadow(s, ax + 3, ay, 32, 9)
    st = (150, 144, 136)
    pygame.draw.rect(s, shade(st, 0.8), (ax - 13, ay - 10, 26, 10))
    pygame.draw.rect(s, st, (ax - 9, ay - 34, 18, 26))
    pygame.draw.rect(s, shade(st, 1.2), (ax - 9, ay - 34, 5, 26))
    pygame.draw.rect(s, shade(st, 1.1), (ax - 13, ay - 40, 26, 7))
    pygame.draw.rect(s, (180, 150, 80), (ax - 6, ay - 24, 12, 6))               # placa
    return ([(s, False)], ax, ay)


def _altar(r, v):
    """Altar de Santa Brea de las Redes: una mesa de piedra con velas y la red de la santa colgada detrás."""
    W_, H_ = 70, 90
    ax, ay = 35, 80
    s = _surf(W_, H_)
    _shadow(s, ax + 3, ay, 62, 12)
    # la red, colgada de dos palos
    for x in (ax - 26, ax + 26):
        pygame.draw.line(s, WOOD_D, (x, ay - 84), (x, ay - 30), 3)
    for i in range(8):
        y = ay - 80 + i * 6
        pygame.draw.line(s, (170, 160, 130), (ax - 26, y), (ax + 26, y + 2 * (i % 2)), 1)
    for i in range(9):
        x = ax - 24 + i * 6
        pygame.draw.line(s, (170, 160, 130), (x, ay - 80), (x + 2, ay - 34), 1)
    st = (170, 164, 150)
    pygame.draw.rect(s, shade(st, 0.8), (ax - 24, ay - 22, 48, 22))
    pygame.draw.rect(s, st, (ax - 26, ay - 28, 52, 8))
    for i, x in enumerate((ax - 18, ax - 8, ax + 6, ax + 16)):
        h = 10 + (i * 5) % 9
        pygame.draw.rect(s, (236, 226, 200), (x, ay - 28 - h, 4, h))
        pygame.draw.circle(s, (255, 214, 130), (x + 2, ay - 30 - h), 2)
    pygame.draw.circle(s, (120, 150, 170), (ax, ay - 34), 5)                      # una concha
    return ([(s, False)], ax, ay)


IRON = (62, 62, 68)


def _portcullis(r, v):
    """Un tramo de rastrillo (una casilla): rejilla de hierro con puntas abajo, entre los muros. Va de muro a muro."""
    W_, H_ = 32, 60
    ax, ay = 16, 52
    s = _surf(W_, H_)
    top = ay - 50
    pygame.draw.rect(s, (40, 38, 40), (0, top, W_, 50))                          # la sombra del pasadizo, detrás
    for x in (3, 11, 19, 27):
        pygame.draw.rect(s, IRON, (x, top, 3, 52))
        pygame.draw.line(s, shade(IRON, 1.5), (x, top), (x, top + 50), 1)
        pygame.draw.polygon(s, shade(IRON, 1.2), [(x - 1, ay), (x + 4, ay), (x + 1.5, ay + 5)])
    for y in (top + 8, top + 24, top + 40):
        pygame.draw.rect(s, shade(IRON, 0.85), (0, y, W_, 3))
        pygame.draw.line(s, shade(IRON, 1.4), (0, y), (W_, y), 1)
    for x in (4, 12, 20, 28):                                                     # remaches
        for y in (top + 9, top + 25, top + 41):
            pygame.draw.circle(s, (120, 116, 110), (x, y), 1)
    return ([(s, False)], ax, ay)


def _bars(r, v):
    """Reja de celda (una casilla): barrotes de hierro de suelo a techo, con un travesaño."""
    W_, H_ = 32, 50
    ax, ay = 16, 44
    s = _surf(W_, H_)
    top = ay - 40
    pygame.draw.rect(s, shade(IRON, 0.8), (0, top, W_, 4))
    pygame.draw.rect(s, shade(IRON, 0.8), (0, ay - 22, W_, 3))
    for x in (2, 8, 14, 20, 26):
        pygame.draw.rect(s, IRON, (x, top, 3, 41))
        pygame.draw.line(s, shade(IRON, 1.6), (x, top), (x, ay), 1)
    return ([(s, False)], ax, ay)


def _lever(r, v):
    """La palanca de la reja: una caja de hierro en la pared, con la barra hacia arriba (cerrada) o abajo (abierta)."""
    W_, H_ = 30, 48
    ax, ay = 15, 42
    s = _surf(W_, H_)
    _shadow(s, ax + 2, ay, 20, 6)
    pygame.draw.rect(s, (90, 86, 80), (ax - 7, ay - 22, 14, 22))
    pygame.draw.rect(s, (120, 116, 108), (ax - 7, ay - 22, 14, 3))
    pygame.draw.line(s, IRON, (ax, ay - 16), (ax + 9, ay - 36), 4)
    pygame.draw.circle(s, (150, 40, 34), (ax + 9, ay - 37), 4)
    pygame.draw.circle(s, (200, 70, 60), (ax + 8, ay - 38), 1)
    return ([(s, False)], ax, ay)


def _gallows(r, v):
    """La horca del patio del Castillo Gris, donde colgaron a Aldric: dos postes, el travesaño y la soga, que el viento
    todavía mueve. Debajo, la tarima."""
    W_, H_ = 80, 120
    ax, ay = 40, 110
    s = _surf(W_, H_)
    _shadow(s, ax + 4, ay, 74, 14)
    pygame.draw.rect(s, WOOD_D, (ax - 34, ay - 14, 68, 14))                     # tarima
    pygame.draw.rect(s, shade(WOOD, 1.05), (ax - 34, ay - 16, 68, 4))
    for i in range(6):
        pygame.draw.line(s, WOOD_D, (ax - 34 + i * 12, ay - 12), (ax - 34 + i * 12, ay), 1)
    for x in (ax - 26, ax + 22):                                                  # postes
        pygame.draw.rect(s, WOOD, (x, ay - 104, 6, 92))
        pygame.draw.line(s, shade(WOOD, 1.25), (x, ay - 104), (x, ay - 12), 1)
    pygame.draw.rect(s, WOOD_D, (ax - 30, ay - 108, 60, 7))                       # travesaño
    pygame.draw.rect(s, shade(WOOD, 1.2), (ax - 30, ay - 108, 60, 2))
    pygame.draw.line(s, WOOD_D, (ax - 26, ay - 90), (ax - 12, ay - 104), 3)       # tornapuntas
    pygame.draw.line(s, WOOD_D, (ax + 26, ay - 90), (ax + 12, ay - 104), 3)
    pygame.draw.line(s, (170, 150, 110), (ax + 2, ay - 101), (ax + 4, ay - 66), 2)   # la soga, vacía
    pygame.draw.ellipse(s, (170, 150, 110), (ax - 2, ay - 68, 12, 12), 2)
    return ([(s, False)], ax, ay)


def _raven(s, x, y, face, r):
    """Un cuervo posado (de lado): cuerpo, cola, cabeza y pico; face = 1 mira a la derecha, -1 a la izquierda."""
    bk, hi = (22, 20, 28), (64, 62, 84)
    pygame.draw.ellipse(s, bk, (x - 7, y - 9, 14, 10))
    pygame.draw.polygon(s, bk, [(x - 5 * face, y - 5), (x - 12 * face, y - 1), (x - 11 * face, y + 1), (x - 4 * face, y - 2)])
    pygame.draw.circle(s, bk, (x + 5 * face, y - 10), 4)
    pygame.draw.polygon(s, (50, 46, 40), [(x + 8 * face, y - 11), (x + 13 * face, y - 9), (x + 8 * face, y - 8)])
    pygame.draw.line(s, hi, (x - 4, y - 8), (x + 3, y - 8), 1)
    pygame.draw.circle(s, (200, 190, 150), (x + 6 * face, y - 11), 1)
    pygame.draw.line(s, (60, 50, 40), (x - 1, y), (x - 1, y + 2), 1)
    pygame.draw.line(s, (60, 50, 40), (x + 2, y), (x + 2, y + 2), 1)


def _perch(r, v):
    """Percha de los cuervos de Lady Corvina: un poste de hierro con dos brazos y dos o tres cuervos que miran a la
    escalera. Debajo, plumas y excrementos."""
    W_, H_ = 70, 110
    ax, ay = 35, 100
    s = _surf(W_, H_)
    rr = random.Random(v * 31 + 7)
    _shadow(s, ax + 4, ay, 40, 10)
    for i in range(6):                                                              # lo que cae de arriba
        pygame.draw.circle(s, (196, 192, 180), (ax + rr.randint(-16, 16), ay + rr.randint(-4, 3)), 1)
    for i in range(3):                                                              # plumas
        fx, fy = ax + rr.randint(-18, 18), ay + rr.randint(-3, 4)
        pygame.draw.line(s, (30, 28, 36), (fx - 3, fy), (fx + 3, fy - 1), 2)
    iron = (62, 60, 66)
    pygame.draw.rect(s, shade(iron, 0.8), (ax - 9, ay - 6, 18, 6))                   # pie
    pygame.draw.rect(s, iron, (ax - 2, ay - 92, 4, 88))                             # poste
    pygame.draw.line(s, shade(iron, 1.5), (ax - 2, ay - 92), (ax - 2, ay - 6), 1)
    pygame.draw.rect(s, iron, (ax - 26, ay - 80, 52, 4))                            # brazo alto
    pygame.draw.rect(s, iron, (ax - 18, ay - 52, 36, 3))                            # brazo bajo
    pygame.draw.circle(s, shade(iron, 1.3), (ax, ay - 94), 4)
    spots = [(ax - 20, ay - 80), (ax + 18, ay - 80), (ax - 12, ay - 52), (ax + 12, ay - 52)]
    rr.shuffle(spots)
    for (x, y) in spots[:rr.randint(2, 3)]:
        _raven(s, x, y, 1 if x < ax else -1, rr)
    return ([(s, False)], ax, ay)


def rug(edges):
    """Una casilla de 32×32 de la alfombra de la Castellana: roja con orla dorada en los lados donde acaba.
    edges = (norte, sur, oeste, este) True donde no sigue."""
    s = pygame.Surface((32, 32), pygame.SRCALPHA)
    red, dark, gold = (118, 30, 36), (84, 20, 26), (176, 140, 70)
    s.fill(red)
    for y in range(0, 32, 4):
        pygame.draw.line(s, shade(red, 0.92 if (y // 4) % 2 else 1.04), (0, y), (31, y), 1)
    n, so, w, e = edges
    if w:
        pygame.draw.rect(s, dark, (0, 0, 5, 32)); pygame.draw.line(s, gold, (3, 0), (3, 31), 1)
    if e:
        pygame.draw.rect(s, dark, (27, 0, 5, 32)); pygame.draw.line(s, gold, (28, 0), (28, 31), 1)
    if n:
        pygame.draw.rect(s, dark, (0, 0, 32, 5)); pygame.draw.line(s, gold, (0, 3), (31, 3), 1)
    if so:
        pygame.draw.rect(s, dark, (0, 27, 32, 5)); pygame.draw.line(s, gold, (0, 28), (31, 28), 1)
    if not (w or e):                                                                # el cuervo bordado, en el centro
        pygame.draw.polygon(s, shade(gold, 0.8), [(16, 11), (22, 16), (16, 21), (10, 16)], 1)
    return s


_COBBLE = {}


def cobble(v):
    """Losa de empedrado de 32×32 (4 variantes) para las calles de ciudad."""
    v %= 4
    s = _COBBLE.get(v)
    if s is None:
        r = random.Random(900 + v)
        s = pygame.Surface((32, 32))
        s.fill((86, 80, 74))
        for row in range(4):
            y = row * 8
            off = (row % 2) * 5 + r.randint(-1, 1)
            x = -off
            while x < 32:
                w = r.randint(7, 11)
                c = shade((146, 138, 124), r.uniform(0.84, 1.1))
                pygame.draw.rect(s, c, (x + 1, y + 1, w - 1, 7), border_radius=2)
                pygame.draw.line(s, shade(c, 1.15), (x + 2, y + 1), (x + w - 2, y + 1), 1)
                x += w
        _COBBLE[v] = s
    return s


def _stall(r, v):
    W_, H_ = 66, 64
    ax, ay = 33, 56
    s = _surf(W_, H_)
    c1, c2 = AWN[v % len(AWN)]
    _shadow(s, ax + 3, ay, 62, 12)
    # mostrador
    pygame.draw.rect(s, WOOD_D, (ax - 28, ay - 18, 56, 18))
    pygame.draw.rect(s, WOOD, (ax - 30, ay - 24, 60, 8))
    pygame.draw.line(s, shade(WOOD, 1.3), (ax - 30, ay - 24), (ax + 30, ay - 24), 1)
    # género encima: frutas, panes o telas según el puesto
    for i in range(7):
        x = ax - 24 + i * 8
        if v % 3 == 0:
            pygame.draw.circle(s, [(200, 60, 40), (230, 170, 40), (120, 170, 60)][i % 3], (x, ay - 27), 4)
        elif v % 3 == 1:
            pygame.draw.ellipse(s, (196, 146, 80), (x - 4, ay - 31, 9, 6))
        else:
            pygame.draw.rect(s, [(150, 50, 60), (60, 90, 150), (200, 180, 120)][i % 3], (x - 3, ay - 33, 7, 8))
    for sd in (-1, 1):
        pygame.draw.rect(s, WOOD_D, (ax + sd * 28 - 2, ay - 52, 4, 30))
    # toldo a rayas
    for i in range(8):
        pygame.draw.polygon(s, c1 if i % 2 == 0 else c2, [(ax - 32 + i * 8, ay - 56), (ax - 24 + i * 8, ay - 56),
                                                            (ax - 23 + i * 8, ay - 44), (ax - 31 + i * 8, ay - 44)])
    for i in range(8):
        pygame.draw.circle(s, c1 if i % 2 == 0 else c2, (ax - 27 + i * 8, ay - 44), 4, draw_top_right=False, draw_top_left=False,
                           draw_bottom_left=True, draw_bottom_right=True)
    pygame.draw.line(s, shade(c1, 0.6), (ax - 32, ay - 56), (ax + 32, ay - 56), 2)
    return ([(s, False)], ax, ay)


def _barrel(r, v):
    W_, H_ = 24, 32
    ax, ay = 12, 28
    s = _surf(W_, H_)
    _shadow(s, ax + 2, ay, 20, 7)
    pygame.draw.rect(s, (104, 70, 42), (ax - 8, ay - 22, 16, 22), border_radius=4)
    pygame.draw.rect(s, (130, 90, 56), (ax - 8, ay - 22, 7, 22), border_radius=4)
    for yy in (ay - 18, ay - 6):
        pygame.draw.line(s, (60, 56, 56), (ax - 8, yy), (ax + 7, yy), 2)
    pygame.draw.ellipse(s, (150, 108, 68), (ax - 8, ay - 26, 16, 7))
    pygame.draw.ellipse(s, (84, 58, 36), (ax - 8, ay - 26, 16, 7), 1)
    return ([(s, False)], ax, ay)


def _crates(r, v):
    W_, H_ = 40, 44
    ax, ay = 20, 38
    s = _surf(W_, H_)
    _shadow(s, ax + 2, ay, 36, 8)

    def box(x, y, w, h):
        pygame.draw.rect(s, (150, 112, 70), (x, y, w, h))
        pygame.draw.rect(s, (176, 134, 86), (x, y, w, 5))
        pygame.draw.rect(s, (96, 68, 40), (x, y, w, h), 1)
        pygame.draw.line(s, (110, 80, 50), (x + 2, y + 6), (x + w - 3, y + h - 2), 2)
    box(ax - 17, ay - 16, 18, 16)
    box(ax + 1, ay - 14, 16, 14)
    if v % 2 == 0:
        box(ax - 10, ay - 31, 17, 15)
    return ([(s, False)], ax, ay)


def _hay(r, v):
    W_, H_ = 44, 36
    ax, ay = 22, 30
    s = _surf(W_, H_)
    _shadow(s, ax + 2, ay, 40, 10)
    pygame.draw.ellipse(s, (170, 140, 64), (ax - 19, ay - 26, 38, 30))
    pygame.draw.ellipse(s, (206, 176, 90), (ax - 17, ay - 28, 30, 22))
    for _ in range(22):
        x, y = ax + r.uniform(-15, 15), ay - r.uniform(4, 24)
        pygame.draw.line(s, (226, 200, 116) if r.random() < 0.5 else (150, 120, 54), (x, y), (x + r.uniform(-3, 3), y + 4), 1)
    return ([(s, False)], ax, ay)


def _cart(r, v):
    W_, H_ = 62, 44
    ax, ay = 30, 36
    s = _surf(W_, H_)
    _shadow(s, ax + 3, ay, 56, 10)
    pygame.draw.rect(s, WOOD_D, (ax - 22, ay - 22, 40, 12))
    pygame.draw.rect(s, WOOD, (ax - 22, ay - 26, 40, 5))
    if v % 2 == 0:
        pygame.draw.ellipse(s, (206, 176, 90), (ax - 20, ay - 36, 36, 16))
    else:
        for i in range(3):
            pygame.draw.rect(s, (150, 112, 70), (ax - 18 + i * 12, ay - 34, 10, 9))
    pygame.draw.line(s, WOOD, (ax + 18, ay - 16), (ax + 30, ay - 10), 3)
    for x in (ax - 14, ax + 10):
        pygame.draw.circle(s, (70, 50, 34), (x, ay - 6), 8)
        pygame.draw.circle(s, (120, 90, 60), (x, ay - 6), 8, 2)
        pygame.draw.circle(s, (60, 44, 30), (x, ay - 6), 2)
    return ([(s, False)], ax, ay)


def _lamp(r, v):
    W_, H_ = 22, 72
    ax, ay = 11, 66
    s = _surf(W_, H_)
    _shadow(s, ax + 2, ay, 14, 5)
    pygame.draw.rect(s, (48, 44, 46), (ax - 2, ay - 50, 4, 50))
    pygame.draw.rect(s, (60, 56, 58), (ax - 4, ay - 4, 8, 4))
    pygame.draw.line(s, (48, 44, 46), (ax, ay - 50), (ax + 6, ay - 54), 2)
    pygame.draw.rect(s, (40, 36, 40), (ax + 1, ay - 60, 10, 12))
    pygame.draw.rect(s, (255, 206, 120), (ax + 3, ay - 58, 6, 8))
    pygame.draw.polygon(s, (40, 36, 40), [(ax, ay - 60), (ax + 12, ay - 60), (ax + 6, ay - 65)])
    return ([(s, False)], ax, ay)


def _bench(r, v):
    W_, H_ = 38, 24
    ax, ay = 19, 18
    s = _surf(W_, H_)
    _shadow(s, ax + 2, ay, 34, 6, 50)
    for x in (ax - 13, ax + 11):
        pygame.draw.rect(s, WOOD_D, (x, ay - 8, 3, 9))
    pygame.draw.rect(s, WOOD, (ax - 16, ay - 12, 32, 6))
    pygame.draw.line(s, shade(WOOD, 1.3), (ax - 16, ay - 12), (ax + 15, ay - 12), 1)
    return ([(s, False)], ax, ay)


def _sign(r, v):
    W_, H_ = 40, 52
    ax, ay = 20, 46
    s = _surf(W_, H_)
    _shadow(s, ax + 2, ay, 30, 7)
    for x in (ax - 14, ax + 12):
        pygame.draw.rect(s, WOOD_D, (x, ay - 38, 3, 38))
    pygame.draw.rect(s, (110, 80, 52), (ax - 17, ay - 40, 34, 22))
    pygame.draw.rect(s, (78, 56, 36), (ax - 17, ay - 40, 34, 22), 1)
    pygame.draw.polygon(s, (90, 64, 42), [(ax - 19, ay - 40), (ax, ay - 46), (ax + 19, ay - 40)])
    for i in range(3 if v % 2 == 0 else 2):
        x = ax - 13 + i * 10
        pygame.draw.rect(s, (226, 212, 176), (x, ay - 37 + (i % 2) * 2, 8, 11))
        pygame.draw.line(s, (120, 100, 80), (x + 1, ay - 33 + (i % 2) * 2), (x + 6, ay - 33 + (i % 2) * 2), 1)
    return ([(s, False)], ax, ay)


def _anvil(r, v):
    W_, H_ = 36, 30
    ax, ay = 18, 26
    s = _surf(W_, H_)
    _shadow(s, ax + 2, ay, 30, 8)
    pygame.draw.ellipse(s, (96, 68, 44), (ax - 10, ay - 8, 20, 9))
    pygame.draw.rect(s, (110, 78, 50), (ax - 9, ay - 14, 18, 10))
    pygame.draw.rect(s, (60, 60, 66), (ax - 4, ay - 20, 8, 7))
    pygame.draw.polygon(s, (78, 78, 86), [(ax - 14, ay - 24), (ax + 9, ay - 24), (ax + 16, ay - 21), (ax + 9, ay - 19), (ax - 12, ay - 19)])
    pygame.draw.line(s, (150, 150, 160), (ax - 13, ay - 24), (ax + 9, ay - 24), 1)
    return ([(s, False)], ax, ay)


def _herbs(r, v):
    """Bancal de hierbas de Mirla: tierra oscura y matas de colores (brezo, salvia, caléndula)."""
    W_, H_ = 34, 26
    ax, ay = 17, 20
    s = _surf(W_, H_)
    pygame.draw.rect(s, (70, 50, 36), (ax - 15, ay - 14, 30, 14), border_radius=3)
    pygame.draw.rect(s, (96, 70, 46), (ax - 15, ay - 14, 30, 14), 2, border_radius=3)
    cols = [(150, 90, 170), (120, 160, 110), (230, 160, 50), (180, 120, 200)]
    for i in range(6):
        x, y = ax - 11 + (i % 3) * 11, ay - 10 + (i // 3) * 6
        c = cols[(v + i) % len(cols)]
        for _ in range(4):
            pygame.draw.line(s, (70, 120, 60), (x, y + 2), (x + r.uniform(-3, 3), y - 4), 1)
        pygame.draw.circle(s, c, (x, y - 4), 3)
    return ([(s, False)], ax, ay)


def _crops(r, v):
    """Bancal de huerta: surcos con coles, puerros o trigo joven."""
    W_, H_ = 34, 26
    ax, ay = 17, 20
    s = _surf(W_, H_)
    pygame.draw.rect(s, (92, 66, 44), (ax - 16, ay - 14, 32, 14))
    for i in range(3):
        y = ay - 11 + i * 5
        pygame.draw.line(s, (70, 50, 34), (ax - 15, y + 2), (ax + 15, y + 2), 1)
        for j in range(5):
            x = ax - 13 + j * 6
            if v % 3 == 0:
                pygame.draw.circle(s, (110, 160, 80), (x, y), 3)
            elif v % 3 == 1:
                pygame.draw.line(s, (130, 180, 100), (x, y + 1), (x, y - 5), 2)
            else:
                pygame.draw.line(s, (180, 170, 80), (x, y + 1), (x + 1, y - 6), 1)
    return ([(s, False)], ax, ay)


def _boat(r, v):
    """La barca blanca de la Catedral (Acto II): larga y estrecha, encalada para que se vea de noche en la Ciénaga, con
    la llama roja de la Iglesia pintada en la proa. En medio, una lona tapa lo que lleva; los remos, recogidos."""
    W_, H_ = 132, 64
    ax, ay = 66, 46
    s = _surf(W_, H_)
    pygame.draw.ellipse(s, (20, 40, 46, 90), (ax - 62, ay - 8, 124, 20))                 # su sombra en el agua
    hull = [(ax - 60, ay - 14), (ax - 44, ay - 4), (ax + 40, ay - 4), (ax + 60, ay - 18), (ax + 52, ay - 22),
            (ax - 52, ay - 22)]
    white, white_d = (226, 224, 214), (176, 172, 160)
    pygame.draw.polygon(s, white_d, [(x, y + 4) for x, y in hull])
    pygame.draw.polygon(s, white, hull)
    pygame.draw.line(s, (150, 146, 134), (ax - 50, ay - 12), (ax + 50, ay - 12), 1)         # las tablas
    pygame.draw.polygon(s, (120, 96, 66), [(ax - 50, ay - 22), (ax + 50, ay - 22), (ax + 44, ay - 28), (ax - 46, ay - 28)])
    pygame.draw.line(s, (246, 244, 236), (ax - 52, ay - 22), (ax + 52, ay - 22), 2)         # la borda, recién encalada
    for x in (ax - 26, ax + 18):                                                             # bancos de los remeros
        pygame.draw.rect(s, (98, 78, 54), (x, ay - 28, 6, 6))
    pygame.draw.polygon(s, (188, 178, 150), [(ax - 14, ay - 26), (ax + 12, ay - 26), (ax + 8, ay - 40), (ax - 10, ay - 40)])
    pygame.draw.line(s, (150, 140, 116), (ax - 2, ay - 40), (ax - 1, ay - 26), 1)            # la lona, atada
    for x in (ax - 12, ax + 10):
        pygame.draw.line(s, (120, 100, 70), (x, ay - 30), (x - 2, ay - 22), 1)
    pygame.draw.polygon(s, (176, 40, 34), [(ax + 47, ay - 9), (ax + 52, ay - 19), (ax + 55, ay - 10)])   # la llama de la proa
    pygame.draw.polygon(s, (230, 120, 60), [(ax + 50, ay - 10), (ax + 52, ay - 15), (ax + 53, ay - 10)])
    for sd in (-1, 1):                                                                       # los remos
        pygame.draw.line(s, (110, 84, 56), (ax - 30 + sd * 4, ay - 25), (ax - 44 + sd * 26, ay + 6), 2)
    return ([(s, False)], ax, ay)


def _stake(r, v):
    """Una estaca del Camino de la Ciénaga: los Sanguijuela marcan la ruta de las barcas con estacas y un trapo blanco
    en la punta, para verla de noche."""
    W_, H_ = 24, 58
    ax, ay = 12, 52
    s = _surf(W_, H_)
    lean = r.uniform(-3, 3)
    pygame.draw.ellipse(s, (20, 40, 46, 80), (ax - 9, ay - 3, 18, 7))
    pygame.draw.line(s, (70, 54, 38), (ax, ay), (ax + lean, ay - 44), 5)
    pygame.draw.line(s, (104, 82, 56), (ax - 1, ay), (ax - 1 + lean, ay - 44), 1)
    pygame.draw.polygon(s, (70, 54, 38), [(ax - 2 + lean, ay - 44), (ax + 2 + lean, ay - 44), (ax + lean, ay - 50)])
    for k in range(3):                                                                       # la cuerda
        y = ay - 30 - k * 3
        pygame.draw.line(s, (150, 132, 96), (ax - 3 + lean * 0.7, y), (ax + 3 + lean * 0.7, y + 1), 1)
    pygame.draw.polygon(s, (232, 230, 220), [(ax + 2 + lean, ay - 40), (ax + 11 + lean, ay - 37), (ax + 9 + lean, ay - 33),
                                             (ax + 2 + lean, ay - 35)])
    pygame.draw.line(s, (40, 60, 50), (ax - 3, ay - 2), (ax + 3, ay - 1), 1)                  # el agua contra la estaca
    return ([(s, False)], ax, ay)


WAX = (232, 220, 190)


def _wax(r, v):
    """Un santo de cera (la Catedral, catedral.py): del tamaño de un niño, de pie, con las manos juntas y una vela
    encendida entre ellas. La cera chorrea hasta el suelo y forma un charco; por debajo se adivina algo más oscuro.
    Algunos tienen la boca abierta, como si cantaran (v)."""
    W_, H_ = 40, 82
    ax, ay = 20, 74
    s = _surf(W_, H_)
    rr = random.Random(v * 13 + 5)
    _shadow(s, ax + 2, ay, 30, 8)
    pygame.draw.ellipse(s, shade(WAX, 0.86), (ax - 15, ay - 6, 30, 9))               # el charco de cera
    for i in range(4):
        pygame.draw.circle(s, shade(WAX, 0.92), (ax + rr.randint(-13, 13), ay - 1 + rr.randint(-2, 2)), rr.randint(2, 4))
    body = [(ax - 9, ay - 3), (ax - 8, ay - 34), (ax - 6, ay - 42), (ax + 6, ay - 42), (ax + 8, ay - 34), (ax + 9, ay - 3)]
    pygame.draw.polygon(s, WAX, body)                                                 # el cuerpo, una túnica de cera
    pygame.draw.polygon(s, shade(WAX, 0.55), [(ax - 4, ay - 30), (ax + 3, ay - 33), (ax + 5, ay - 12), (ax - 3, ay - 9)])
    pygame.draw.polygon(s, WAX, [(ax - 6, ay - 30), (ax + 6, ay - 32), (ax + 7, ay - 10), (ax - 5, ay - 8)])
    pygame.draw.line(s, shade(WAX, 1.08), (ax - 8, ay - 34), (ax - 8, ay - 4), 2)
    for i in range(3):                                                                # chorreones
        x = ax - 7 + rr.randint(0, 14)
        pygame.draw.line(s, shade(WAX, 0.9), (x, ay - 40 + rr.randint(0, 10)), (x, ay - 4 - rr.randint(0, 8)), 2)
    pygame.draw.circle(s, WAX, (ax, ay - 49), 7)                                      # la cabeza
    pygame.draw.circle(s, shade(WAX, 0.78), (ax + 2, ay - 47), 5)
    pygame.draw.circle(s, WAX, (ax - 1, ay - 50), 5)
    pygame.draw.line(s, shade(WAX, 0.5), (ax - 3, ay - 51), (ax - 1, ay - 51), 1)    # los ojos, cerrados
    pygame.draw.line(s, shade(WAX, 0.5), (ax + 1, ay - 51), (ax + 3, ay - 51), 1)
    if v % 3 == 0:
        pygame.draw.ellipse(s, (70, 48, 40), (ax - 1, ay - 47, 3, 3))                 # la boca abierta: canta
    pygame.draw.ellipse(s, shade(WAX, 1.05), (ax - 4, ay - 32, 8, 5))                 # las manos juntas
    pygame.draw.rect(s, (246, 240, 222), (ax - 1, ay - 44, 3, 12))                    # la vela
    pygame.draw.circle(s, (255, 232, 150), (ax + 1, ay - 46), 2)
    pygame.draw.line(s, (255, 200, 90), (ax + 1, ay - 47), (ax + 1, ay - 50), 1)
    return ([(s, False)], ax, ay)


def _candles(r, v):
    """Cirios de la Iglesia de la Llama Velada: un candelabro de hierro de tres brazos, con velas gruesas que no se apagan
    nunca y la cera colgando en barbas hasta el suelo."""
    W_, H_ = 34, 70
    ax, ay = 17, 64
    s = _surf(W_, H_)
    rr = random.Random(v * 7 + 1)
    _shadow(s, ax + 2, ay, 24, 6)
    iron = (52, 46, 48)
    pygame.draw.ellipse(s, shade(WAX, 0.85), (ax - 10, ay - 4, 20, 6))
    pygame.draw.polygon(s, iron, [(ax - 7, ay), (ax + 7, ay), (ax + 2, ay - 6), (ax - 2, ay - 6)])
    pygame.draw.rect(s, iron, (ax - 1, ay - 40, 3, 36))
    pygame.draw.line(s, iron, (ax - 12, ay - 36), (ax + 12, ay - 36), 2)
    for x, h in ((ax - 12, 10 + rr.randint(0, 6)), (ax, 16 + rr.randint(0, 6)), (ax + 12, 10 + rr.randint(0, 6))):
        pygame.draw.rect(s, (240, 232, 210), (x - 2, ay - 38 - h, 5, h))
        pygame.draw.line(s, shade(WAX, 0.9), (x - 2, ay - 38), (x - 2, ay - 30 - rr.randint(0, 6)), 1)
        pygame.draw.circle(s, (255, 236, 160), (x, ay - 41 - h), 2)
        pygame.draw.line(s, (255, 196, 80), (x, ay - 42 - h), (x, ay - 45 - h), 1)
    return ([(s, False)], ax, ay)


def _organ(r, v):
    """El órgano del Coro Alto: tubos de estaño de distintos altos sobre una caja de madera oscura con la llama tallada.
    Ocupa una casilla pero es alto, como los de verdad."""
    W_, H_ = 44, 120
    ax, ay = 22, 112
    s = _surf(W_, H_)
    _shadow(s, ax + 3, ay, 40, 10)
    pygame.draw.rect(s, shade(WOOD_D, 0.8), (ax - 19, ay - 30, 38, 30))                # la caja
    pygame.draw.rect(s, WOOD_D, (ax - 19, ay - 34, 38, 6))
    pygame.draw.polygon(s, (170, 40, 30), [(ax, ay - 22), (ax - 4, ay - 12), (ax + 4, ay - 12)])   # la llama tallada
    tin = (176, 176, 168)
    for i in range(9):                                                                # los tubos
        x = ax - 18 + i * 4.4
        h = 40 + 46 * (1 - abs(i - 4) / 4) + (i % 2) * 6
        pygame.draw.rect(s, tin, (x, ay - 34 - h, 3.6, h))
        pygame.draw.line(s, shade(tin, 1.25), (x, ay - 34 - h), (x, ay - 34), 1)
        pygame.draw.ellipse(s, (40, 38, 40), (x, ay - 46, 3.6, 3))                    # la boca del tubo
    return ([(s, False)], ax, ay)


def _bell(r, v):
    """Una campana de bronce colgada de una viga, con la cuerda que baja a la sala de abajo."""
    W_, H_ = 60, 96
    ax, ay = 30, 88
    s = _surf(W_, H_)
    _shadow(s, ax + 3, ay, 46, 10)
    for x in (ax - 24, ax + 22):
        pygame.draw.rect(s, WOOD_D, (x, ay - 84, 4, 84))                              # los postes
    pygame.draw.rect(s, WOOD, (ax - 26, ay - 86, 52, 6))                               # la viga
    bronze = (170, 120, 50)
    body = [(ax - 7, ay - 78), (ax + 7, ay - 78), (ax + 11, ay - 56), (ax + 18, ay - 40), (ax - 18, ay - 40),
            (ax - 11, ay - 56)]
    pygame.draw.polygon(s, bronze, body)
    pygame.draw.polygon(s, shade(bronze, 0.7), [(ax + 2, ay - 78), (ax + 7, ay - 78), (ax + 11, ay - 56), (ax + 18, ay - 40),
                                                (ax + 6, ay - 40)])
    pygame.draw.ellipse(s, shade(bronze, 0.55), (ax - 18, ay - 44, 36, 8))
    pygame.draw.circle(s, (60, 50, 40), (ax, ay - 37), 3)                              # el badajo
    pygame.draw.line(s, (196, 180, 140), (ax + 16, ay - 52), (ax + 16, ay), 1)          # la cuerda
    return ([(s, False)], ax, ay)


def _vat(r, v):
    """Una tina de cera del laboratorio de santos (II-e2): de cobre, sobre las brasas, llena de cera blanca que humea.
    Encima, una viga con su polea y una cuerda con un arnés pequeño: así bajan a los niños al baño."""
    W_, H_ = 64, 104
    ax, ay = 32, 96
    s = _surf(W_, H_)
    rr = random.Random(v * 17 + 3)
    _shadow(s, ax + 3, ay, 56, 12)
    pygame.draw.ellipse(s, (60, 30, 20), (ax - 24, ay - 10, 48, 12))                  # las brasas
    for i in range(6):
        pygame.draw.circle(s, (255, 120 + rr.randint(0, 60), 40), (ax - 18 + rr.randint(0, 36), ay - 4 + rr.randint(-2, 2)), 2)
    cop = (170, 96, 56)
    pygame.draw.polygon(s, cop, [(ax - 24, ay - 34), (ax + 24, ay - 34), (ax + 20, ay - 8), (ax - 20, ay - 8)])
    pygame.draw.polygon(s, shade(cop, 0.7), [(ax + 6, ay - 34), (ax + 24, ay - 34), (ax + 20, ay - 8), (ax + 4, ay - 8)])
    for y in (ay - 28, ay - 16):
        pygame.draw.line(s, shade(cop, 0.55), (ax - 23, y), (ax + 23, y), 2)          # los aros
    pygame.draw.ellipse(s, shade(cop, 0.6), (ax - 25, ay - 40, 50, 13))
    pygame.draw.ellipse(s, WAX, (ax - 22, ay - 38, 44, 9))                             # la cera
    pygame.draw.ellipse(s, shade(WAX, 1.06), (ax - 12, ay - 37, 16, 4))
    for x in (ax - 26, ax + 24):
        pygame.draw.rect(s, WOOD_D, (x, ay - 98, 3, 66))                              # los postes y la viga
    pygame.draw.rect(s, WOOD, (ax - 28, ay - 100, 56, 5))
    pygame.draw.circle(s, (90, 86, 82), (ax, ay - 92), 4)                              # la polea
    pygame.draw.line(s, (196, 180, 140), (ax + 3, ay - 92), (ax + 3, ay - 56), 1)      # la cuerda
    pygame.draw.line(s, (196, 180, 140), (ax - 3, ay - 92), (ax - 12, ay - 95), 1)
    pygame.draw.rect(s, (110, 80, 54), (ax - 3, ay - 58, 12, 4))                       # el arnés, pequeño
    pygame.draw.line(s, (110, 80, 54), (ax - 2, ay - 54), (ax - 4, ay - 48), 2)
    pygame.draw.line(s, (110, 80, 54), (ax + 8, ay - 54), (ax + 10, ay - 48), 2)
    for i in range(3):                                                                 # el vapor
        x = ax - 10 + i * 10
        pygame.draw.circle(s, (220, 214, 200, 70), (x, ay - 46 - (v + i * 5) % 8), 4)
    return ([(s, False)], ax, ay)


def _mold(r, v):
    """Un molde de cera roto (II-e2), del tamaño de un niño de pie: la cáscara rajada de arriba abajo y abierta, vacía.
    Por dentro se ve la forma de la que estuvo: las manos juntas, la cara. De aquí salió Ébano."""
    W_, H_ = 44, 84
    ax, ay = 22, 76
    s = _surf(W_, H_)
    _shadow(s, ax + 2, ay, 32, 8)
    pygame.draw.ellipse(s, shade(WAX, 0.86), (ax - 16, ay - 6, 32, 9))
    dark = (66, 52, 46)
    pygame.draw.polygon(s, WAX, [(ax - 13, ay - 3), (ax - 12, ay - 40), (ax - 7, ay - 56), (ax - 2, ay - 58), (ax - 3, ay - 30),
                                 (ax - 1, ay - 3)])                                     # la mitad izquierda
    pygame.draw.polygon(s, shade(WAX, 0.8), [(ax + 13, ay - 3), (ax + 12, ay - 38), (ax + 8, ay - 54), (ax + 3, ay - 57),
                                             (ax + 4, ay - 28), (ax + 2, ay - 3)])      # la derecha, abierta
    pygame.draw.polygon(s, dark, [(ax - 1, ay - 4), (ax - 2, ay - 30), (ax - 1, ay - 56), (ax + 3, ay - 55), (ax + 4, ay - 28),
                                  (ax + 2, ay - 4)])                                    # el hueco de dentro
    pygame.draw.circle(s, shade(dark, 1.4), (ax + 1, ay - 49), 3)                      # la forma de la cara
    pygame.draw.ellipse(s, shade(dark, 1.4), (ax - 1, ay - 33, 4, 4))                  # y de las manos
    for (x0, y0, x1, y1) in ((ax - 2, ay - 58, ax - 6, ay - 63), (ax + 3, ay - 57, ax + 6, ay - 61)):
        pygame.draw.line(s, shade(WAX, 0.7), (x0, y0), (x1, y1), 2)                    # las grietas de arriba
    return ([(s, False)], ax, ay)


def _roof(r, v):
    """El tejado de una casa de Aguaclara que asoma del agua (la Ciudad hundida, II-g): tejas rojas desteñidas y llenas
    de verdín, una chimenea, y el agua que lame el alero. Unos más hundidos que otros (v)."""
    W_, H_ = 76, 58
    ax, ay = 38, 46
    s = _surf(W_, H_)
    rr = random.Random(v * 29 + 7)
    sink = rr.randint(0, 8)
    pygame.draw.ellipse(s, (16, 34, 40, 110), (ax - 36, ay - 8, 72, 18))               # la sombra en el agua
    tile, tile_d, moss = (150, 82, 62), (104, 56, 46), (84, 110, 70)
    top = ay - 34 + sink
    left = [(ax - 32, ay - 4), (ax - 4, top), (ax - 4, ay - 4)]
    right = [(ax - 4, top), (ax + 30, top + 6), (ax + 32, ay - 2), (ax - 4, ay - 4)]
    pygame.draw.polygon(s, tile_d, left)
    pygame.draw.polygon(s, tile, right)
    for k in range(1, 5):                                                              # las hileras de tejas
        y = top + (ay - 4 - top) * k / 5
        pygame.draw.line(s, shade(tile, 0.78), (ax - 4, y), (ax + 31, y + 4 - k * 0.6), 1)
        pygame.draw.line(s, shade(tile_d, 0.8), (ax - 4 - (y - top) * 0.95, y), (ax - 4, y), 1)
    pygame.draw.line(s, shade(tile, 1.25), (ax - 4, top), (ax + 30, top + 6), 2)          # la cumbrera
    for i in range(7):                                                                 # verdín y tejas que faltan
        x, y = ax - 20 + rr.randint(0, 46), top + 6 + rr.randint(0, 22)
        if rr.random() < 0.5:
            pygame.draw.circle(s, moss, (x, y), rr.randint(2, 4))
        else:
            pygame.draw.rect(s, (40, 34, 30), (x, y, 5, 3))
    if rr.random() < 0.7:                                                              # la chimenea
        cx = ax + 8 + rr.randint(0, 10)
        pygame.draw.rect(s, (120, 112, 100), (cx, top - 10, 8, 14))
        pygame.draw.rect(s, (90, 84, 76), (cx, top - 10, 8, 3))
    for k in range(3):                                                                 # el agua en el alero
        pygame.draw.arc(s, (150, 190, 200, 160), (ax - 34 + k * 22, ay - 9, 24, 9), 3.4, 6.0, 1)
    return ([(s, False)], ax, ay)


# ---------------------------------------------------------------- Acto III: el Desierto de Ceniza Dorada
BONE = (222, 208, 176)


def _melt(r, v):
    """Un santo de cera que se quedó al sol (el Carro de los Santos, sitios.py): un charco grande, los hombros y la cabeza
    hundidos, y la vela doblada. Algunos (v) están huecos: lo que había dentro se levantó y se fue."""
    W_, H_ = 60, 54
    ax, ay = 30, 42
    s = _surf(W_, H_)
    rr = random.Random(v * 17 + 3)
    pygame.draw.ellipse(s, shade(WAX, 0.72), (ax - 27, ay - 9, 54, 18))
    pygame.draw.ellipse(s, shade(WAX, 0.9), (ax - 25, ay - 10, 50, 16))
    for _ in range(5):
        x, y = ax + rr.randint(-24, 20), ay + rr.randint(-5, 5)
        pygame.draw.ellipse(s, shade(WAX, 0.96), (x, y, rr.randint(6, 12), 4))
    body = [(ax - 13, ay - 3), (ax - 10, ay - 15), (ax - 4, ay - 21), (ax + 6, ay - 19), (ax + 12, ay - 9), (ax + 14, ay - 2)]
    pygame.draw.polygon(s, WAX, body)
    pygame.draw.polygon(s, shade(WAX, 0.8), [(ax + 2, ay - 19), (ax + 6, ay - 19), (ax + 12, ay - 9), (ax + 14, ay - 2), (ax + 4, ay - 2)])
    if v % 2:                                                      # hueco: la forma de quien estaba dentro
        pygame.draw.ellipse(s, (78, 54, 42), (ax - 7, ay - 17, 13, 12))
        pygame.draw.ellipse(s, (112, 82, 60), (ax - 5, ay - 12, 9, 6))
    else:                                                          # la cabeza, caída sobre el pecho
        pygame.draw.circle(s, WAX, (ax - 3, ay - 24), 7)
        pygame.draw.circle(s, shade(WAX, 0.8), (ax - 1, ay - 22), 5)
        pygame.draw.line(s, shade(WAX, 0.5), (ax - 6, ay - 22), (ax - 3, ay - 21), 1)
        pygame.draw.line(s, shade(WAX, 0.86), (ax - 8, ay - 22), (ax - 9, ay - 12), 2)
    pygame.draw.lines(s, (246, 240, 222), False, [(ax + 9, ay - 12), (ax + 13, ay - 18), (ax + 19, ay - 17), (ax + 21, ay - 12)], 3)
    return ([(s, False)], ax, ay)


def _rib(r, v, sgn):
    """Una costilla del Devorador muerto (el Costillar): sale de la arena y se curva hacia dentro, más alta que un carro."""
    W_, H_ = 84, 132
    ax, ay = (16 if sgn > 0 else W_ - 16), 122
    s = _surf(W_, H_)
    rr = random.Random(v * 11 + 2)
    h = 104 + rr.randint(-12, 8)
    if v % 4 == 3:
        h = int(h * 0.55)                                          # partida
    pts = []
    for i in range(13):
        t = i / 12
        x = ax + sgn * (-9 * math.sin(t * math.pi) + 58 * t ** 2.6)
        pts.append((x, ay - h * math.sin(t * math.pi / 2 * 0.98)))
    if v % 4 == 3:
        pts = pts[:8]
    _shadow(s, ax + sgn * 6, ay, 34, 9)
    for i in range(len(pts) - 1):
        w = max(2, int(10 - 7 * i / 12))
        pygame.draw.line(s, shade(BONE, 0.62), (pts[i][0] + 1, pts[i][1] + 1), (pts[i + 1][0] + 1, pts[i + 1][1] + 1), w + 2)
    for i in range(len(pts) - 1):
        w = max(2, int(10 - 7 * i / 12))
        pygame.draw.line(s, shade(BONE, 0.94), pts[i], pts[i + 1], w)
        pygame.draw.circle(s, shade(BONE, 0.94), (int(pts[i][0]), int(pts[i][1])), w // 2)
        pygame.draw.line(s, shade(BONE, 1.12), (pts[i][0] - 2, pts[i][1]), (pts[i + 1][0] - 2, pts[i + 1][1]), max(1, w // 4))
    for i in range(3):                                             # grietas
        j = rr.randint(1, max(2, len(pts) - 4))
        x, y = pts[j]
        pygame.draw.line(s, shade(BONE, 0.5), (x - 3, y), (x + 2, y + rr.randint(2, 6)), 1)
    pygame.draw.ellipse(s, (172, 142, 96), (ax - 14, ay - 6, 28, 10))          # la arena amontonada al pie
    pygame.draw.ellipse(s, (194, 164, 112), (ax - 12, ay - 7, 22, 6))
    return ([(s, False)], ax, ay)


def _rib_l(r, v):
    return _rib(r, v, 1)


def _rib_r(r, v):
    return _rib(r, v, -1)


def _skull(r, v):
    """La calavera del Devorador: una boca redonda de dientes en corro, medio enterrada; cabe una persona de pie."""
    W_, H_ = 118, 96
    ax, ay = 59, 84
    s = _surf(W_, H_)
    rr = random.Random(v * 5 + 9)
    _shadow(s, ax + 4, ay, 104, 18)
    pygame.draw.ellipse(s, shade(BONE, 0.7), (ax - 50, ay - 78, 100, 88))
    pygame.draw.ellipse(s, shade(BONE, 0.95), (ax - 50, ay - 80, 94, 82))
    pygame.draw.ellipse(s, shade(BONE, 1.08), (ax - 40, ay - 76, 60, 30))
    pygame.draw.ellipse(s, shade(BONE, 0.6), (ax - 34, ay - 58, 66, 58))
    pygame.draw.ellipse(s, (34, 24, 20), (ax - 29, ay - 53, 56, 50))
    for i in range(13):                                            # los dientes, hacia dentro
        a = math.pi + i / 12 * math.pi
        x0, y0 = ax - 1 + math.cos(a) * 31, ay - 28 + math.sin(a) * 28
        L = 0.62 + rr.random() * 0.14
        x1, y1 = ax - 1 + math.cos(a) * 31 * L, ay - 28 + math.sin(a) * 28 * L
        nx, ny = -math.sin(a) * 4, math.cos(a) * 4
        pygame.draw.polygon(s, shade(BONE, 1.1), [(x0 - nx, y0 - ny), (x0 + nx, y0 + ny), (x1, y1)])
    for sx in (-38, 34):                                           # las cuencas, ciegas
        pygame.draw.ellipse(s, (58, 44, 34), (ax + sx - 5, ay - 62, 10, 8))
    pygame.draw.line(s, shade(BONE, 0.55), (ax + 6, ay - 79), (ax + 16, ay - 60), 2)
    pygame.draw.ellipse(s, (172, 142, 96), (ax - 56, ay - 12, 112, 20))
    pygame.draw.ellipse(s, (194, 164, 112), (ax - 50, ay - 13, 96, 12))
    return ([(s, False)], ax, ay)


def _dune(r, v):
    """Una duna pequeña: la cresta clara, la cara de sombra y las ondas que deja el viento. Se pisa."""
    W_, H_ = 92, 34
    ax, ay = 46, 26
    s = _surf(W_, H_)
    rr = random.Random(v * 23 + 1)
    w, h = 34 + rr.randint(0, 9), 12 + rr.randint(0, 6)
    flip = -1 if v % 2 else 1
    crest = [(ax + flip * (-w + 2 * w * i / 10), ay - h * math.sin(i / 10 * math.pi) ** 1.3 * (0.7 + 0.3 * i / 10)) for i in range(11)]
    pygame.draw.polygon(s, (196, 160, 104, 120), crest + [(ax + flip * w * 0.8, ay + 4), (ax - flip * w * 0.8, ay + 5)])
    pygame.draw.polygon(s, (112, 84, 56, 96), crest[5:] + [(ax + flip * w * 0.7, ay + 3), (ax + flip * w * 0.2, ay + 2)])
    pygame.draw.lines(s, (232, 200, 142, 150), False, crest[1:9], 2)
    for k in range(3):
        y = ay - 1 - k * 3
        x = ax - flip * (w * 0.55 - k * 5)
        pygame.draw.arc(s, (150, 118, 78, 120), (min(x, x + flip * 22), y - 2, 22, 5), 0.3, 2.8, 1)
    return ([(s, False)], ax, ay)


def _storm(r, v):
    """El pie del muro del Simún: arena amontonada. Lo que gira encima lo dibuja client_zahir.zh_wall."""
    s = _surf(44, 22)
    pygame.draw.ellipse(s, (150, 112, 64, 200), (1, 7, 42, 14))
    pygame.draw.ellipse(s, (206, 168, 104, 220), (4 + v % 3, 6, 34, 10))
    pygame.draw.ellipse(s, (240, 214, 156, 150), (9 + v % 5, 6, 18, 4))
    return ([(s, False)], 22, 15)
