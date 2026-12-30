from build import *
D=parts(); P={k:v[0] for k,v in D.items()}
part=sys.argv[1]        # fit | drop | xiao | surf: independent, run side by side
if part=='fit':
    print('--- overlaps (mm3) and gaps to the printed parts')
    for n,s_ in P.items():
        if n in('Base','Cover'): continue
        o=[]
        for k in('Base','Cover'):
            i=P[k].common(s_).Volume; o.append('%s overlap %.3f gap %.3f'%(k,i,P[k].distToShape(s_)[0]))
        print('%-13s'%n,' | '.join(o),' z %.2f..%.2f'%(s_.BoundBox.ZMin,s_.BoundBox.ZMax))
    print('Shell/Lid overlap',P['Base'].common(P['Cover']).Volume)
    for a in('Wire_CEC','Wire_GND'):
        for b_ in('XIAO','Breakout_PCB','Solder','Wire_GND'):
            if a!=b_: print(a,b_,'overlap %.3f'%P[a].common(P[b_]).Volume)
if part=='drop':
    print('--- straight drop-in onto the base; and the cover coming down over everything')
    for n in('Breakout_PCB','HDMI_male','HDMI_female','Solder'): print(n,'worst %.3f'%max(P['Base'].common(P[n].translated(V(0,0,dz))).Volume for dz in(.5,1,2,4,6)))
    for n in('Breakout_PCB','HDMI_male','HDMI_female','Solder','XIAO','Base'): print('cover over',n,'worst %.3f'%max(P['Cover'].translated(V(0,0,dz)).common(P[n]).Volume for dz in(.5,2,5)))
if part=='xiao':
    # one continuous motion, no jumps: lowered in tilted (USB end up) 1.1 short of the stop, slid under the lip to the stop, then the USB end lowered. A plain block stands in for the PCB so its size can be changed.
    B=P['Base']; TIP=XST-.02
    def pcb(L,WD,T,th,dx):
        """rear lower edge kept on the rails; th = USB end up, deg; dx = distance still to go"""
        q=box(-L,UY-WD/2,0,0,UY+WD/2,T).fuse(box(-L-1.6,UY-4.47,-3.21,-L+5.7,UY+4.47,.01)); q.rotate(V(0,0,0),V(0,1,0),th); q.translate(V(TIP-T*np.sin(np.radians(th))-dx,0,ZR+.02)); return q
    print('--- XIAO going in: worst overlap (mm3) over the whole motion; the USB end must rise %.2f'%(ZS-ZR))
    for L,WD,T in ((20.95,17.78,1.25),(21.1,17.9,1.25),(21.25,18.0,1.25),(21.25,18.0,1.35)):
        o=[]
        for th in (4.5,6,8):
            dn=max(B.common(pcb(L,WD,T,th,1.1).translated(V(0,0,h))).Volume for h in np.arange(0,9,.3)); sl=max(B.common(pcb(L,WD,T,th,dx)).Volume for dx in np.arange(0,1.11,.1)); lo=max(B.common(pcb(L,WD,T,t,0)).Volume for t in np.arange(th,-.01,-.2)); o.append('%.1f deg: down %.4f slide %.4f USB end down %.4f'%(th,dn,sl,lo))
        print((L,WD,T),' | '.join(o))
    x=P['XIAO']; w=P['Wire_CEC'].fuse(P['Wire_GND']).common(box(-50,0,0,50,50,ZP+2.5))
    def mv(s_,th,dx,h=0): q=s_.copy(); q.rotate(V(XRE,0,ZP-XT),V(0,1,0),th); q.translate(V(-dx,0,.02+h)); return q
    for n,s_ in (('real parts',x),('wires on it',w)): print(n,'worst %.4f'%max([B.common(mv(s_,6,.9,h)).Volume for h in np.arange(0,9,.3)]+[B.common(mv(s_,6,dx)).Volume for dx in np.arange(0,.91,.1)]+[B.common(mv(s_,t,0)).Volume for t in np.arange(6,-.01,-.3)]))
    print('XIAO to breakout gap %.2f, antenna to breakout %.2f, antenna to outside of floor %.2f'%(P['XIAO'].distToShape(P['Breakout_PCB'])[0],ZB-(ZP-XT),ZP-XT-1.1))
    print('XIAO lifted 1 mm straight up hits the base:',P['Base'].common(P['XIAO'].translated(V(0,0,1))).Volume>0)
if part=='surf':
    print('--- overhangs steeper than 45 deg, off the bed')
    for n,f,up in(('Base',0,1),('Cover',H,-1)):
        for q in P[n].Faces:
            u,v_=q.ParameterRange[0::2]; N=q.normalAt((q.ParameterRange[0]+q.ParameterRange[1])/2,(q.ParameterRange[2]+q.ParameterRange[3])/2)
            if N.z*up<-.72 and abs(q.CenterOfMass.z-f)>1e-3 and not(n=='Cover' and near(q.CenterOfMass) and q.CenterOfMass.z>SEAT-1): print(n,'face z %.2f area %.1f at'%(q.CenterOfMass.z,q.Area),[round(t,1) for t in q.CenterOfMass])
    print('--- sharp corners left')
    for n in('Base','Cover'): print(n,[tuple(round(k,1) for k in q[0]) for q in convex(P[n]) if not(n=='Cover' and near(q[0]) and q[0].z>SEAT-1)])
if part=='fit':
    x=P['XIAO']; B=P['Base'].fuse(P['Cover'])
    for n,d in (('up',(0,0,1)),('down',(0,0,-1)),('out',(-1,0,0)),('in',(1,0,0)),('+y',(0,1,0)),('-y',(0,-1,0))):
        k=next((k for k in np.arange(.05,1.5,.05) if B.common(x.translated(V(*d)*float(k))).Volume>.002),None); print('XIAO play',n,k)
