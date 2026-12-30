"""Inline HDMI CEC case, STACKED: HDMI-A male/female breakout above a Seeed XIAO ESP32-C6, USB-C out of the side. Units mm. The XIAO lies face-down, antenna towards the floor.
Frame: seen from the breakout's printed side, male plug towards -y, female towards +y, USB towards -x. x=0,y=0 is the breakout PCB's left/male corner. z=0 bed face of the base.
PRINT: base as modelled (z=0 on the bed); cover flipped (z=H on the bed, screw heads down). 0.2 mm layers, no supports.
Sources: breakout 27.97 x 29.58 from the seller's CAD drawing; hole and pin positions scaled from the same drawing (its 21.72 hole spacing checks to 0.01);
female connector from the HD01-AF straddle-mount drawing; XIAO outline, pads and antenna from Seeed's C6 KiCad file, heights from Seeed's S3 STEP; inserts from CNC Kitchen's chart."""
import sys,os
O=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(os.sep,'/')+'/'      # the case/ folder; run with FreeCAD's own Python
import FreeCAD as A,Part,numpy as np
V=A.Vector; C=.4; CO=1.0                                    # small chamfer (2 layers), outermost chamfer (5 layers)
def box(x0,y0,z0,x1,y1,z1): return Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
cyl=lambda d,z0,z1,x,y:Part.makeCylinder(d/2,z1-z0,V(x,y,z0))
cone=lambda d0,d1,z0,z1,x,y:Part.makeCone(d0/2,d1/2,z1-z0,V(x,y,z0))
# ---- bought parts
BW,BL,BT=27.97,29.58,1.6; CX=BW/2
HOLES={'LM':(3.34,6.43),'RM':(25.07,6.43),'LF':(2.95,23.11),'RF':(24.63,23.11)}      # drawn 3.0 dia
PIN=lambda n:(CX+(4.5-(n-1)//2)*2.54,13.54 if n%2 else 16.08)                         # header hole n (20 = SH)
MALE,FEM=12.6,11.15; CW=15.0; CHT=5.55                                                # connector lengths past the PCB, width, height
XW,XL,XT=17.78,20.95,1.25; USB_TOP=4.46                                               # XIAO PCB; top of the USB shell above the PCB underside
# ---- levels
FL=1.6; SZ=2.4; ZP=SZ+USB_TOP; ZR=5.6; ZB=11.8; ZT=ZB+BT; ZC=ZB+BT/2; ZCH=ZB-2.4; ZV=ZB+4.0      # floor; seat of the USB shell; XIAO's bare side (faces up); its component side (side rails); breakout underside = parting line, top, centre; floor and ceiling of the connector channel
ZS=6.8; ZN=5.8                                                                        # parting line steps down over the USB port: beside the port, and just above its shell
CBD,CBH,CLR,INS=5.2,2.8,2.9,4.0; SEAT=ZB+3.6; H=SEAT+CBH; ZH=ZB-5.6                   # M2.5x8 SHCS: counterbore, clearance hole, insert hole, head seat, blind end of the insert holes (1.2 past the screw)
# ---- plan
W=1.2; X0,X1=-1.5,BW+1.5; Y0,Y1=-1.5,BL+11.0                                          # male shell sticks out 11.1, female mouth is flush
IX0,IX1,IY0=X0+W,X1-W,Y0+W                                                            # cover's inside faces, .3 off the breakout; the screws through the breakout stop it before these do
s=.2; NW=7.9; NF=7.7; NM=CX-7.04; YS=BL+.15; YC=3.6                                   # gap; half widths of the connector channel: general, beside the female body, beside the male inserts
P0,P1=10.33,28.51; YX=P0+.2; UY=YX+XW/2                                               # XIAO pocket, its low edge, USB centre
XWL=X0+1.6; XFR=XWL+.1; XRE=XFR+XL; XST=XRE+.35                                        # inner face of the USB wall, XIAO front edge, rear edge, stop
RAIL=.8; LIP=(YX+2.5,YX+11.5); UFL=YX+11.9                     # rails under the pad rows (.2 gap + .6 under the board, where no XIAO has parts); along y: lip, start of the space for an antenna cable
SM=[HOLES['LM'],HOLES['RM']]; SF=[(2.7,34.4),(BW-2.7,34.4)]; SCR=SM+SF
PAD=lambda n:(XFR+XL-(18.03-2.54*n),YX+XW-16.51)                                         # XIAO pads next to the USB: 0=5V 1=GND 2=3V3 3=D10
def outer(z0,z1,bottom):
    b=box(X0,Y0,z0,X1,Y1,z1); b=b.makeChamfer(CO,[e for e in b.Edges if abs(e.Vertexes[0].Z-e.Vertexes[-1].Z)>1])
    zb,zp=(z0,z1) if bottom else (z1,z0); at=lambda s,z:[e for e in s.Edges if all(abs(v.Z-z)<1e-6 for v in e.Vertexes)]
    b=b.makeChamfer(CO,at(b,zb)); return b.makeChamfer(C,at(b,zp))
def rp(x0,y0,x1,y1,z0,z1,rd=0,corners=''):
    """box with chosen upright corners rounded; corners named by quadrant, e.g. '+-' = x max, y min"""
    b=box(x0,y0,z0,x1,y1,z1)
    if not rd: return b
    want=[(x1 if c[0]=='+' else x0,y1 if c[1]=='+' else y0) for c in corners.split()]
    return b.makeFillet(rd,[e for e in b.Edges if abs(e.Vertexes[0].Z-e.Vertexes[-1].Z)>1e-6 and any(np.hypot(e.Vertexes[0].X-x,e.Vertexes[0].Y-y)<1e-6 for x,y in want)])
def fuse(L):
    a=L[0]
    for q in L[1:]: a=a.fuse(q)
    return a.removeSplitter()
def top(s,z,sel=lambda e:True,c=C):
    """small chamfer on the free edges of a solid's top (or bottom) face at z"""
    E=[e for e in s.Edges if all(abs(v.Z-z)<1e-6 for v in e.Vertexes) and abs(e.BoundBox.ZLength)<1e-5 and sel(e)]; return s.makeChamfer(c,E) if E else s
def wedge(P,d):
    """triangular cutter for one chamfer: three points, swept by d"""
    P=[V(*q) for q in P]; return Part.Face(Part.makePolygon(P+P[:1])).extrude(V(*d))
def rim(s_,y,xs,z1,z0):
    E=[e for e in s_.Edges if all(abs(q.X-y)<1e-6 for q in e.Vertexes) and any(a-.01<=e.CenterOfMass.y<=b_+.01 for a,b_ in xs) and z0-.01<=e.CenterOfMass.z<=z1-.05]
    return s_.makeChamfer(C,E)
_seen={}
def convex(s_):
    """sharp outside corners still left: (midpoint, length, upright?)"""
    o=[]
    for e in s_.Edges:
        fs=s_.ancestorsOfType(e,Part.Face)
        if len(fs)!=2 or e.Length<1: continue
        m=e.valueAt((e.FirstParameter+e.LastParameter)/2); k=(round(m.x,4),round(m.y,4),round(m.z,4),round(e.Length,4),tuple(sorted(round(f_.Area,3) for f_ in fs)))
        if k in _seen:
            if _seen[k]: o.append((m,e.Length,e.BoundBox.ZLength>1e-4))
            continue
        _seen[k]=False; N=[f_.normalAt(*f_.Surface.parameter(m)) for f_ in fs]; I=lambda v_:s_.isInside(m+v_*.04,1e-6,False)
        if abs(N[0].dot(N[1]))<.1 and not I(N[0]-N[1]) and not I(N[1]-N[0]) and not I(N[0]+N[1]) and I((N[0]+N[1])*-1): _seen[k]=True; o.append((m,e.Length,e.BoundBox.ZLength>1e-4))
    return o
def soften(s_,skip):
    """small chamfer on every sharp corner left, one at a time, keeping only results that stay sound"""
    done=0; bad=[]
    for up in (True,False):
        while True:
            c=[q for q in convex(s_) if q[2]==up and not skip(q[0]) and all((q[0]-b_).Length>1e-3 for b_ in bad)]
            if not c: break
            m=max(c,key=lambda q:q[1])[0]; e=min(s_.Edges,key=lambda E:(E.valueAt((E.FirstParameter+E.LastParameter)/2)-m).Length)
            try:
                n=s_.makeChamfer(C,[e])
                if not n.isValid() or len(n.Solids)!=1 or n.common(n).Volume<n.Volume*.999 or not 0<s_.Volume-n.Volume<9: raise ValueError
                s_=n if n.ShapeType=='Solid' else n.Solids[0]; done+=1
            except Exception: bad.append(m)
    return s_,done,bad
near=lambda m:any(np.hypot(m.x-x,m.y-y)<3 for x,y in SCR)
def make_base():
    b=outer(0,ZB,True); U=ZB+1
    cav=fuse([box(XWL,P0,FL,XST,P1,U),                                                # XIAO pocket
        rp(XST-1,P0,X1-1.6,P1,8.8,U,1.0,'+- ++'),                                      # solid behind it up to here, to take the push of a USB plug; clears the header holes
        rp(XST-1,UFL,X1-1.6,P1,FL,U,1.0,'++'),                                          # space for an antenna cable beside the u.FL socket
        box(XWL,P0-.3,FL,PAD(3)[0]+1.4,P0+.01,U)])                          # room for solder at GND to D10
    cav=cav.cut(box(XWL-.01,UY-4.8,FL-.01,XWL+4.0,UY+4.8,SZ))                         # seat for the USB shell
    # the board slides in from the USB side on two rails, USB end held up a little, goes under the lip, then the USB end drops behind the sill
    XR0=PAD(3)[0]+1.4; XR1=PAD(6)[0]+1.3
    for x0,y0,y1 in ((XR0,P0-.01,P0+RAIL),(XWL+4.6,P1-RAIL,P1+.01)):                   # low-y rail starts after the soldered pads; both end 45 deg so the board can't catch
        cav=cav.cut(Part.Face(Part.makePolygon([V(*q) for q in ((x0,y0,FL-.01),(XR1,y0,FL-.01),(XR1,y0,ZR),(x0+1,y0,ZR),(x0,y0,ZR-1),(x0,y0,FL-.01))])).extrude(V(0,y1-y0,0)))
    # lip over the XIAO's rear edge: 45 deg underside, so it prints without support
    q=[V(XST+.5,LIP[0],6.8),V(XST,LIP[0],6.8),V(XST,LIP[0],7.2),V(XST-.8,LIP[0],8.0),V(XST-.8,LIP[0],8.4),V(XST-.4,LIP[0],8.8),V(XST+.5,LIP[0],8.8)]
    cav=cav.cut(Part.Face(Part.makePolygon(q+q[:1])).extrude(V(0,LIP[1]-LIP[0],0)))
    b=b.cut(cav)
    b=b.cut(fuse([box(CX-NW,Y0-1,ZCH,CX+NW,YC,U),box(CX-NM,YC-.01,ZCH,CX+NM,P0+.01,U),box(CX-NW,P1-.01,ZCH,CX+NW,YS,U),box(CX-NF,YS-.01,ZCH,CX+NF,Y1+1,U)]))      # connector channel; the breakout lies on the two sides of it
    b=b.cut(fuse([box(X0-1,P0,ZS,XWL+.01,P1,U),box(X0-1,UY-4.8,SZ,XWL+.01,UY+4.8,U)]))      # wall steps down over the USB port, which is open at the top
    for x,y in SCR: b=b.cut(cyl(INS,ZH,U,x,y)).cut(cone(INS,INS+2*C+.02,ZB-C,ZB+.01,x,y))
    k=.01; b=b.cut(wedge([(X0-k,P0,ZS-C-k),(X0-k,P0,ZS+k),(X0+C+k,P0,ZS+k)],(0,P1-P0,0)))                                            # chamfers cut directly: the step beside the USB port, the channel beside the female body
    b=b.cut(wedge([(XWL+k,P0,ZS-C-k),(XWL+k,P0,ZS+k),(XWL-C-k,P0,ZS+k)],(0,P1-P0,0)))                                                  # lead-in on the inside of the sill
    for g in (1,-1): b=b.cut(wedge([(CX+g*(NF-k),YS,ZB-C-k),(CX+g*(NF-k),YS,ZB+k),(CX+g*(NF+C+k),YS,ZB+k)],(0,Y1+1-YS,0)))
    b=b.removeSplitter(); b=rim(b,X0,[(UY-4.8,UY+4.8)],ZS-C,SZ)
    return soften(b,lambda m:abs(m.x-(XST-.8))<.5 and m.z>7 and LIP[0]-.1<m.y<LIP[1]+.1)
def make_cover():
    c=outer(ZB,H,False); lo=ZB-1
    t_=box(X0,P0+.15,ZS,IX0,P1-.15,ZB+1).fuse(box(X0,UY-4.6,ZN,IX0,UY+4.6,ZS+.01))    # the wall reaches down to the USB shell and holds it in z
    v=fuse([box(IX0,IY0,lo,IX1,BL+.3,ZT),                                             # around the breakout; the face at ZT holds it down
        box(CX-NW,Y0-1,lo,CX+NW,Y1+1,ZV),                                             # connector channel, end to end
        rp(IX0+.6,P0+s,IX1-.6,24.0,lo,ZV,1.0,'-- +- -+ ++')])                          # room above the header holes
    c=c.fuse(t_).cut(v); k=.01
    for ya,yb in ((P0+.15,UY-4.6),(UY+4.6,P1-.15)): c=c.cut(wedge([(X0-k,ya-(ya<UY),ZS+C+k),(X0-k,ya-(ya<UY),ZS-k),(X0+C+k,ya-(ya<UY),ZS-k)],(0,yb-ya+1,0)))      # the step beside the USB port
    for x,y in SCR:                                                                   # counterbore on the bed, then two bridging layers that step to the round hole
        z=ZT if y<20 else ZB
        a=CLR/2; c=c.cut(cyl(CBD,SEAT,H+1,x,y)).cut(cone(CBD,CBD+2*C+.02,H-C,H+.01,x,y)).cut(cyl(CLR,z-1,SEAT,x,y))
        c=c.cut(cyl(CBD,SEAT-.2,SEAT+.01,x,y).common(box(x-9,y-a,0,x+9,y+a,99))).cut(box(x-a,y-a,SEAT-.4,x+a,y+a,SEAT-.19)).cut(cone(CLR+2*C+.02,CLR,z-.01,z+C,x,y))
    for ya,yb,yin in ((Y1-C,Y1+1,Y1-C),(Y0-1,Y0+C,Y0+C)):                             # chamfer round the two HDMI openings
        k=box(CX-NW-C,ya,lo,CX+NW+C,yb,ZV+C); c=c.cut(k.makeChamfer(C,[e for e in k.Edges if all(abs(q.Y-yin)<1e-6 for q in e.Vertexes) and e.CenterOfMass.z>lo+.1]))
    c=c.removeSplitter()
    return soften(c,lambda m:(near(m) and m.z>SEAT-1) or abs(m.y-IY0)<.01 or abs(m.x-IX0)<.01)      # left sharp: the bridging steps, and the inside edges of the thin walls
import hashlib,time
KEY=hashlib.md5(open(O+'cad/build.py','rb').read()).hexdigest()[:10]; CA=O+'cad/_cache/'; os.makedirs(CA,exist_ok=True)
def get(n):
    f=CA+'%s_%s.brep'%(n,KEY)
    if not os.path.exists(f):
        t0=time.time(); s_,k,bad=(make_base if n=='base' else make_cover)(); s_.exportBrep(f); print(n,'built in %.0f s, chamfers added %d, refused'%(time.time()-t0,k),[tuple(round(q,1) for q in m) for m in bad],flush=True)
    s_=Part.Shape(); s_.importBrep(f); return s_
# ================= bought parts, for fit checks and pictures =================
def breakout():
    p=box(0,0,ZB,BW,BL,ZT)
    for h in HOLES.values(): p=p.cut(cyl(3.0,0,20,*h))
    for n in range(1,21): p=p.cut(cyl(1.0,0,20,*PIN(n)))
    z0,z1=ZC-CHT/2,ZC+CHT/2; m=box(CX-6.95,-MALE,ZC-2.225,CX+6.95,-2.7,ZC+2.225).fuse(box(CX-7.05,-2.7,ZC-2.6,CX+7.05,0,ZC+2.6)).cut(box(CX-6.45,-MALE-1,ZC-1.7,CX+6.45,-MALE+7,ZC+1.7))
    f=box(CX-CW/2,BL,z0,CX+CW/2,BL+FEM,z1).cut(box(CX-7,BL+2,ZC-2.275,CX+7,BL+20,ZC+2.275)); t=box(CX-5.4,BL+1,ZC-.45,CX+5.4,BL+FEM-1,ZC+.45)
    pads=Part.makeCompound([box(CX+q-.6,a,z,CX+q+.6,a+3.2,z+.8) for q in (-6.95,6.95) for a in (0,BL-3.2) for z in (ZT,ZB-.8)]+[box(CX-4.75,a,z,CX+4.75,a+2.8,z+.5) for a in (0,BL-2.8) for z in (ZT,ZB-.5)])
    return p,m,f.fuse(t),pads
def xiao(tilt=0,lift=0):
    """Seeed's S3 solid with a block where the C6 has its ceramic antenna (5.2 x 2 x 1.1)"""
    q=Part.Shape(); q.read(O+'reference/XIAO-ESP32S3_v2.step'); q.rotate(V(0,0,0),V(1,0,0),90); q.rotate(V(0,0,0),V(0,0,1),180)      # STEP: x towards the USB end, y up, z across
    b_=max(q.Solids,key=lambda k:k.BoundBox.XLength*k.BoundBox.YLength).BoundBox; q.translate(V(XFR-b_.XMin,UY-b_.Center.y,-b_.ZMin))
    q=Part.makeCompound([q,box(XRE-2.15,YX+9.41,XT,XRE-.15,YX+14.61,XT+1.1)]); q.rotate(V(0,UY,0),V(1,0,0),180); q.translate(V(0,0,ZP))
    if tilt: q.rotate(V(XRE,0,ZP),V(0,1,0),tilt)
    return q
def screw(x,y): return cyl(4.5,SEAT,SEAT+2.5,x,y).fuse(cyl(2.5,SEAT-8,SEAT+.01,x,y)).cut(Part.Face(Part.makePolygon([V(x+1.155*np.cos(a),y+1.155*np.sin(a),SEAT+1.3) for a in np.arange(7)*np.pi/3])).extrude(V(0,0,2)))
def wire(P,d=1.3):
    w=Part.makePolygon([V(*p) for p in P]); s_=[]
    for a,b_ in zip(P,P[1:]): a,b_=V(*a),V(*b_); s_.append(Part.makeCylinder(d/2,(b_-a).Length,a,b_-a))
    return fuse(s_+[Part.makeSphere(d/2,V(*p)) for p in P])
def wires():
    c,g=PIN(13),PIN(17); d,e=PAD(3),PAD(1); m=lambda a,b_,k:[(*a,ZP-.4),(*a,ZP+1.3),(a[0],a[1]+k,ZP+2.4),(*b_,ZB-1.2),(*b_,ZB)]
    return {'Wire_CEC':wire(m(d,c,5)),'Wire_GND':wire(m(e,g,5))}
def parts():
    bs,cv=get('base'),get('cover'); p,m,f,t=breakout(); D={'Base':(bs,(.70,.70,.69)),'Cover':(cv,(.70,.70,.69)),'Breakout_PCB':(p,(.1,.55,.35)),'HDMI_male':(m,(.85,.75,.5)),'HDMI_female':(f,(.85,.75,.5)),'Solder':(t,(.8,.8,.8)),'XIAO':(xiao(),(.25,.25,.28))}
    for i,q in enumerate(SCR): z=ZB; D['Screw_%d'%i]=(screw(*q),(.25,.25,.27)); D['Insert_%d'%i]=(cyl(4.6,z-4,z,*q).cut(cyl(2.5,z-5,z+1,*q)),(.8,.65,.25))
    for n,c_ in (('Wire_CEC',(.9,.45,.1)),('Wire_GND',(.1,.1,.1))): D[n]=(wires()[n],c_)
    return D
if __name__=='__main__':
    import MeshPart; what=sys.argv[1]
    if what=='doc':
        d=A.newDocument('hdmi_cec')
        for n,(s_,c) in parts().items(): d.addObject('Part::Feature',n).Shape=s_
        d.recompute(); d.saveAs(O+'hdmi_cec_case.FCStd')
    else:
        s_=get(what); s_=s_.translated(V(-(X0+X1)/2,-(Y0+Y1)/2,0 if what=='base' else -H))
        if what=='cover': s_.rotate(V(0,0,0),V(1,0,0),180)
        m=MeshPart.meshFromShape(Shape=s_,LinearDeflection=.005,AngularDeflection=.1,Relative=False)
        print(what,'valid',s_.isValid(),'solids',len(s_.Solids),'mesh solid',m.isSolid(),'selfint',m.hasSelfIntersections(),'nonman',m.hasNonManifolds(),'z %.3f..%.3f'%(m.BoundBox.ZMin,m.BoundBox.ZMax),'vol cm3 %.2f'%(s_.Volume/1000),'mesh err %.3f%%'%(100*abs(m.Volume/s_.Volume-1)),'outside %.2f x %.2f x %.2f'%(X1-X0,Y1-Y0,H))
        os.makedirs(O+'print',exist_ok=True); m.write(O+'print/%s.stl'%what); s_.exportStep(O+'print/%s.step'%what)
