# -*- coding: utf-8 -*-
"""Modo historia: los Dones divinos (datos; servidor en server_dones.py, cliente en client_dones.py).

Manolo, el dios, murió hace mil años y su alma estalló en Resquicios. A los mortales, un Resquicio los pudre (la Bestia
del Molino). A ti no: tú eres de su sangre, aunque todavía no lo sabes. Cuando absorbes un gran Resquicio, el que le
metieron a uno de tus hermanos, ganas un Don: un poder de dios (HISTORIA.md 2.4 y 3.x).

- Se ganan al vencer a los jefes que llevaban un gran Resquicio (campo 'boss').
- Se equipan dos (por ahora solo hay uno): el primero se usa con [G] (con mando: ver mando.py). No gastan PM: tienen
  su propio tiempo de espera ('cd', segundos).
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
}
SLOTS = 2
