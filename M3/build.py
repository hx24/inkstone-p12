"""Inkstone P12 Mini M3 (no-switch compact), millimetres. build123d 0.10.0."""
from build123d import *
import struct, collections, json
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
W,L,H,S=26.6,50,9.8,4.6
BW,BL,BT=21.4,26.8,7.8 # pocket
MAX=(20.8,26.2,7.5) # provisional pack incl PCM, excludes leads
Y=-L+15
assert __debug__, "Run without -O"
if not __debug__: raise RuntimeError("Geometry checks require assertions")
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
assert len(pcb.solids())==84
px=dx-1.80416
for cut in [box(BW,BL,0,Y,(H-BT)/2,(H+BT)/2,.75),
            box(21.55,18.38,px,-10.89,3.2,8.38,.38),
            box(6,9.65,-13,-10.8986,3.12,8.04),
            box(10,9,-.95,-18.4,1.5,3.45)]:
    base-=cut
    lid-=cut
# Open-top wire drop notch across the partition on Back for easy lead routing
base-=box(8,2.2,-.95,-20.84,1.5,S+.05)
# Continue relief on lid for the lead exit and bend above the seam.
lid-=box(8,2.35,-.95,-20.89,S-.1,6.18,.4)
# Carry the lower end wall on the back so hooks can slide with pack fitted.
wall=lid & box(22.1,4,0,-L,S,8.32)
base+=wall
lid-=box(22.55,5.1,0,-L,4,8.8)
lid-=box(21.4,26.98,0,Y+0.09,S,8.8,.35)
# Clearance for USB shoulder while lid is offset during assembly.
lid-=box(5,2.0,-12.7,-15.65,S,6.02)
# PDM seal land plus elbow to top edge
mx,my=dx+7.125,dy-.57
lid+=box(3.15,4.05,mx,dy-1.52,6.14,8.55)
lid-=hole(mx,my,5.9,7.7,.86)
lid-=tube(mx,-2.55,7.48,6.2,1)
lid-=box(5,1,mx,0,6.25,8.71)
lid-=box(3.4,7,-8.7,-2.9,6.79,8.14)
# Short guide prevents the probe wandering towards the PCB.
rx,ry=dx-10.41,dy-11.83
lid+=hole(rx,ry,6.82,8.65,1.46)-box(4,2,rx,-14.53,6,9)
lid-=hole(rx,ry,4,11,.65)
for yy in [-2.55,-19.2]:
    lid+=box(4,1.05,-1 if yy>-10 else .9,yy,4.86,8.55)

# Slide the T-foot down from y=0. Two fingers on the lid block withdrawal.
base-=box(10.5,5.55,0,-1.775,.8,2.70)
for x in [-3.96,3.96]:
    base-=box(2.15,1.86,x,-.59,1.55,5)
    lid+=box(1.6,1.12,x,-.78,1.22,4.9)
# Twin L tongues in the solid side margins, inserted before closing lid.
for x in [-11.96,11.96]:
    base-=box(1.55,6.0,x,-L+8.00,1.78,5)
    base-=box(1.55,2.0,x,-L+4.40,1.78,3.68)
    lid+=box(1.12,3.35,x,-L+7.10,2.2,5)
    lid+=box(1.12,1.52,x,-L+5.10,2.2,3.19)
# Locator tab in the left solid side margin
base-=box(1.55,3.4,-11.96,-23.0,2.7,5)
lid+=box(1.12,2.0,-11.96,-23.0,3.28,5)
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
w,l,t=MAX
cell=box(w,l,0,Y,(H-t)/2,(H+t)/2)
# Two insulated leads. Positions are a fit fixture, not a polarity diagram.
paths=[]
leads=[]
for x in (-3.32,-1.42):
    path=[(x,-21.90,4.9),(x,-21.36,4.55),(x,-20.77,3.22),
          (x,-20.10,2.52),(x,-15.34,2.52)]
    paths.append(path)
    wire=hole(x,-15.34,2.12,3.16,.55)
    for a,b in zip(path,path[1:]):
        edge=Edge.make_line(a,b)
        rod=Solid.make_cylinder(.42,edge.length,Plane(origin=a,z_dir=edge.tangent_at(0)))
        wire=wire.fuse(rod,Pos(*b)*Sphere(.42))
    leads.append(wire)
check('lead clearance',*leads)
wires=Compound(children=leads)
for key,item in [('Back',base),('Body',lid),('XIAO',pcb)]:
    check('wires vs '+key,wires,item)
check('reset probe',lid,hole(rx,ry,5.22,11,.45))
check('sound bore',lid,tube(mx,-2.52,7.48,5.7,.85))
check('status window',lid,box(3.1,4,-8.7,-1.8,6.9,8.0))
for k,arm in clips.items():
    bounds=Compound(children=[base,lid,arm]).bounding_box().size
    print(k,'W L H',*[round(i,3) for i in bounds])
    assert abs(bounds.Y-52.75)<.01 and abs(bounds.X-W)<.01
for name,obj in [('Back' ,base),('Body',lid),*clips.items()]:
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
        for k,b in [('PCB',pcb),('pack',cell)]:
            check(name+' vs '+k,obj,b)
check('screw vs PCB',screw,pcb)
check('screw vs back',screw,base)
check('pack drop',base,box(w,l,0,Y,(H-t)/2,16))
check('shells',base,lid)
check('foot sweep',box(10,6,0,-1.25,1.05,2.4),base)
# Tilt around the bottom outer seam before dropping the twin hooks.
pivot=Axis((0,-L,S),(1,0,0))
for deg,slide,lift in [(4,1.17,2.6),(4,1.17,1),(4,1.17,0),(4,.6,0),(4,0,0),(3,0,0),(2,0,0),(1,0,0),(.5,0,0)]:
    moving=Pos(0,slide,lift)*lid.rotate(pivot,deg)
    for key,obj in [("board",pcb),("back",base),('arm',clips['Arm14']),('pack',cell),('leads',wires)]:
        check(f'{key} {deg}/{slide}/{lift}',moving,obj)

# Reference only. The thread deliberately cuts into the plastic pilot.
components=[('Back',base),('Body',lid),('Arm14',clips['Arm14']),
            ('XIAO',pcb),('702025 envelope',cell),('M1.6',screw),('Lead envelopes',wires)]
for label,item in components:
    item.label=label
export_step(Compound(children=[item for _,item in components]),'Assembly.step')
# Export actual solids for the standalone viewer, including hidden parts.
cache=Path('.cache')
cache.mkdir(exist_ok=True)
for i,solid in enumerate(pcb.solids()):
    export_stl(solid,str(cache/f'{i}.stl'),tolerance=.045,angular_tolerance=.38)
for label,part in [('Battery',cell),('Screw',screw),('LeadA',leads[0]),('LeadB',leads[1])]:
    export_stl(part,str(cache/f'{label}.stl'),tolerance=.025,angular_tolerance=.24)
print('PASS')
