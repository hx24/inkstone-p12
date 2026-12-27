"""Inkstone P12 Mini M2, millimetres. build123d 0.10.0."""
from build123d import *
import struct, collections
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
W,L,H,S=26.6,54,9.8,4.6
BW,BL,BT=21.4,26.8,7.8 # pocket
MAX=(20.8,26.2,7.5) # provisional pack incl PCM, excludes leads
Y=-39
def box(w,l,x,y,a,b,r=0):
    if r: return Pos(x,y,a)*extrude(RectangleRounded(w,l,r),amount=b-a)
    return Pos(x,y,(a+b)/2)*Box(w,l,b-a)
def hole(x,y,a,b,r):
    return Pos(x,y,(a+b)/2)*Cylinder(r,b-a)
def tube(x,y,z,l,r):
    return Pos(x,y,z)*Rot(X=90)*Cylinder(r,l)
def check(name,a,b):
    intersection=a & b
    v=sum(s.volume for s in intersection.solids()) if intersection is not None else 0
    print(name,round(v,7),'mm3',flush=True)
    if v>1e-5: print([o.bounding_box() for o in intersection.solids()])
    assert v<1e-5
shell=box(W,L,0,-L/2,0,H,3.1)
shell=fillet(shell.edges().filter_by(Axis.Z,reverse=True),.55)
base=shell & box(40,70,0,-27,-1,S)
lid=shell & box(40,70,0,-27,S,H+1)
# USB tip -13.109; board back 3.2
dx,dy,dz=.70,-4.7786,3.45
pcb=Pos(dx,dy,dz)*Rot(Z=180)*Rot(X=90)*import_step('../ref/XIAO-nRF52840 v15.step')
print('Board solids',len(pcb.solids()))
px=dx-1.80416
for cut in [box(BW,BL,0,Y,(H-BT)/2,(H+BT)/2,.75),box(21.55,18.38,px,-10.89,3.2,8.38,.38),
            box(6,9.65,-13,-10.8986,3.12,8.04),
            box(9.3,4.42,-3,-22.7,3.6,7.56),
            box(7.1,5,-3,-22.7,1.1,6),
            box(3.0,6,2.4,-23.8,1.1,3.2),
            box(10,9,-.95,-18.4,1.5,3.45),
            box(4,4,-3,-25,1.3,3.35)]:
    base-=cut
    lid-=cut
# Carry the lower end wall on the back so hooks can slide with pack fitted.
wall=lid & box(22.1,4,0,-54,S,8.32)
base+=wall
lid-=box(22.55,5.1,0,-54,4,8.8)
lid-=box(21.4,26.98,0,-38.91,S,8.8,.35)
lid-=box(9.3,1.7,-3,-25.05,S,7.45)
# Clearance for USB shoulder while lid is offset during assembly.
lid-=box(5,2.0,-12.7,-15.65,S,6.02)
# PDM seal land plus elbow to top edge
mx,my=dx+7.125,dy-.57
lid+=box(3.15,4.05,mx,dy-1.52,6.14,8.55)
lid-=hole(mx,my,5.9,7.7,.86)
lid-=tube(mx,-2.55,7.48,6.2,1)
lid-=box(5,1,mx,0,6.25,8.71)
lid-=box(3.4,7,-8.7,-2.9,6.79,8.14)
lid-=hole(dx-10.41,dy-11.83,4,11,.65)
for yy in [-2.55,-19.2]:
    lid+=box(4,1.05,-1 if yy>-10 else .9,yy,4.86,8.55)
lid-=box(6.2,2.45,-3,-22.7,7,11,.5)
lid-=box(9.8,3.75,-3,-22.7,8.58,11,1.2)

# Slide the T-foot down from y=0. Two fingers on the lid block withdrawal.
base-=box(10.5,5.55,0,-1.775,.8,2.70)
for x in [-3.96,3.96]:
    base-=box(2.15,1.86,x,-.59,1.55,5)
    lid+=box(1.6,1.12,x,-.78,1.22,4.9)
# Twin L tongues in the solid side margins, inserted before closing lid.
for x in [-11.96,11.96]:
    base-=box(1.65,6.0,x,-47.40,1.78,5)
    base-=box(1.65,2.0,x,-51.0,1.78,3.51)
    lid+=box(1.15,3.35,x,-48.30,2.2,5)
    lid+=box(1.15,1.52,x,-50.30,2.2,3.19)
# Locator on left side of switch
base-=hole(-10.3,-22.6,2.7,5,1.13)
lid+=hole(-10.3,-22.6,3.28,5,.88)
# One M1.6 x 6, no insert
x,y=11.34,-5.1
base-=hole(x,y,-1,5,.93)
base-=hole(x,y,-1,1.3,1.55)
lid-=hole(x,y,4,8.4,.68)
screw=hole(x,y,.1,1.3,1.45)+hole(x,y,1.3,7.3,.8)

def spring(d):
    # Closed profile in YZ. Constant T foot, three arm thicknesses.
    def p(y,z): return Vector(-2.8,y,z)
    a=p(-4.25,2.4)
    b=p(.35,2.4)
    c=p(.35,-2.4)
    root=Edge.make_three_point_arc(b,p(2.75,0),c)
    path=[c,p(-4,-1.05-d),p(-26,-d),p(-29,-d-.85),
          p(-29,-.85),p(-26,0),p(-4,-1.05),p(.35,-1.05)]
    edges=[Edge.make_line(a,b),root]
    edges.extend(Edge.make_line(i,j) for i,j in zip(path,path[1:]))
    end=p(.35,1.05)
    edges+=[Edge.make_three_point_arc(path[-1],p(1.4,0),end),
            Edge.make_line(end,p(-4.25,1.05)),Edge.make_line(p(-4.25,1.05),a)]
    arm=extrude(Face(Wire(edges)),amount=5.6,dir=(1,0,0))
    arm=fillet([e for e in arm.edges() if e.center().Y < -28.95],.40)
    return arm+box(10,2.45,0,-3.025,1.05,2.4,.35)
clips={f'Arm{round(d*10)}':spring(d) for d in (1.2,1.4,1.6)}
# sliding switch at full travel, pins cropped
sw=box(8.8,3.9,-3,-22.7,3.6,7.3)+box(5.2,1.8,-3,-22.7,7.3,9.3)
for x in [-5.5,-3,-.5]: sw+=box(.65,.45,x,-22.7,1.6,3.61)
w,l,t=MAX
cell=box(w,l,0,Y,(H-t)/2,(H+t)/2)
for name,obj in [('Back',base),('Body',lid),*clips.items()]:
    print(name,obj.volume,len(obj.solids()),flush=True)
    assert obj.is_valid and len(obj.solids())==1
    export_step(obj,name+'.step')
    export_stl(obj,name+'.stl',tolerance=.025,angular_tolerance=.24)
    buf=Path(name+".stl").read_bytes()
    edges=collections.Counter()
    for rec in struct.iter_unpack("<12fH",buf[84:]):
        a,b,c=rec[3:6],rec[6:9],rec[9:12]
        edges.update([(a,b),(b,c),(c,a)])
    assert all(a!=b and n==edges[b,a]==1 for (a,b),n in edges.items())

    if name in clips:
        check(name+' vs back',obj,base)
        check(name+' vs lid',obj,lid)
        check(name+' vs board',obj,pcb)
    else:
        for k,b in [('PCB',pcb),('pack',cell),('switch',sw)]:
            check(name+' vs '+k,obj,b)
check('screw vs PCB',screw,pcb)
check('screw vs back',screw,base)
check('pack drop',base,box(w,l,0,Y,(H-t)/2,16))
check('shells',base,lid)
check('foot sweep',box(10,6,0,-1.25,1.05,2.4),base)
# Tilt around the bottom outer seam before dropping the twin hooks.
pivot=Axis((0,-54,S),(1,0,0))
for deg,slide,lift in [(4,1.17,2.6),(4,1.17,1),(4,1.17,0),(4,.6,0),(4,0,0),(3,0,0),(2,0,0),(1,0,0),(.5,0,0)]:
    moving=Pos(0,slide,lift)*lid.rotate(pivot,deg)
    for key,obj in [("board",pcb),("back",base),('switch',sw),('arm',clips['Arm14']),('pack',cell)]:
        check(f'{key} {deg}/{slide}/{lift}',moving,obj)

# Reference only. The thread deliberately cuts into the plastic pilot.
components=[('Back',base),('Body',lid),('Arm14',clips['Arm14']),
            ('XIAO',pcb),('702025 envelope',cell),('Switch travel',sw),('M1.6',screw)]
for label,item in components:
    item.label=label
export_step(Compound(children=[item for _,item in components]),'Assembly.step')
print('PASS')
