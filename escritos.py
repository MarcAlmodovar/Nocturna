# -*- coding: utf-8 -*-
"""Murales de los Primeros y libros del Acto I (2026-12-09, paso 6b y 6c; HISTORIA.md: «murales e inscripciones de los
Primeros (Mirla las traduce)» y «libros que se guardan en la biblioteca de tu casa»). Los usa client_escritos.py.

MURALES: al mirar con [E] una inscripción de los Primeros (sitios.LOOKS) la calcas; Mirla, en Brezal, te la traduce la
siguiente vez que hablas con ella (en lugar de abrir su menú de almas). LIBROS: lo que se lee con [E] en ciertos sitios
(o en el Castillo Gris) se guarda y luego se lee en la estantería de tu casa.
"""

# clave: (sitio, marca, título, lo que dice Mirla al traducirlo: [frases])
MURALES = {
    'tumulo': ('tumulo_primeros', '1', 'La piedra alta del Túmulo', [
        'Dice: «Aquí dormimos los que hicimos al que no duerme». Los Primeros hablan de Manolo como de algo que hicieron. '
        'Como quien hace pan. Se me pone la piel de gallina.',
        'Y debajo: «Si nos despiertas, que sea para deshacerlo». No sé qué quieren que deshagamos. O sí lo sé, y no quiero '
        'saberlo.']),
    'altar': ('altar_raices', '1', 'El altar partido de las Raíces', [
        '«Mil almas pequeñas pusimos en el hombre. Cuando muera, volverán a ser mil.» ¿Sabes lo que es un Resquicio? Una '
        'de esas mil. Cayó una en el pozo de Espigal, y ya viste lo que hicieron por ella.',
        '«Que nadie las encierre.» Pues el Rey las encierra. Y la Iglesia las cría. Y yo... yo hago armas con las almas '
        'pequeñas de los que caen. Ya lo sé. No me mires así.']),
    'raices': ('arbol_hueco', '1', 'Los nombres del Árbol Hueco', [
        'Debajo de cada nombre pone lo mismo: «recuerda». Es lo primero que nos enseñaban allí: no a leer, a recordar. '
        'Mi nombre está, ¿lo viste? Tenía seis años y una letra horrible.',
        'Las arañas llegaron el año que la Guardia vino a por los niños de la aldea. Dicen que fue casualidad. En el '
        'bosque no hay casualidades: hay alguien que no quiere que recordemos.']),
    # II-c: la piedra de los Primeros del Campanario del Arrabal, puesta de cimiento y del revés
    'cimiento': ('campanario_arrabal', '3', 'El cimiento del Campanario', [
        'Dice: «Debajo duerme el agua. Quien levante esta piedra, que sepa nadar». Y los de la Ciudad hundida la pusieron '
        'de cimiento de un campanario, del revés. Les sobraba piedra y les faltaba leer.',
        'Los Primeros no ponían piedras de adorno. Si avisaban del agua es que el agua ya les había hecho algo antes. La '
        'Ciénaga entera es lo que quedó de no hacerles caso.']),
}

# clave: (sitio o 'cg:<texto de castillo.LOOK>', marca, título); el texto es el de lo que se mira
LIBROS = {
    'guardia': ('atalaya_brezo', '1', 'El libro de guardia de la Atalaya'),
    'piezas': ('cabana_monteros', '1', 'El libro de piezas de los monteros'),
    'cosecha': ('cg:libro', None, 'El Libro de la Cosecha'),
    'cartas': ('cg:cartas', None, 'Las cartas de la castellana'),
    # el Castillo Gris entero (2026-12-12)
    'cuervero': ('cg:cuaderno', None, 'El cuaderno del cuervero'),
    'granero': ('cg:granero', None, 'El libro del granero'),
    # II-c: los de la Ciénaga
    'diezmo': ('garita_diezmo', '1', 'El libro del diezmo de cera'),
    'recetario': ('choza_bruja', '1', 'El recetario de la bruja de los juncos'),
    # II-d
    'fosas': ('explanada_sepulturero', '3', 'El libro de las fosas'),
    'orden': ('osario_lazaro', '1', 'La orden del Hermano Lázaro'),
    # III-a, el Desierto
    'fielato': ('fielato_oro', '2', 'El libro del fielato'),
    'bitacora': ('caravana_enterrada', '3', 'La bitácora de Zahir'),
}
