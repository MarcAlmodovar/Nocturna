# -*- coding: utf-8 -*-
"""Modo historia: armas como en los Souls (solo datos; los usan el servidor y el cliente).

Cada arma es única y fija: siempre el mismo nombre, daño, requisitos, escalado y ataques. Viene de una facción o de un
lugar del mundo y tiene su historia. Se consigue de tres formas:
  - la suelta a veces el enemigo que la lleva (`drop`: tipos de enemigo);
  - está colocada en un sitio con su porqué (`at`: lugar, desplazamiento en casillas y lo que cuenta el sitio);
  - la vende un mercader concreto (`shop`: lugar y precio).
Se mejora en el herrero (Anselmo, en Brezal) de +1 a +10 con esquirlas y runas.

Los movimientos usan los tipos de server.do_move, los de server_magia (MG_MOVES) y los nuevos de server_armas (AR_MOVES).
"""


def A(**k):
    return k


# ---------------------------------------------------------------- movimientos por familia (lo «normal», sin magia)
# Si un arma no dice su combo, su fuerte o su [C], usa los de su familia. Son los de Expedición, salvo los que allí eran
# poderes mágicos (ondas de energía, lanzas de tierra...), que aquí se cambian por algo de acero.
FAMILY = {
    'espada': dict(heavy=A(t='thrust', rng=98, w=26, lunge=42, m=1.7, cd=0.75, n='Estocada a fondo'),
                   art=A(t='parry', win=0.32, m=3.0, acd=3, st=10, n='Desvío')),
    'mandoble': dict(art=A(t='bash', dist=110, m=1.2, acd=5, st=18, n='Embestida con el hombro')),
    'daga': dict(),
    'lanza': dict(art=A(t='thrust', rng=150, w=24, lunge=70, m=2.1, acd=5, st=18, n='Lanzada')),
    'martillo': dict(art=A(t='warcry', acd=20, st=10, n='Grito de guerra')),
    'katana': dict(),
    'hacha': dict(),
    'guadana': dict(heavy=A(t='whirl', dur=0.6, r=118, tick=0.2, m=0.8, cd=0.9, st=24, n='Siega giratoria')),
    'latigo': dict(),
    'punos': dict(),
    'arco': dict(),
    'ballesta': dict(),
    'chakram': dict(),
    'cuchillos': dict(),
    'rodela': dict(),
    'mangual': dict(),
}

# esquirlas para mejorar (herrero): hierro gris hasta +5, juramento de +6 a +10
MATS = {
    'esquirla': dict(n='Esquirla de hierro gris', col=(170, 176, 190),
                     story='Hierro de las fundiciones del Castillo Gris. La Guardia lo funde para sus espadas; el resto lo roba.'),
    'esquirla_j': dict(n='Esquirla de juramento', col=(255, 150, 70),
                       story='Hierro templado en la Forja de los Juramentos. Dicen que guarda las promesas de quien lo forjó.'),
}
MAX_UP = 10


def up_cost(up):
    """Lo que cuesta pasar de +up a +up+1: (material, cantidad, runas)."""
    mat = 'esquirla' if up < 5 else 'esquirla_j'
    n = (1, 1, 2, 2, 3)[up % 5]
    return mat, n, int(300 * (up + 1) ** 1.35)


def up_mult(up):
    return 1 + 0.1 * up


# ---------------------------------------------------------------- las armas
# r: rareza (solo para el color en la interfaz). dmg, cd, st, kb, crit: como en data.WEAPON_CATS. req y sc: requisitos y
# escalado. look: forma del dibujo (gfx_armas). drop / at / shop: cómo se consigue.
WEAPONS = {
    # --- equipo de los orígenes
    'h_espada_gris': dict(
        name='Espada larga de la Guardia Gris', base='espada', fac='Guardia Gris', r=1, dmg=15, req=dict(fue=10, des=10), sc=dict(fue='C', des='C'),
        art=A(t='parry', win=0.34, m=3.2, acd=3, st=10, n='Guardia del juramento'),
        desc='Una espada larga sin adornos. [C] alza la guardia: si te golpean justo entonces, respondes con un contraataque.',
        story='La espada de reglamento de la Guardia Gris, la orden de caballeros del Rey David. La tropa la jura sin saber a quién '
              'sirve de verdad. Muchos desertores la conservan: es lo único que se llevaron.',
        look=dict(f='espada', L=31, w=3, blade=(200, 204, 214), guard='cruz', gcol=(110, 114, 124), grip=(70, 60, 56), pommel=(120, 124, 134)),
        drop=('espadachin',)),
    'h_hacha_sinbandera': dict(
        name='Hacha de la Compañía Sin Bandera', base='hacha', fac='Mercenarios', r=1, dmg=21, req=dict(fue=12), sc=dict(fue='B', des='E'),
        art=A(t='warcry', acd=18, st=10, n='Precio cobrado'),
        desc='Hacha de batalla pesada. [C] es el grito de la Compañía: más daño durante unos segundos.',
        story='La Compañía Sin Bandera lucha para quien pague, y su grito antes de la carga es «¡precio cobrado!». '
              'Nadie recuerda quién la fundó; la bandera la quemaron ellos mismos.',
        look=dict(f='hacha', head='barba', hcol=(176, 176, 182), shaft=(92, 64, 40), band=(150, 40, 36))),
    'h_arco_limhaven': dict(
        name='Arco de cazador de Limhaven', base='arco', fac='Limhaven', r=1, dmg=13, req=dict(des=10), sc=dict(des='B', fue='E'),
        heavy=A(t='proj', proj='flecha', spd=900, m=1.8, life=0.9, pierce=2, cd=0.7, st=14, n='Tiro al corazón'),
        art=A(t='proj', proj='flecha', np=3, spread=0.35, spd=820, life=0.8, m=0.9, acd=6, st=16, n='Tres flechas'),
        desc='Un arco corto de tejo. El fuerte atraviesa a dos enemigos; [C] dispara tres flechas en abanico.',
        story='Los cazadores de las praderas de Limhaven tallan sus arcos del tejo que crece junto al río. Dicen que un buen arco '
              'tarda un invierno en secarse y una vida en romperse.',
        look=dict(f='arco', wood=(120, 84, 48), tips=(220, 210, 190), string=(230, 225, 210))),
    'h_daga_callejon': dict(
        name='Daga de los callejones', base='daga', fac='Solmeria', r=1, dmg=8, crit=0.12, req=dict(des=9), sc=dict(des='B', arc='D'),
        art=A(t='blink', r=380, m=1.6, acd=7, st=14, n='Por la espalda'),
        desc='Daga corta y ligera, buena para críticos. [C] aparece a la espalda del enemigo más cercano y le apuñala.',
        story='En los callejones de Solmeria, antes de que la ciudad se vaciara, los niños aprendían pronto que nadie mira a su espalda. '
              'Esta daga la afilaron tantas veces que ya es medio hoja.',
        look=dict(f='daga', L=16, w=2, blade=(196, 196, 204), guard='ninguna', grip=(60, 44, 40), pommel=(140, 120, 90))),
    'h_vendas_cadena': dict(
        name='Vendas de cadena rota', base='punos', fac='Desdichados', r=1, dmg=7, req=dict(fue=8, des=8), sc=dict(fue='C', des='C'),
        art=A(t='uppercut', r=96, m=2.2, acd=6, st=16, n='Romper la cadena'),
        desc='Vendas con eslabones de una cadena rota cosidos. [C] es un gancho que derriba a los que te rodean.',
        story='Los desdichados de la Cosecha llevaban grilletes hasta el último día. Algunos los rompieron. Los eslabones, '
              'envueltos en trapos, pegan más que cualquier puño.',
        look=dict(f='punos', wrap=(200, 190, 170), studs=(120, 124, 134))),

    # --- la Guardia Gris (patrullas de Limhaven y Castillo Gris)
    'h_lanza_gris': dict(
        name='Lanza de la Guardia Gris', base='lanza', fac='Guardia Gris', r=1, dmg=17, req=dict(fue=11, des=11), sc=dict(fue='C', des='B'),
        art=A(t='dash', dist=280, m=2.2, acd=6, st=20, n='Carga en formación'),
        desc='Lanza de asta larga. [C] es la carga de la Guardia: atraviesa a todo lo que encuentra en el camino.',
        story='Los lanceros de la Guardia forman en filas de tres. Cuando cargan, el de atrás empuja al de delante: ninguno puede '
              'detenerse aunque quiera.',
        look=dict(f='lanza', head='hoja', hcol=(200, 204, 214), shaft=(84, 66, 50), band=(110, 114, 124), flag=(120, 124, 134)),
        drop=('lancero',)),
    'h_ballesta_muralla': dict(
        name='Ballesta de muralla', base='ballesta', fac='Guardia Gris', r=1, dmg=30, req=dict(fue=10, des=12), sc=dict(des='D'),
        desc='Ballesta pesada de las murallas del Castillo Gris. Lenta, pero cada virote cuenta.',
        story='Las murallas del Castillo Gris tienen tres ballestas por almena. La Guardia dice que nunca han fallado un disparo; '
              'los presos dicen que es porque disparan a los que corren hacia dentro.',
        look=dict(f='ballesta', stock=(84, 70, 58), bow=(120, 124, 134), string=(220, 215, 200)),
        drop=('ballestero',)),
    'h_mandoble_capitan': dict(
        name='Mandoble de capitán gris', base='mandoble', fac='Guardia Gris', r=2, dmg=32, req=dict(fue=16, des=10), sc=dict(fue='B', des='D'),
        combo=[A(t='arc', rng=104, arc=160, cd=0.82, n='Barrido'), A(t='arc', rng=104, arc=160, dir=-1, cd=0.82, n='Contrabarrido'),
               A(t='delayed', hold=0.38, off=74, aoe=92, m=1.6, cd=1.05, n='Golpe retrasado')],
        heavy=A(t='leap', dist=210, aoe=100, m=1.9, cd=1.0, st=26, n='Salto del capitán'),
        desc='Espadón de capitán. El último golpe del combo se retrasa a propósito, para castigar a quien rueda pronto.',
        story='Sir Gaspar enseñó a sus capitanes a golpear tarde: «el miedo rueda antes de tiempo». Cada capitán gris recibe este '
              'mandoble el día que mata a su primer elegido de la Cosecha.',
        look=dict(f='espada', L=44, w=5, blade=(196, 200, 210), guard='alas', gcol=(120, 124, 134), grip=(60, 50, 46), pommel=(170, 150, 90)),
        drop=('capitan',)),
    'h_maza_comandante': dict(
        name='Maza de comandante gris', base='martillo', fac='Guardia Gris', r=2, dmg=34, req=dict(fue=18), sc=dict(fue='B', fe='E'),
        art=A(t='warcry', acd=20, st=10, n='Orden de carga'),
        desc='Maza de cabeza de bloque con el escudo de la Guardia. [C] da la orden de carga: más daño para ti y los tuyos.',
        story='Los comandantes de la Guardia Gris saben la verdad sobre el Rey; la tropa no. Esta maza lleva grabado el juramento '
              'de silencio que hacen al ascender.',
        look=dict(f='martillo', head='bloque', hcol=(120, 124, 134), shaft=(70, 56, 46), band=(200, 180, 110)),
        drop=('comandante',)),
    'h_arco_gris': dict(
        name='Arco largo de la Guardia Gris', base='arco', fac='Guardia Gris', r=1, dmg=15, req=dict(fue=10, des=12), sc=dict(des='B', fue='D'),
        heavy=A(t='proj', proj='flecha', spd=1050, m=2.3, life=1.0, pierce=3, cd=0.9, st=18, n='Tiro largo'),
        desc='Arco largo de reglamento: más lento que uno de caza, pero de más alcance. El fuerte atraviesa filas enteras.',
        story='En las torres de vigía de Limhaven, los arqueros grises cuentan los viajeros que pasan. Los que no llegan a la '
              'siguiente torre no se cuentan.',
        look=dict(f='arco', wood=(90, 92, 100), tips=(200, 204, 214), string=(220, 215, 200), L=1.2),
        drop=('arquero',)),

    # --- el Alba Rota (rebeldes; sus bandidos merodean por Limhaven)
    'h_hacha_alba': dict(
        name='Hacha de leñador del Alba Rota', base='hacha', fac='Alba Rota', r=1, dmg=20, req=dict(fue=11), sc=dict(fue='C', des='D'),
        heavy=A(t='boomerang', proj='hacha_v', dist=280, spd=560, m=1.4, cd=0.8, st=18, n='Hacha arrojadiza'),
        art=A(t='warcry', acd=20, st=10, n='¡Por el alba!'),
        desc='Un hacha de cortar leña. El fuerte la lanza y vuelve a tu mano.',
        story='Los primeros del Alba Rota eran leñadores de Brezal a los que la Cosecha se llevó a los hijos. Siguen usando las '
              'hachas de cortar leña: dicen que un arma de la Corona les quemaría las manos.',
        look=dict(f='hacha', head='lenador', hcol=(170, 166, 160), shaft=(110, 80, 50), band=(200, 120, 60)),
        drop=('bandido',)),
    'h_cuchillos_alba': dict(
        name='Cuchillos del Alba Rota', base='cuchillos', fac='Alba Rota', r=2, dmg=6, req=dict(des=12), sc=dict(des='B', arc='D'),
        art=A(t='smoke', dist=170, dur=4.0, acd=12, st=12, n='Bomba de humo'),
        desc='Cuchillos para lanzar en abanico. [C] tira una bomba de humo: saltas atrás y nadie te ve durante unos segundos.',
        story='Vex, la cazarrecompensas, enseña a los suyos a no pelear nunca de frente: lanzar, desaparecer, volver. '
              'El humo lo hacen con hierba de la ciénaga y pólvora robada a la Guardia.',
        look=dict(f='cuchillos', blade=(190, 190, 196), wrap=(200, 120, 60)),
        drop=('bandido@elite',)),

    # --- Brezal y Castillo Gris (colocadas)
    'h_horca_brezal': dict(
        name='Horca de Brezal', base='lanza', fac='Brezal', r=1, dmg=15, req=dict(fue=10), sc=dict(fue='C', des='C'),
        combo=[A(t='thrust', rng=104, w=34, cd=0.52, n='Pinchazo'), A(t='thrust', rng=104, w=34, cd=0.52, n='Pinchazo'),
               A(t='arc', rng=96, arc=120, cd=0.6, n='Volteo de paja')],
        art=A(t='yank', len=150, w=40, m=1.2, acd=6, st=14, n='Ensartar y tirar'),
        desc='Una horca de tres púas. Golpea ancho. [C] ensarta al enemigo y lo arrastra hacia ti.',
        story='La primera vez que la Guardia vino a por los niños de Brezal, el pueblo salió con horcas. Murieron todos. '
              'Esta la clavaron en la plaza, en recuerdo, y nadie se ha atrevido a sacarla.',
        look=dict(f='lanza', head='horca', hcol=(150, 140, 126), shaft=(124, 92, 58), band=(90, 70, 50)),
        at=('brezal', '8', None, 'Clavada en la plaza de Brezal, en recuerdo de los que se levantaron contra la primera Cosecha.')),
    'h_espada_aldric': dict(
        name='Espada de Aldric el Desertor', base='espada', fac='Guardia Gris', r=3, dmg=17, req=dict(fue=12, des=12, fe=10),
        sc=dict(fue='C', des='C', fe='D'),
        art=A(t='oath', hits=3, dur=12, acd=16, st=10, n='Juramento roto'),
        desc='Espada de guardia con el escudo arrancado. [C] rompe el juramento: los tres golpes siguientes son críticos.',
        story='Aldric se negó a llevarse a un niño en la Cosecha y arrancó el escudo de la Guardia de su espada delante de su '
              'capitán. Lo colgaron en el patio del Castillo Gris. La espada sigue allí, a sus pies.',
        look=dict(f='espada', L=32, w=3, blade=(206, 208, 216), guard='cruz', gcol=(90, 92, 100), grip=(70, 40, 36), pommel=(90, 92, 100),
                  deco='rota'),
        at=('castillo_gris', '5', None, 'A los pies de la horca del patio, donde colgaron a Aldric por negarse a la Cosecha.')),

    # --- el Gremio de la Bolsa (contrabando y deudas)
    'h_sable_contrabando': dict(
        name='Sable de contrabandista', base='espada', fac='Gremio de la Bolsa', r=1, dmg=14, crit=0.08, req=dict(des=11), sc=dict(des='B', arc='E'),
        combo=[A(t='arc', rng=80, arc=130, cd=0.36, n='Tajo curvo'), A(t='arc', rng=80, arc=130, dir=-1, cd=0.36, n='Revés'),
               A(t='multi', hits=2, iv=0.1, rng=84, arc=110, m=0.8, cd=0.5, n='Doble corte')],
        art=A(t='dash', dist=200, m=1.6, crit=1, acd=6, st=14, n='Abordaje'),
        desc='Sable curvo, rápido. [C] es un salto de abordaje que acaba en un corte crítico.',
        story='Los «piratas» de la costa no roban: llevan Resquicios en sus bodegas para el Gremio de la Bolsa. '
              'Cada sable lleva grabado el número de su deuda.',
        look=dict(f='espada', L=30, w=3, blade=(206, 206, 200), curve=0.22, guard='concha', gcol=(190, 160, 80), grip=(60, 40, 30),
                  pommel=(190, 160, 80)),
        drop=('pirata',)),
    'h_estoque_cobrador': dict(
        name='Estoque del cobrador', base='espada', fac='Gremio de la Bolsa', r=2, dmg=14, crit=0.1, req=dict(des=13, arc=10),
        sc=dict(des='B', arc='C'),
        combo=[A(t='thrust', rng=96, w=18, cd=0.36, n='Estocada'), A(t='thrust', rng=96, w=18, cd=0.36, n='Estocada'),
               A(t='thrust', rng=110, w=18, lunge=30, m=1.3, cd=0.5, n='Estocada a fondo')],
        art=A(t='debt', rng=110, w=22, m=1.2, dur=20, acd=8, st=12, n='Cobrar la deuda'),
        desc='Estoque fino de punta. [C] marca al enemigo con la deuda: si muere marcado, te da el doble de runas.',
        story='Los cobradores del Gremio de la Bolsa no amenazan: marcan. Quien lleva la marca sabe que el Gremio cobrará, '
              'en runas o en sangre.',
        look=dict(f='espada', L=34, w=2, blade=(220, 220, 228), guard='lazo', gcol=(200, 170, 80), grip=(40, 30, 40), pommel=(200, 170, 80),
                  tip='aguja'),
        shop=('arena_eterna', 2400)),

    # --- los Descendientes y los Primeros
    'h_hoz_herbolaria': dict(
        name='Hoz de herbolaria', base='guadana', fac='Descendientes', r=1, dmg=16, req=dict(des=10, arc=10), sc=dict(des='C', arc='C'),
        combo=[A(t='arc', rng=80, arc=150, cd=0.42, n='Corte bajo'), A(t='arc', rng=80, arc=150, dir=-1, cd=0.42, n='Revés')],
        art=A(t='herbs', heal=0.18, acd=22, st=0, n='Hierbas de Mirla'),
        desc='Una hoz pequeña de cortar hierbas, rápida. [C] masca hierbas: curan poco a poco.',
        story='Los Descendientes cortan las hierbas con hoces de hueso, como hacían los Primeros. Mirla le dio esta a su '
              'aprendiz, que nunca volvió de la ciénaga.',
        look=dict(f='hoz', hcol=(226, 218, 196), shaft=(120, 96, 60), band=(90, 140, 70)),
        shop=('aldea_desc', 900)),
    'h_lanza_primeros': dict(
        name='Lanza de piedra de los Primeros', base='lanza', fac='Los Primeros', r=3, dmg=18, req=dict(fue=12, arc=14), sc=dict(fue='D', arc='B'),
        art=A(t='spikes', cnt=8, sp=34, r=34, m=1.0, acd=10, st=20, n='Eco de piedra'),
        desc='Lanza con punta de piedra pulida. [C] la clava en el suelo: la piedra recuerda y brota en una fila de puntas.',
        story='Los Primeros no forjaban: le pedían a la piedra que tomara una forma. Esta punta lleva mil años sin perder el filo '
              'porque todavía recuerda que es una lanza.',
        look=dict(f='lanza', head='piedra', hcol=(150, 160, 150), shaft=(196, 188, 168), band=(220, 180, 80), glow=(120, 220, 160)),
        at=('ruinas_primeros', 5, 4, 'Atravesada en el pecho de una estatua de los Primeros, como si la estatua la sujetara.')),
    'h_anillo_primeros': dict(
        name='Anillo de los Primeros', base='chakram', fac='Los Primeros', r=3, dmg=14, req=dict(des=12, arc=12), sc=dict(des='C', arc='B'),
        art=A(t='orbit', np=3, r=70, dur=8.0, vis='chakram', m=0.6, acd=16, st=10, n='Anillos que vuelven'),
        desc='Anillo de piedra con filo que vuelve a la mano. [C] hace girar tres anillos a tu alrededor.',
        story='Nadie sabe para qué servían los anillos de los Primeros. Mirla cree que eran para danzar. Los bandidos han '
              'descubierto que cortan.',
        look=dict(f='chakram', ring=(170, 176, 160), inner=(120, 220, 160)),
        at=('ruinas_primeros', -6, 3, 'En un cuenco de piedra de las ruinas, con otros dos anillos rotos.')),

    # --- la Ciénaga Podrida
    'h_arpon_palafito': dict(
        name='Arpón de los palafitos', base='lanza', fac='Palafitos', r=1, dmg=16, req=dict(fue=10, des=11), sc=dict(fue='C', des='C'),
        art=A(t='yank', len=320, w=36, m=1.3, acd=5, st=14, n='Arponazo'),
        desc='Arpón de pesca con cuerda. [C] lo lanza lejos y arrastra hacia ti a lo que ensarte.',
        story='En la aldea de los palafitos se pescaba en la ciudad hundida, entre los tejados. Desde que el agua empezó a '
              'devolver ahogados, los arpones se usan para otra cosa.',
        look=dict(f='lanza', head='arpon', hcol=(160, 166, 160), shaft=(100, 90, 64), band=(170, 150, 110), rope=(190, 170, 120)),
        drop=('ahogado',), at=('palafitos', 4, -4, 'Colgado en la puerta de una choza vacía. La cuerda está cortada.')),
    'h_latigo_penitente': dict(
        name='Látigo del penitente', base='latigo', fac='Llama Velada', r=2, dmg=13, req=dict(des=10, fe=12), sc=dict(des='C', fe='C'),
        art=A(t='penance', hp=0.12, dur=15, acd=18, st=0, n='Penitencia'),
        desc='Látigo de cuero con nudos de hierro. [C] te azota a ti mismo: pierdes vida, pero pegas mucho más durante un rato.',
        story='La Iglesia de la Llama Velada manda a la ciénaga a los que dudan, a hacer penitencia. Algunos dejan de dudar. '
              'Otros dejan de ser personas.',
        look=dict(f='latigo', lash=(110, 70, 50), knots=(140, 140, 150), grip=(80, 40, 36)),
        drop=('hereje',)),
    'h_ancla_hundida': dict(
        name='Ancla del capitán hundido', base='mangual', fac='Ciudad hundida', r=2, dmg=30, req=dict(fue=20), sc=dict(fue='A'),
        art=A(t='pull', r=260, m=1.5, acd=12, st=22, n='Echar el ancla'),
        desc='Un ancla con su cadena, enorme y lenta. [C] la hace girar: arrastra a los enemigos y los aplasta.',
        story='El capitán del puerto de la ciudad hundida se ató a su ancla cuando el agua subió, para no abandonar su barco. '
              'El barco no está. Él sí.',
        look=dict(f='mangual', ball='ancla', hcol=(90, 100, 96), chain=(110, 116, 110), shaft=(70, 64, 56)),
        at=('ciudad_hundida', -41, 63, 'Al final del muelle largo del puerto de Aguaclara, enganchada en los tablones. La '
                                        'cadena baja hasta el agua, donde estaba el barco.')),

    # --- la Iglesia de la Llama Velada (Necrópolis)
    'h_maza_templaria': dict(
        name='Maza templaria', base='martillo', fac='Llama Velada', r=2, dmg=33, req=dict(fue=16, fe=14), sc=dict(fue='C', fe='C'),
        art=A(t='imbue', elem='fuego', dur=25, acd=28, st=10, n='Llama velada'),
        desc='Maza de cabeza estrellada. [C] la enciende con la llama velada: durante un rato quema todo lo que toca.',
        story='Los templarios de la Llama Velada juran no apagar nunca la llama. La encienden en sus armas antes de cada '
              'quema, con el mismo rezo con que bendicen el pan.',
        look=dict(f='martillo', head='estrella', hcol=(170, 160, 140), shaft=(80, 50, 40), band=(220, 190, 110)),
        drop=('templario',)),
    'h_mangual_inquisidor': dict(
        name='Mangual del inquisidor', base='mangual', fac='Llama Velada', r=2, dmg=26, req=dict(fue=14, fe=12), sc=dict(fue='C', fe='C'),
        heavy=A(t='slam', off=110, aoe=96, m=2.0, cd=1.1, st=26, trail='fuego', n='Confesión'),
        art=A(t='imbue', elem='fuego', dur=18, acd=26, st=10, n='Hoguera'),
        desc='Mangual con una bola de incensario. El fuerte deja el suelo ardiendo; [C] enciende la bola.',
        story='Los inquisidores llevan brasas en la bola del mangual para que el humo del incienso llegue antes que ellos. '
              'Cuando huele a incienso en la Necrópolis, ya es tarde para esconderse.',
        look=dict(f='mangual', ball='incensario', hcol=(190, 160, 90), chain=(150, 140, 120), shaft=(70, 46, 40), glow=(255, 140, 60)),
        drop=('inquisidor',)),
    'h_espadon_sepultura': dict(
        name='Espadón sin sepultura', base='mandoble', fac='Necrópolis', r=2, dmg=30, req=dict(fue=16, arc=12), sc=dict(fue='C', arc='C'),
        art=A(t='pull', r=220, m=1.3, acd=12, st=20, n='Llamada de la fosa'),
        desc='Espadón comido por la tierra. [C] llama a los muertos de la fosa: arrastran a los enemigos hacia ti antes del tajo.',
        story='En la Necrópolis enterraban a los caballeros con su espada. Los que la Iglesia declaró herejes, sin ella. '
              'Estos caballeros se levantaron a buscarla.',
        look=dict(f='espada', L=42, w=5, blade=(150, 150, 140), guard='cruz', gcol=(90, 84, 70), grip=(60, 50, 40), pommel=(90, 84, 70),
                  deco='oxido'),
        drop=('caballero_maldito',)),

    # --- el Desierto de Ceniza Dorada (Arena Eterna y Gran Coliseo)
    'h_tridente_coliseo': dict(
        name='Tridente del coliseo', base='lanza', fac='Arena Eterna', r=2, dmg=17, req=dict(fue=12, des=12), sc=dict(fue='C', des='B'),
        combo=[A(t='thrust', rng=110, w=30, cd=0.48, n='Pinchazo'), A(t='thrust', rng=110, w=30, cd=0.48, n='Pinchazo'),
               A(t='arc', rng=104, arc=150, cd=0.6, n='Barrido de red')],
        art=A(t='yank', len=210, w=60, m=1.0, acd=6, st=14, n='Red de gladiador'),
        desc='Tridente de gladiador. [C] lanza la red: atrapa a los que están delante y los acerca.',
        story='En el Gran Coliseo, los reciarios luchan con tridente y red desde hace siglos. El público los odia: ganan sin '
              'sangre. Este lo vende un viejo reciario que ya no puede levantar la red.',
        look=dict(f='lanza', head='tridente', hcol=(210, 190, 120), shaft=(110, 80, 50), band=(200, 170, 90)),
        shop=('arena_eterna', 2000)),
    'h_cestus_gladiador': dict(
        name='Cestus de gladiador', base='punos', fac='Arena Eterna', r=2, dmg=8, req=dict(fue=12, des=10), sc=dict(fue='B', des='C'),
        art=A(t='warcry', acd=20, st=10, n='Saludo al público'),
        desc='Guantes de cuero con placas de bronce. [C] saluda al público como en el coliseo: más daño durante un rato.',
        story='Los púgiles del coliseo saludan al palco antes de pelear. Si el Rey baja el pulgar, pelean hasta la muerte. '
              'El Rey no viene desde hace mil años, pero siguen saludando.',
        look=dict(f='punos', wrap=(140, 100, 60), studs=(210, 170, 90)),
        shop=('arena_eterna', 1600)),
    'h_cuchillas_danzarin': dict(
        name='Cuchillas del danzarín', base='katana', fac='Desierto', r=2, dmg=14, req=dict(des=14), sc=dict(des='B', arc='D'),
        combo=[A(t='arc', rng=80, arc=140, cd=0.3, n='Giro'), A(t='arc', rng=80, arc=140, dir=-1, cd=0.3, n='Contragiro'),
               A(t='multi', hits=3, iv=0.09, rng=84, arc=150, m=0.7, cd=0.5, n='Remolino')],
        heavy=A(t='whirl', dur=0.7, r=100, tick=0.14, m=0.55, cd=0.8, st=20, n='Danza de arena'),
        art=A(t='dash', dist=240, m=1.4, acd=5, st=12, n='Paso de baile'),
        desc='Dos cuchillas curvas que se usan bailando. El fuerte es una danza que corta en círculo.',
        story='Los danzarines del desierto bailan para el sol en las tumbas reales. Si alguien entra sin permiso, el baile no '
              'se detiene: solo se acerca.',
        look=dict(f='espada', L=28, w=2.5, blade=(220, 200, 150), curve=0.16, guard='ninguna', grip=(150, 60, 50), pommel=(210, 170, 90),
                  dual=True),
        drop=('danzarin',)),
    'h_espada_campeon': dict(
        name='Espada del campeón sin nombre', base='mandoble', fac='Gran Coliseo', r=3, dmg=33, req=dict(fue=18, des=14), sc=dict(fue='B', des='C'),
        combo=[A(t='arc', rng=104, arc=160, cd=0.78, n='Barrido'), A(t='arc', rng=104, arc=160, dir=-1, cd=0.78, n='Contrabarrido'),
               A(t='thrust', rng=120, w=30, lunge=40, m=1.5, cd=0.8, n='Estocada del campeón')],
        art=A(t='oath', hits=2, dur=10, acd=14, st=10, n='Saludo del campeón'),
        desc='Espadón de campeón. [C] es su saludo: los dos golpes siguientes son críticos.',
        story='Ganó cien combates en el Gran Coliseo y nunca dijo su nombre. Cuando murió, la arena enterró su espada en el '
              'centro del ruedo. Nadie la ha sacado: nadie ha ganado cien combates desde entonces.',
        look=dict(f='espada', L=44, w=5, blade=(214, 210, 196), guard='alas', gcol=(200, 170, 90), grip=(110, 40, 36), pommel=(200, 170, 90)),
        at=('coliseo', 0, 3, 'Clavada en el centro del ruedo del Gran Coliseo, donde cayó su dueño.')),

    # --- las Fauces del Volcán (Fragua y Forja de los Juramentos)
    'h_espadon_juramento': dict(
        name='Espadón de los Juramentos', base='mandoble', fac='Forja de los Juramentos', r=3, dmg=34, req=dict(fue=18, fe=12), sc=dict(fue='B', fe='D'),
        art=A(t='crescent', proj='luna', w=70, spd=520, life=0.45, fire=1, m=1.6, acd=12, st=22, n='Juramento ardiente'),
        desc='Espadón templado en la Forja. [C] suelta un tajo de fuego que deja el suelo ardiendo.',
        story='En la Forja de los Juramentos, cada caballero de ceniza forja su espada mientras pronuncia su juramento. '
              'Si lo rompe, la espada se enfría. Esta sigue caliente.',
        look=dict(f='espada', L=44, w=4.5, blade=(92, 80, 80), edge=(255, 140, 60), guard='alas', gcol=(60, 50, 50), grip=(40, 30, 30),
                  pommel=(255, 120, 50), deco='brasas'),
        drop=('caballero_ceniza',), at=('forja', -4, -6, 'Hundida en un yunque de la Forja de los Juramentos, aún al rojo.')),
    'h_martillo_fragua': dict(
        name='Martillo de fragua', base='martillo', fac='Fragua de los Juramentos', r=2, dmg=36, req=dict(fue=20), sc=dict(fue='A'),
        heavy=A(t='slam', off=80, aoe=110, m=2.2, cd=1.2, st=28, trail='fuego', n='Golpe de yunque'),
        desc='Un martillo de herrero, de verdad. El fuerte golpea como en el yunque y deja chispas ardiendo.',
        story='En la Fragua de los Juramentos todos son herreros, hasta los niños. Este martillo lo vende Bruna a quien es '
              'capaz de levantarlo con una mano.',
        look=dict(f='martillo', head='yunque', hcol=(80, 76, 78), shaft=(110, 80, 50), band=(255, 140, 60)),
        shop=('fragua', 2600)),
    'h_daga_ritual': dict(
        name='Daga ritual de ceniza', base='daga', fac='Culto de la ceniza', r=2, dmg=9, crit=0.1, req=dict(des=10, fe=10), sc=dict(des='C', fe='C'),
        art=A(t='imbue', elem='sangrado', dur=20, acd=24, st=10, n='Sangría'),
        desc='Daga de obsidiana. [C] se abre la mano con ella: durante un rato, cada corte hace sangrar.',
        story='Los cultistas del volcán creen que el Padre Divino dormía en el fuego y que despertará con sangre. '
              'Se cortan antes de cada rezo. Las cicatrices las cuentan como años.',
        look=dict(f='daga', L=15, w=3, blade=(86, 70, 92), edge=(220, 80, 70), guard='ninguna', grip=(120, 40, 36), pommel=(40, 30, 40)),
        drop=('cultista',)),

    # --- las Cumbres Gélidas (Bastión de las Cumbres)
    'h_hacha_bastion': dict(
        name='Gran hacha del Bastión', base='hacha', fac='Bastión de las Cumbres', r=2, dmg=23, req=dict(fue=16), sc=dict(fue='B'),
        art=A(t='icefan', lines=3, cnt=5, sp=34, r=30, m=0.9, acd=12, st=20, n='Hachazo de escarcha'),
        desc='Hacha de doble filo. [C] la hunde en la nieve: el hielo revienta en tres filas hacia delante.',
        story='La guardia del Bastión de las Cumbres lucha en el hielo desde que el señor Halvard cerró las puertas. '
              'Golpean el suelo helado para que se agriete bajo los pies del enemigo.',
        look=dict(f='hacha', head='doble', hcol=(160, 180, 196), shaft=(90, 70, 56), band=(150, 200, 230)),
        drop=('guardia_norte',)),
    'h_rodela_bastion': dict(
        name='Espada y rodela del Bastión', base='rodela', fac='Bastión de las Cumbres', r=2, dmg=14, req=dict(fue=12, agu=12), sc=dict(fue='C', agu='D'),
        art=A(t='reflect', dur=1.6, acd=8, st=14, n='Muro del Bastión'),
        desc='Espada corta y rodela de hierro. [C] alza la rodela: devuelve los proyectiles.',
        story='Los defensores del Bastión de las Cumbres aguantan las flechas en la muralla con la rodela alzada. Cuando paran, '
              'las devuelven. Los vende el armero de la ciudad, que perdió un ojo comprobando que funcionan.',
        look=dict(f='rodela', blade=(196, 200, 210), shield=(110, 120, 130), emblem=(150, 200, 230)),
        shop=('bastion_norte', 1800)),

    # --- el Bosque Cristalino (Torre de las Mil Lentes)
    'h_hoja_vidrio': dict(
        name='Hoja de vidrio pulido', base='katana', fac='Torre de las Mil Lentes', r=3, dmg=16, req=dict(des=14, int=14), sc=dict(des='C', int='C'),
        art=A(t='beam', len=320, w=22, dur=0.45, tick=0.09, m=0.7, acd=10, st=16, n='Reflejo de la Torre'),
        desc='Hoja de vidrio tan fina que corta la luz. [C] la refleja en un rayo corto delante de ti.',
        story='Los aprendices de la Torre pulen lentes durante años. Uno pulió una hoja. La Torre lo expulsó por usar el '
              'vidrio para matar; él se quedó en la puerta, con su hoja, esperando a que le dejaran volver.',
        look=dict(f='espada', L=34, w=2, blade=(190, 230, 255), curve=0.18, guard='disco', gcol=(210, 180, 110), grip=(40, 50, 80),
                  pommel=(210, 180, 110), glass=True),
        at=('torre_lentes', 3, 6, 'Junto a la puerta de la Torre, donde esperó el aprendiz expulsado hasta morir.')),
    'h_arco_prisma': dict(
        name='Arco de los vigías de la Torre', base='arco', fac='Torre de las Mil Lentes', r=2, dmg=14, req=dict(des=12, int=10), sc=dict(des='C', int='C'),
        heavy=A(t='proj', proj='flecha', np=3, spread=0.5, spd=900, m=0.9, life=0.9, pierce=1, cd=0.7, st=16, n='Flecha prismática'),
        desc='Arco de cristal. El fuerte dispara una flecha que se parte en tres, como la luz en un prisma.',
        story='Los vigías de la Torre disparan desde los balcones de cristal. Las flechas atraviesan las lentes y salen '
              'partidas, como la luz.',
        look=dict(f='arco', wood=(160, 210, 240), tips=(230, 245, 255), string=(220, 235, 255)),
        drop=('arquero_cristal',)),

    # --- la Corona (Solmeria, la Ciudad Dorada)
    'h_espada_aurora': dict(
        name='Espada larga de la Guardia de la Aurora', base='espada', fac='La Corona', r=3, dmg=17, req=dict(fue=14, des=12, fe=12),
        sc=dict(fue='C', des='C', fe='D'),
        heavy=A(t='thrust', rng=104, w=26, lunge=46, m=1.8, cd=0.75, n='Estocada real'),
        art=A(t='wave', np=1, spd=640, life=0.5, w=70, m=1.3, acd=8, st=18, n='Corte del alba'),
        desc='Espada larga dorada de la guardia personal del Rey. [C] suelta un tajo de luz.',
        story='La Guardia de la Aurora protegía al Rey David en el Palacio. Cuando el Rey dejó de salir, siguieron en sus puestos. '
              'Mil años después, algunos siguen de pie, con la espada desenvainada, mirando una puerta que no se abre.',
        look=dict(f='espada', L=33, w=3, blade=(236, 226, 190), guard='sol', gcol=(230, 190, 80), grip=(240, 230, 210), pommel=(230, 190, 80)),
        at=('solmeria', -4, 8, 'En las manos de un guardia de la Aurora muerto de pie ante una puerta del palacio.')),
    'h_alabarda_aurora': dict(
        name='Alabarda de la Aurora', base='lanza', fac='La Corona', r=3, dmg=19, req=dict(fue=16, des=12), sc=dict(fue='C', des='C'),
        combo=[A(t='arc', rng=118, arc=140, cd=0.62, n='Tajo de alabarda'), A(t='thrust', rng=124, w=26, cd=0.52, n='Estocada'),
               A(t='slam', off=90, aoe=80, m=1.4, cd=0.8, n='Golpe de hacha')],
        art=A(t='whirl', dur=0.7, r=130, tick=0.18, m=0.8, acd=8, st=22, n='Molino de la Aurora'),
        desc='Alabarda dorada: corta, pincha y golpea. [C] la hace girar a tu alrededor.',
        story='En la Puerta del Sol, la Guardia de la Aurora formaba con alabardas para recibir al Rey. La última vez que '
              'formaron, el Rey volvía de matar a Dios.',
        look=dict(f='lanza', head='alabarda', hcol=(230, 200, 110), shaft=(240, 230, 210), band=(230, 190, 80)),
        at=('puerta_sol', 3, 4, 'Apoyada en la Puerta del Sol, donde la Guardia de la Aurora formó por última vez.')),
}

# el mercenario no lleva un arma de facción concreta; el resto de orígenes sí
ORIGIN_WEAPON = {'caballero': 'h_espada_gris', 'mercenario': 'h_hacha_sinbandera', 'explorador': 'h_arco_limhaven',
                 'ladron': 'h_daga_callejon', 'desdichado': 'h_vendas_cadena'}

# probabilidad de que un enemigo suelte su arma
DROP_CHANCE = 0.05
DROP_CHANCE_ELITE = 0.35
# esquirlas que sueltan los enemigos (las patrullas de la Guardia llevan hierro gris)
SHARD_DROP = {'espadachin': 0.12, 'lancero': 0.12, 'ballestero': 0.12, 'capitan': 0.3, 'comandante': 0.4, 'arquero': 0.1}
SHARD_J_DROP = {'caballero_ceniza': 0.2, 'fundidor': 0.25, 'cultista': 0.08, 'golem_magma': 0.15}
SHARD_SHOP = {'brezal': [('esquirla', 400)], 'castillo_gris': [('esquirla', 350)], 'fragua': [('esquirla', 300), ('esquirla_j', 900)],
              'forja': [('esquirla_j', 1000)], 'bastion_norte': [('esquirla', 350)]}

ANSELMO_AT = ('brezal', '5')       # el herrero de Brezal (marca 5 de su plano; ver mundo.place_pt)


def drops_by_enemy():
    """Tipo de enemigo -> [(arma, solo élite)]."""
    out = {}
    for k, w in WEAPONS.items():
        for d in w.get('drop', ()):
            kind, _, el = d.partition('@')
            out.setdefault(kind, []).append((k, el == 'elite'))
    return out


DROPS = drops_by_enemy()


def weapon_cats():
    """Categorías para data.WEAPON_CATS: lo de la familia + lo propio del arma."""
    import copy
    from data import WEAPON_CATS
    out = {}
    for k, w in WEAPONS.items():
        b = WEAPON_CATS[w['base']]
        fam = FAMILY.get(w['base'], {})
        c = dict(name=w['name'], kind=b['kind'], dmg=w['dmg'], cd=w.get('cd', b['cd']), st=w.get('st', b['st']), kb=w.get('kb', b.get('kb', 120)),
                 crit=w.get('crit', b.get('crit', 0)), look=w['base'], unique=True, story=True, hw=True, ucol=w['look'].get('hcol') or w['look'].get('blade'),
                 combo=copy.deepcopy(w.get('combo') or b['combo']), heavy=copy.deepcopy(w.get('heavy') or fam.get('heavy') or b['heavy']),
                 art=copy.deepcopy(w.get('art') or fam.get('art') or b['art']), udesc=w['story'])
        if w.get('elem'):
            c['elem'] = w['elem']
        out[k] = c
    return out


def scaling():
    return {k: dict(w['sc']) for k, w in WEAPONS.items()}


def make(key, up=0):
    """Un arma de la historia (fija): mismo nombre y daño siempre; +up del herrero."""
    from data import WEAPON_CATS
    c = WEAPON_CATS[key]
    w = WEAPONS.get(key)
    if w:
        r = w['r']
    elif c.get('cat'):
        import magia
        r = 3 if magia.CATALYSTS[key]['pot'] >= 110 else 2
    else:
        r = 4
    base = c['dmg'] if not c.get('cat') else 10.0
    it = {'t': 'w', 'c': key, 'n': c['name'] + (f' +{up}' if up else ''), 'r': r, 'd': round(base * up_mult(up), 1), 'e': c.get('elem', ''),
          'a': [], 'up': up, 'fx': 1}
    return it


def is_fixed(it):
    """¿Es un arma fija de la historia (de facción, de jefe o catalizador)?"""
    return bool(it) and it.get('t') == 'w' and it.get('fx') == 1


def item_mat(k, n=1):
    m = MATS[k]
    return {'t': 'm', 'k': k, 'n': m['n'] + (f' x{n}' if n > 1 else ''), 'r': 1 if k == 'esquirla' else 3, 'q': n}


def meets(attrs, req):
    """Atributos que faltan para un requisito: {attr: valor pedido}."""
    return {a: v for a, v in req.items() if attrs.get(a, 10) < v}


def req_of(cat):
    """Requisitos de cualquier arma de la historia (las de facción, los catalizadores y las de jefe)."""
    w = WEAPONS.get(cat)
    if w:
        return w['req']
    import magia
    if cat in magia.CATALYSTS:
        return magia.CATALYSTS[cat]['req']
    return UNIQUE_REQ.get(cat, {})


UNIQUE_REQ = {'u_lanza_guia': dict(des=16, fue=12), 'u_pala': dict(fue=18, des=8), 'u_cantaro': dict(fue=16, int=10), 'u_cirial': dict(fue=16, fe=14), 'u_mangual': dict(fue=18, fe=12), 'u_garfio': dict(fue=16, des=10), 'u_garras': dict(fue=14, des=10), 'u_cadena': dict(fue=14, des=12), 'u_asta': dict(fue=14, fe=10), 'u_estoque': dict(des=16, fue=8), 'u_hoces': dict(fue=12, des=16), 'u_martillo_heraldo': dict(fue=20, fe=14), 'u_daga_heraldo': dict(des=14, fe=10)}
