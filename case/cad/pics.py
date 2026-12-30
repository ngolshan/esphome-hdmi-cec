from build import *
import render as rnd
D=parts(); L=lambda names:[(D[n][0],D[n][1],1.0) for n in names]; o=O+'renders/'; os.makedirs(o,exist_ok=True); scr=['Screw_%d'%i for i in range(4)]; brk=['Breakout_PCB','HDMI_male','HDMI_female','Solder']
up=lambda n,z:(D[n][0].translated(V(0,0,z)),D[n][1],1.0)
k=int(sys.argv[1])        # picture group 0..2, run side by side
_r=rnd.render; rnd.render=lambda it,*a:_r([i for i in it if i[0].Faces],*a)
if k==0:
    rnd.render(L(['Base','Cover']+brk+['XIAO']+scr),o+'closed_usb_socket_end.png',(.75,-.8,-.6),(0,0,1))
    rnd.render(L(['Base','Cover']+brk+['XIAO']+scr),o+'closed_male_end.png',(-.6,.8,-.6),(0,0,1))
    rnd.render(L(['Base','XIAO','Wire_CEC','Wire_GND']),o+'open_xiao_and_wires.png',(0,0,-1),(0,1,0))
if k==1:
    rnd.render(L(['Base','XIAO']+brk),o+'open_breakout_in.png',(.5,.7,-1),(0,0,1))
    rnd.render(L(['Base']),o+'base.png',(.45,.75,-1),(0,0,1))
    f=D['Cover'][0].copy(); f.rotate(V(0,0,0),V(0,1,0),180); rnd.render([(f,D['Cover'][1],1.0)],o+'cover_inside.png',(.35,.75,-1),(0,0,1))
if k==2:
    rnd.render([up('Base',0),up('XIAO',14)]+[up('Insert_%d'%i,9) for i in range(4)]+[up(n,24) for n in brk]+[up('Cover',38)]+[up(n,52) for n in scr],o+'exploded.png',(.75,-.8,-.4),(0,0,1),(1100,1400))
    c=box(-60,-60,-9,60,UY,90); rnd.render([(D[n][0].common(c),D[n][1],1.0) for n in D if not n.startswith('Screw')],o+'section_usb.png',(0,-1,0),(0,0,1))
    c=box(-60,-60,-9,HOLES['LM'][0],90,90); rnd.render([(D[n][0].common(c),D[n][1],1.0) for n in D if not n.startswith('Wire')],o+'section_screws.png',(-1,0,0),(0,0,1))
