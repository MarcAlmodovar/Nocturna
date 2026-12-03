import os, sys, traceback
os.environ['SDL_VIDEODRIVER']='dummy'; os.environ['SDL_AUDIODRIVER']='dummy'
os.environ['HOME']=os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from data import *
OUT=os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'capturas'); os.makedirs(OUT,exist_ok=True)
screen=pygame.display.set_mode((W,H)); F=Fonts(); sfx=Sfx()
srv=Server('t',lan=False); conn=srv.add_local(); conn.send({'t':'hello','name':'T','char':sys.argv[1] if len(sys.argv)>1 else 'vanguardia'})
for _ in range(10): srv.update(0.02)
srv.start_game()
msgs=conn.recv(); wi=[i for i,m in enumerate(msgs) if m.get('t')=='welcome'][-1]
g=GameClient(screen,conn,msgs[wi],srv,sfx,F,'T',msgs[wi+1:])
w=srv.world; p=w.players[1]
def run(n, shot=None):
    for i in range(n):
        p.hp=p.mhp
        r=g.frame(1/30,[])
    if shot: pygame.image.save(screen, f'{OUT}/{shot}.png')
run(40)
p.dropping=False
only=sys.argv[2:] or None
for d in w.gm.dungeons:
    b=w.ents[w.dboss_ids[d['id']]]
    if only and b.kind not in only: continue
    w.tp(p, d['ix'], d['iy']); run(45, f"{b.kind}_0entrada")
    w.tp(p, d['bx'], d['by']+330); run(20)
    for tt,nm in ((0.8,'1'),(2.2,'2'),(3.6,'3'),(5.4,'4')):
        run(int(tt*30) - (0 if nm=='1' else int(prev*30)), f"{b.kind}_intro{nm}"); prev=tt
    run(120, f"{b.kind}_combate")
    b.hp=b.mhp*0.45; run(150, f"{b.kind}_fase2")
    for i in range(150):
        if b.alive and not b.hidden and not b.invuln: w.hurt_ent(b,b.hp+10,'',p)
        run(1)
        if not b.alive: break
    run(60, f"{b.kind}_liberada")
print('ok')
