"""Bundle only the checked M3 parts. Run from a complete repository."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZIP_DEFLATED

here = Path(__file__).resolve().parent
docs = here.parent / 'docs'
if (here / 'audit.txt').read_text().strip().splitlines()[-1] != 'PASS':
    raise SystemExit('Run build.py and inspect audit.txt first')
parts = [name + ext for name in ('Back', 'Body', 'Arm12', 'Arm14', 'Arm16')
         for ext in ('.step', '.stl')]
for group, inputs in [
    (parts + ['Assembly.step', 'audit.txt'], ['build.py', '../ref/XIAO-nRF52840 v15.step']),
    (['Preview.png'], ['preview.py'] + parts[1::2]),
    (['P12-Mini-M3.html'], ['viewer.py','template.html','vendor/three.min.js'] + parts[1::2]),
]:
    if min((here / x).stat().st_mtime for x in group) < max((here / x).stat().st_mtime for x in inputs):
        raise SystemExit('Rebuild stale outputs before packaging: ' + group[0])
guide = (here / 'README.md').read_text(encoding='utf-8')
guide = guide.replace('[项目首页](../README.md)', '离线打印包').replace('../docs/', 'docs/')
guide = guide.replace('[下载打印包](P12-Mini-M3.zip) · [装配参考模型（压缩 STEP）](Assembly.zip)',
                      '[装配参考模型](https://github.com/hx24/inkstone-p12/blob/main/M3/Assembly.zip)')
with ZipFile(here / 'P12-Mini-M3.zip', 'w', ZIP_DEFLATED) as z:
    z.writestr('README.md', guide)
    for name in parts + ['Preview.png', 'audit.txt']:
        z.write(here / name, name)
    for name in ['Guide-P12.md', 'Firmware-VAD.md', 'Test-log.md']:
        md = (docs / name).read_text(encoding='utf-8').replace('../M3/README.md', '../README.md')
        z.writestr('docs/' + name, md)
    z.writestr('SHA256SUMS', ''.join(sha256(z.read(n)).hexdigest() + '  ' + n + '\n' for n in z.namelist()))
if (here / 'Assembly.step').exists():
    with ZipFile(here / 'Assembly.zip', 'w', ZIP_DEFLATED) as z:
        z.write(here / 'Assembly.step', 'Assembly.step')
