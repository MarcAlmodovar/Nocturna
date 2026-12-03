"""Fase D (servidor): postura, guardia rota, golpe crítico y élites con rasgos."""
import os, sys, math, random
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['HOME'] = os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from server import Server
from data import *
from contenido_d import AFFIXES
srv = Server('t', lan=False); conn = srv.add_local(); conn.send({'t': 'hello', 'name': 'T', 'char': 'vanguardia'})
for _ in range(10): srv.update(0.02)
srv.start_game()
for _ in range(5): srv.update(0.02)
w = srv.world; p = w.players[1]; p.dropping = False
for _ in range(20): w.step(1 / 30)
errs = 0
# postura en enemigo normal
e = w.spawn_enemy('capitan', p.x + 60, p.y, 3); e.active = True
evs = []
orig_ev = w.ev
def cap(*a):
    evs.append(a[0]); orig_ev(*a)
w.ev = cap
for i in range(40):
    if e.hp <= 0: break
    w.hurt_ent(e, e.mhp * 0.06, '', p)
    if 'pbreak' in evs: break
print('pbreak normal:', 'pbreak' in evs, 'hp', int(e.hp), '/', int(e.mhp))
hp0 = e.hp
w.hurt_ent(e, 10, '', p)
print('crush:', 'crush' in evs, 'daño del golpe:', int(hp0 - e.hp))
# postura en jefe
b = next(x for x in w.ents.values() if x.boss and not x.final and not getattr(x, 'dboss', False) and not x.dormant)
b.awake = True
for i in range(60):
    w.hurt_ent(b, b.mhp * 0.02, '', p)
    if getattr(b, 'broken', 0) > w.time: break
print('jefe roto:', getattr(b, 'broken', 0) > w.time, 'stun' in b.status)
# élites con cada rasgo
for a in AFFIXES:
    try:
        x = w.spawn_enemy('bandido', p.x + random.uniform(-200, 200), p.y + random.uniform(-200, 200), 3)
        w.d_make_elite(x, 1); x.affixes = [a]; x.acode = AFFIXES[a][0]
        if a == 'escarcha': x.shmax = x.shield = x.mhp * 0.35
        x.active = True; x.target = p.id
        for _ in range(90):
            p.hp = p.mhp; w.step(1 / 30)
        w.hurt_ent(x, 5, '', p)
        snap = w.d_snap_ent(x)
        w.kill_ent(x, p)
        for _ in range(40):
            p.hp = p.mhp; w.step(1 / 30)
        print(f'{a:10s} ok  snap={snap}')
    except Exception:
        import traceback; traceback.print_exc(); errs += 1
# élites al azar en manadas
n = sum(1 for x in w.ents.values() if getattr(x, 'affixes', None))
print('élites con rasgos en el mapa:', n, ' kk:', dict(list(p.rs.get('kk', {}).items())[:4]))
print('ERRORES', errs)
