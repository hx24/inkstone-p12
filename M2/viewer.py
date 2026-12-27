"""Rebuild M2/P12-Mini-M2.html from the latest M2 STL meshes (no-switch 50 mm compact)."""
import base64
import json
import os
import re
import struct
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)


def encode_stl(stl_path: Path, scale: int = 500) -> str:
    buf = stl_path.read_bytes()
    verts = []
    vmap = {}
    indices = []
    for rec in struct.iter_unpack('<12fH', buf[84:]):
        for off in (3, 6, 9):
            key = (
                int(round(rec[off] * scale)),
                int(round(rec[off + 1] * scale)),
                int(round(rec[off + 2] * scale)),
            )
            idx = vmap.get(key)
            if idx is None:
                idx = len(verts)
                vmap[key] = idx
                verts.append(key)
            indices.append(idx)
    assert len(verts) < 65536, f'{stl_path.name} has too many vertices: {len(verts)}'
    out = bytearray()
    out += struct.pack('<H', len(verts))
    for x, y, z in verts:
        out += struct.pack('<hhh', x, y, z)
    for idx in indices:
        out += struct.pack('<H', idx)
    return base64.b64encode(out).decode('ascii')


html_path = Path('P12-Mini-M2.html')
html = html_path.read_text(encoding='utf-8')

m = re.search(r'const data=(\{.*?\}),T=THREE', html)
assert m is not None, 'Could not locate embedded mesh data in P12-Mini-M2.html'
data = json.loads(m.group(1))

for name in ('Arm12', 'Arm14', 'Arm16', 'Back', 'Body'):
    data[name] = encode_stl(Path(f'{name}.stl'))

html = html[:m.start(1)] + json.dumps(data, separators=(',', ':')) + html[m.end(1):]

# Update dimensions, copy, battery position, remove switch group, and shift screw group index 6 -> 5
replacements = [
    (
        '机身 <strong>54 × 26.6 × 9.8 mm</strong>',
        '机身 <strong>50 × 26.6 × 9.8 mm</strong>',
    ),
    (
        '电池、开关和螺丝为简化示意，未展示线束。',
        '电池和螺丝为简化示意，未展示线束。',
    ),
    (
        'root.position.set(0,26,-4.3);',
        'root.position.set(0,24,-4.3);',
    ),
    (
        "const info=[['T 形尼龙背夹','从顶边滑入背壳，由贴身壳上的两根限位柱锁住。夹臂宽 5.6 mm。'],['背夹壳','上端容纳主板，下端是电池仓。底部两侧的插槽与贴身壳配合。'],['贴身壳','顶部声道对准主板麦克风。中部凹槽供拨动开关使用。'],['XIAO nRF52840 Sense','主板由 84 个实体转换，带 USB-C 接口、PDM 麦克风和蓝牙天线。'],['702025 电池','标称 7 × 20 × 25 mm。显示含保护板的假定包络，实际尺寸需测量。'],['滑动开关','SS12D00G2 横向安装，串联在电池正极。'],['锁紧螺丝','M1.6 × 6 mm，配合底部双插舌固定两片外壳。']];",
        "const info=[['T 形尼龙背夹','从顶边滑入背壳，由贴身壳上的两根限位柱锁住。夹臂宽 5.6 mm。'],['背夹壳','上端容纳主板，下端是电池仓，中间隔墙预留开放式过线槽。底部两侧的插槽与贴身壳配合。'],['贴身壳','顶部声道对准主板麦克风。本版已取消物理开关，贴身面平整无开槽。'],['XIAO nRF52840 Sense','主板由 84 个实体转换，带 USB-C 接口、PDM 麦克风、蓝牙天线和板载 Reset 键。'],['702025 电池','标称 7 × 20 × 25 mm，两焊点直连主板 BAT+/BAT−。显示含保护板的假定包络，实际尺寸需测量。'],['锁紧螺丝','M1.6 × 6 mm，配合底部双插舌与左侧限位舌固定两片外壳。']];",
    ),
    (
        'block(4,20.8,26.2,7.5,0,-39,4.9,steel);block(4,20.82,2.8,7.52,0,-27.3,4.9,mat(0xeba432));',
        'block(4,20.8,26.2,7.5,0,-35,4.9,steel);block(4,20.82,2.8,7.52,0,-23.3,4.9,mat(0xeba432));',
    ),
    (
        'block(5,8.8,3.9,3.7,-3,-22.7,5.45,steel);block(5,2,1.8,2,-3,-22.7,8.3,dark);for(let x of [-5.5,-3,-.5])block(5,.65,.45,2,x,-22.7,2.6,gold);\n',
        '',
    ),
    (
        'mesh(6,new T.CylinderGeometry',
        'mesh(5,new T.CylinderGeometry',
    ),
    (
        'block(6,v?1.7:.32',
        'block(5,v?1.7:.32',
    ),
    (
        "$('dim').textContent='56.75 × 26.6 × '+['12.2','12.25','12.45'][k]+' mm';",
        "$('dim').textContent='52.75 × 26.6 × '+['12.2','12.25','12.45'][k]+' mm';",
    ),
    (
        'groups.forEach((g,i)=>{g.visible=mode!==2||![2,6].includes(i);g.position.z=t*[-42,-20,31,2,2,2,-41][i]});',
        'groups.forEach((g,i)=>{g.visible=mode!==2||![2,5].includes(i);g.position.z=t*[-42,-20,31,2,2,-41][i]});',
    ),
]

for old, new in replacements:
    if old in html:
        html = html.replace(old, new, 1)

# Sanity assertions so future runs catch stale metadata immediately
assert '50 × 26.6 × 9.8 mm' in html
assert '52.75 × 26.6 × ' in html
assert 'SS12D00G2' not in html
assert '滑动开关' not in html
assert '![2,5].includes(i)' in html

html_path.write_text(html, encoding='utf-8')
print('Updated P12-Mini-M2.html successfully:', len(html), 'bytes')
