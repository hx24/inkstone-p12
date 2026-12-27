"""Render a fresh offline viewer from audited meshes. No prior HTML needed."""
import base64
import json
import os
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



cache = Path('.cache')
keys = ['Back','Body','Arm12','Arm14','Arm16']
data = {key: encode_stl(Path(key+'.stl')) for key in keys}
for key in [str(i) for i in range(84)] + ['Battery','Screw','LeadA','LeadB']:
    data[key] = encode_stl(cache / (key+'.stl'))
source = Path('template.html').read_text(encoding='utf-8')
assert source.count('/*THREE*/') == source.count('/*MODEL*/') == 1
html = source.replace('/*THREE*/', Path('vendor/three.min.js').read_text(encoding='utf-8'))
html = html.replace('/*MODEL*/',json.dumps(data,separators=(',',':')))
Path('P12-Mini-M3.html').write_text(html,encoding='utf-8')
print(len(data),'meshes')
