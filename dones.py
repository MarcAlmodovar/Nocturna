# -*- coding: utf-8 -*-
"""Modo historia: los Dones divinos (datos; servidor en server_dones.py, cliente en client_dones.py).

Manolo, el dios, murió hace mil años y su alma estalló en Resquicios. A los mortales, un Resquicio los pudre (la Bestia
del Molino). A ti no: tú eres de su sangre, aunque todavía no lo sabes. Cuando absorbes un gran Resquicio, el que le
metieron a uno de tus hermanos, ganas un Don: un poder de dios (HISTORIA.md 2.4 y 3.x).

- Se ganan al vencer a los jefes que llevaban un gran Resquicio (campo 'boss').
- Se equipan dos: el primero se usa con [G] y el segundo con [Y] (con mando: ver mando.py). No gastan PM: tienen su
  propio tiempo de espera ('cd', segundos; cada uno el suyo).
"""

DONES = {
    # H4f: el primero, de Lisandro, el Lobo de la Corona
    'paso_alba': dict(
        n='Paso del Alba', boss='lisandro', cd=12.0, dist=330, col=(255, 236, 170),
        desc='Te deshaces en luz y cruzas lo que tengas delante. Lo que atraviesas arde con luz sagrada y se tambalea; '
             'mientras eres luz, nada te toca.',
        story='Lisandro corría para el Rey más deprisa que la luz del alba. Su Resquicio recuerda cómo se corre cuando '
              'nada te ata.',
        got=['(La luz que salió del pecho de Lisandro no te pudre. Te recorre los brazos y se te queda detrás de los ojos.)',
             '(Recuerdas algo que no has vivido: un campo al amanecer, un niño pequeño que corre delante de ti, riéndose.)']),
    # II-e3: el segundo, de la Madre Ilse, la Santa de Cera
    'nana': dict(
        n='Nana de la Madre', boss='ilse', cd=28.0, r=300, sleep=3.5, heal=0.18, col=(250, 214, 150),
        desc='Tarareas la nana de la Madre Ilse. Lo que está cerca se queda quieto, dormido, y a ti y a los tuyos se os '
             'cierran un poco las heridas.',
        story='La Madre Ilse cantaba para que los huérfanos se durmieran sin miedo. Su Resquicio todavía se sabe la '
              'canción entera.',
        got=['(La luz que salió del pecho de la Madre Ilse es caliente, como una manta. No te pudre: te arropa.)',
             '(Recuerdas algo que no has vivido: una habitación llena de camas pequeñas, y una mujer joven que canta '
             'bajito y te sube la manta hasta la barbilla.)']),
}
SLOTS = 2
KEYS = ('G', 'Y')            # la tecla de cada hueco (con mando: LT + LB y LT + RB)
