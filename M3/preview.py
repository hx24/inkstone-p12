import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
from PIL import Image,ImageDraw,ImageFont
import struct
im=Image.new('RGB',(2400,1720),'#eff3f4')
d=ImageDraw.Draw(im)
def title(x,y,t,n=42,c='#13334a'):
 d.text((x,y),t,font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',n),anchor='mm',fill=c)
title(1200,85,'Inkstone P12 Mini   /   M3     ·     702025     330 mAh',70)
title(1200,186,'50 × 26.6 × 9.8 mm     |     无开关紧凑版     |     机身不含背夹',42,'#137568')
for x,name,v,t in [(430,'Back',1,'背夹壳内侧'),(1200,'Body',-1,'贴身壳内侧（左右翻转）'),(1970,'Back',-1,'背夹 · 1.4 mm')]:
 data=list(struct.iter_unpack('<12fH',open(name+'.stl','rb').read()[84:]))
 if x==1970:data+=list(struct.iter_unpack("<12fH",open("Arm14.stl","rb").read()[84:]))
 for r in sorted(data,key=lambda a:v*(a[5]+a[8]+a[11])):
    if r[2]*v<=0:continue
    p=[(x+v*r[i]*22,320-r[i+1]*22) for i in (3,6,9)]
    h=sum(r[i] for i in (5,8,11))/3
    b=int(57+11*(h if v==1 else 10-h)+20*r[1]-23*r[0]*v)
    col=(b-32,b+6,b+18)
    if x==1970 and h<-.01: col=(22,64,78)
    d.polygon(p,fill=col,outline=col)
 title(x,1570,t,44)
im.resize((1200,860),Image.Resampling.LANCZOS).save('Preview.png')
