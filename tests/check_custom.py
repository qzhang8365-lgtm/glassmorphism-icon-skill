"""Exercise new paths without registering any of the test objects."""
from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from custom import bounds
from render import build, component_svg, SHAPES, SPECIAL
from proof import generate
from rear import check_rear
from visual import examine
from outline import check_outline

def run():
    def check(test,msg):
        if not test:raise AssertionError(msg)
    def reject(p):
        try:build(p)
        except ValueError:return
        raise AssertionError(p)
    root=Path(__file__).resolve().parents[1]
    example=json.loads((root/'workflows/custom.md').read_text(encoding='utf-8').split('```json')[1].split('```')[0])
    original=set(SHAPES)|set(SPECIAL)
    check(bounds('M10 50Q50 10 90 50L90 90H10Z')==(10,30,80,60),'quadratic')
    check(bounds('M10 50C10 10 90 10 90 50L90 90H10Z')==(10,20,80,70),'cubic')
    check(bounds('M20 56A36 36 0 0 1 92 56A36 36 0 0 1 20 56Z')==(20,20,72,72),'arc')
    check(bounds('M16 56A20 40 90 0 1 96 56V80H16Z')==(16,36,80,44),'rotated arc')
    item=dict(name='custom-one',label='入口甲',shape='custom',front_path='M12 22H100V85Q56 105 12 85Z',
              offset=[6,-9],anchor=[56,56],safe_box=[44,40],glyph_path='M2 14L11 7L22 17',glyph_box=[2,7,20,10])
    for layer in ['front','rear','under','silhouette','glyph','all']:
        ET.fromstring(build(item,layer=layer))
    check(check_rear(item,True)['alternatives'],'stack alternatives')
    check(not check_rear(example,True).get('alternatives'),'protect semantic part')
    check(check_outline(example)['structure_64'][1]==[1,1],'handle opening')
    check(examine(item)['metrics']['front_gap']>6,'check real mask')
    crowded=dict(item,front_path='M10 10H102V102H10ZM51 40H61V80H51Z')
    check(examine(crowded)['status']=='需返工','hole is excluded from white mark')
    check(build(dict(item,palette='mint'),layer='front')==build(item,layer='front'),'geometry changed with palette')
    for d in ['','<path/>','M1 1L92 90','M2 2 75 95 M7 8Z','M0 0Q60 9 16Z','M5 5H120V42Z',
              'M10 50Q56 -90 102 50V80H10Z','M1 1A4 8 0 1 2 6 7L51 91Z','M0 0H1e999V59Z','M10 10h80v80Z']:
        reject(dict(item,front_path=d))
    for changes in [dict(offset=[0,0]),dict(rear_role='part'),dict(style='classic'),dict(anchor=[0,0]),
                    dict(safe_box=[11,400]),dict(back_path='M1 0H20Z'),dict(shape='wide')]:
        reject(dict(item,**changes))
    with TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        (tmp/'one.json').write_text(json.dumps(item),encoding='utf-8')
        subprocess.run([sys.executable,'-S',root/'scripts/render.py',tmp/'one.json',tmp/'one.svg'],check=True)
        entries=[example,item,dict(item,name='custom-two',label='入口乙',palette='mint')]
        report=generate(entries,tmp/'batch')
        check('同批构图重复' in report['custom-one']['visual']['issues'],'same icon with another label')
        saved=json.loads((tmp/'batch/params.json').read_text(encoding='utf-8'))
        check(saved==entries,'parameters lost')
        generate(saved,tmp/'zip',archive=True)
        with ZipFile(tmp/'zip/icons.zip') as z:
            check(len(z.namelist())==14,'unexpected package contents')
            for f in z.namelist():
                check(z.read(f)==(tmp/'batch'/f).read_bytes(),'round trip '+f)
            check(z.read('svg/custom-one.svg')==(tmp/'one.svg').read_bytes()==component_svg(build(item)).encode(),'SVG-only fallback')
    check((set(SHAPES)|set(SPECIAL))==original,'global registration')
    print('Custom outlines, isolated parts, cutouts, duplicates, validation and round trips passed')
