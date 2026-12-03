import os, sys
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
for kind in FINALS:
    srv=Server('t',lan=False); conn=srv.add_local(); conn.send({'t':'hello','name':'T','char':'vanguardia'})
    for _ in range(10): srv.update(0.02)
    srv.final_choice=kind
    srv.start_game()
    msgs=conn.recv(); wi=[i for i,m in enumerate(msgs) if m.get('t')=='welcome'][-1]
    g=GameClient(screen,conn,msgs[wi],srv,sfx,F,'T',msgs[wi+1:])
    w=srv.world; p=w.players[1]
    def run(n, shot=None):
        for i in range(n):
            p.hp=p.mhp; g.frame(1/30,[])
        if shot: pygame.image.save(screen, f'{OUT}/F_{kind}_{shot}.png')
    run(30); p.dropping=False
    w.day=3; w.start_final(); w.enter_arena(p)
    run(60)
    b=w.ents[w.night_boss]
    w.tp(p,b.x,b.y+300); run(260, '0')
    b.hp=b.mhp*0.45; run(150,'1')
    b.hp=b.mhp*0.2; run(150,'2')
print('ok')
