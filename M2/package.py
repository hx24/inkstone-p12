"""Bundle only the checked M2 parts. Run from a complete repository."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

here = Path(__file__).resolve().parent
docs = here.parent / 'docs'
if (here / 'audit.txt').read_text().strip().splitlines()[-1] != 'PASS':
    raise SystemExit('Run build.py and inspect audit.txt first')
parts = [name + ext for name in ('Back', 'Body', 'Arm12', 'Arm14', 'Arm16')
         for ext in ('.step', '.stl')]
guide = (here / 'README.md').read_text(encoding='utf-8')
guide = guide.replace('[项目首页](../README.md)', '离线打印包').replace('../docs/', 'docs/')
guide = guide.replace('[下载打印包](P12-Mini-M2.zip) · [装配参考模型（压缩 STEP）](Assembly.zip)',
                      '[装配参考模型](https://github.com/hx24/inkstone-p12/blob/main/M2/Assembly.zip)')
with ZipFile(here / 'P12-Mini-M2.zip', 'w', ZIP_DEFLATED) as z:
    z.writestr('README.md', guide)
    for name in parts + ['Preview.png', 'audit.txt']:
        z.write(here / name, name)
    for name in ['Guide-P12.md', 'Firmware-VAD.md', 'Test-log.md']:
        md = (docs / name).read_text(encoding='utf-8').replace('../M2/README.md', '../README.md')
        z.writestr('docs/' + name, md)
if (here / 'Assembly.step').exists():
    with ZipFile(here / 'Assembly.zip', 'w', ZIP_DEFLATED) as z:
        z.write(here / 'Assembly.step', 'Assembly.step')
