import os, sys, traceback
os.environ['SDL_VIDEODRIVER']='dummy'; os.environ['SDL_AUDIODRIVER']='dummy'
os.environ['HOME']=os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from server import Server
from data import *
srv=Server('t',lan=False); c=srv.add_local(); c.send({'t':'hello','name':'T','char':'vanguardia'})
for _ in range(5): srv.update(0.04)
srv.start_game()
w=srv.world; p=w.players[1]
p.dropping=False
errs=0
for d in w.gm.dungeons:
    b=w.ents[w.dboss_ids[d['id']]]
    w.tp(p, d['ix'], d['iy']); p.mhp=p.hp=99999; p.iframe=0
    w.step(TICK); w.events=[]; assert not ('fintro' in [e[0] for e in w.events])
    w.tp(p, d['bx'], d['by']+300)
    evs=[]
    for i in range(30*9):
        w.step(TICK); evs+= [e[0] for e in w.events]; w.snapshot(p); w.events=[]
        p.hp=p.mhp
        if not b.dormant and not b.fin_intro: break
    assert 'fintro' in evs, (d['name'],'no despierta', b.x-p.x, b.y-p.y)
    sp1,sp2=DB_SPECIAL[b.kind]
    for atk in sp1+sp2:
        try:
            b.gen=getattr(w,'ba_'+atk)(b); b.wait=0
            for i in range(30*12):
                w.step(TICK); w.snapshot(p); w.events=[]; p.hp=p.mhp
                if b.gen is None: break
            else: print('  ataque no termina',atk)
        except Exception:
            errs+=1; traceback.print_exc()
    b.hp=b.mhp*0.45
    for i in range(30*12):
        w.step(TICK); s=w.snapshot(p); w.events=[]; p.hp=p.mhp
    st=s['me'].get('dgs')
    nh=len(w.hazards)
    loot0=set(w.loot)
    for i in range(200):
        if b.alive and not b.hidden and not b.invuln: w.hurt_ent(b, b.hp+10, '', p)
        w.step(TICK); s=w.snapshot(p); w.events=[]; p.hp=p.mhp
        if not b.alive and i>10: break
    new=[w.loot[l]['item']['c'] for l in w.loot if l not in loot0 and w.loot[l]['item'].get('t')=='w']
    print(f"{d['name']:30s} {b.kind:17s} p2={b.p2} dgs={st}->{s['me'].get('dgs')} peligros={nh} drop={new}")
print('ERRORES', errs)
