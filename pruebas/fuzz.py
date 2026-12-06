import os, sys, random, traceback
os.environ['SDL_VIDEODRIVER']='dummy'; os.environ['SDL_AUDIODRIVER']='dummy'
os.environ['HOME']=os.path.join(__import__('tempfile').gettempdir(), 'nocturna_pruebas', 'home')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame; pygame.init()
from client import GameClient, Fonts, W, H
from sfx import Sfx
from server import Server
from data import *
from contenido import RELIC_ORDER
screen=pygame.display.set_mode((W,H)); F=Fonts(); sfx=Sfx()
seed=int(sys.argv[1]); N=int(sys.argv[2])
HIST=bool(os.environ.get('HISTORIA'))
if HIST:
    import historia_guardado; historia_guardado.delete()
srv=Server('t',lan=False,story=HIST); conn=srv.add_local(); conn.send({'t':'hello','name':'T','char':'vanguardia'})
for _ in range(10): srv.update(0.02)
srv.metas[1]={'_chars':list(CHARACTERS),'_weapons':list(NEW_WEAPONS),'_skins':[],'_relics':[]}
if not HIST: srv.start_game()
msgs=conn.recv(); wi=[i for i,m in enumerate(msgs) if m.get('t')=='welcome'][-1]
g=GameClient(screen,conn,msgs[wi],srv,sfx,F,'T',msgs[wi+1:])
w=srv.world; p=w.players[1]
w.wev_next = 5.0  # eventos del mundo pronto
for _k in ("bomba", "cuchillos", "ceniza_lobos", "furia"): p.__dict__.setdefault("cons", {})[_k] = 3
p.csel = "bomba"
w.wx = "tormenta"; w.wx_t = 60
K=[pygame.K_q,pygame.K_r,pygame.K_c,pygame.K_SPACE,pygame.K_f,pygame.K_1,pygame.K_2,pygame.K_3,pygame.K_4,pygame.K_5,pygame.K_g,pygame.K_t,pygame.K_z]
rnd=random.Random(seed); errs=0
cats=[c for c in WEAPON_CATS if not WEAPON_CATS[c].get('form')]
def run(n):
    for i in range(n):
        evs=[pygame.event.Event(pygame.KEYDOWN,key=rnd.choice(K),mod=0,unicode='',scancode=0)] if i%7==0 else []
        g.lmb=rnd.random()<0.3; g.rmb=rnd.random()<0.1
        g.frame(0.016,evs)
run(30); p.dropping=False
for it in range(N):
    try:
        p.char=rnd.choice(list(CHARACTERS)); p.relics=rnd.sample(RELIC_ORDER,3)
        p.weapons=[make_unique(rnd,c) if c.startswith('u_') else make_weapon(rnd,rnd.randrange(5),c) for c in rnd.sample(cats,3)]
        w.calc_stats(p)
        rr_=rnd.random()
        if rr_<0.15 and getattr(w.gm,'zones',None):
            z=rnd.choice(w.gm.zones); w.tp(p,z['x'],z['y'])
        elif rr_<0.25 and getattr(w.gm,'catas',None):
            c=rnd.choice(w.gm.catas); w.tp(p,*c['door'])
        elif rr_<0.32 and getattr(w.gm,'npcs',None):
            n_=rnd.choice(w.gm.npcs); w.tp(p,n_['x'],n_['y']+50); w.d_npc_action(p,['npc',n_['id'],'accept']); w.interact(p)
        elif rnd.random()<0.35 and w.gm.dungeons:
            d=rnd.choice(w.gm.dungeons); w.tp(p,d['bx'],d['by']+250)
        elif HIST:
            w.tp(p,*w.free_spot_near(rnd.uniform(0.1,0.9)*w.gm.w*TILE,rnd.uniform(0.1,0.9)*w.gm.h*TILE,16,400))
        else:
            w.tp(p,rnd.uniform(4000,9000),rnd.uniform(4000,9000))
        for k in range(rnd.randrange(2,6)):
            w.spawn_enemy(rnd.choice([e for e in ENEMIES if ENEMIES[e].get('ai')!='minion']),p.x+rnd.uniform(-200,200),p.y+rnd.uniform(-200,200),3)
        for rep in range(3):
            p.ult=100; p.q_cd=0; p.art_cd=0; p.st=p.mst; p.hp=p.mhp
            run(60)
    except Exception:
        errs+=1; traceback.print_exc()
        if errs>4: break
print('ERRS',errs)
