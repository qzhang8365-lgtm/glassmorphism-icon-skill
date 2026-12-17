#!/usr/bin/env python3
"""Check the packaged SVG baselines. --full renders the entire flat matrix to PNG."""
import argparse
import hashlib
import json
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from make import ASSETS, RECIPES, CATALOG, select
from render import SHAPES, GLYPHS, PALETTES, build

def require(condition, label):
    if not condition: raise ValueError(label)

def check_shape(shape):
    from proof import bitmap, ImageFilter, ImageChops, Image
    errors=[]
    sheet = Image.new('RGB',(len(GLYPHS)*36+36,36),'white')
    total=0
    for i,glyph in enumerate([*GLYPHS,'dot']):
        p={'shape':shape,'glyph':glyph,'palette':'blue'}
        def mask(layer): return bitmap(build(p,layer=layer),112).getchannel('A')
        mark=mask('glyph')
        front=mask('front').filter(ImageFilter.MinFilter(9))
        if not mark.getbbox() or ImageChops.subtract(mark,front).getextrema()[1]>128:
            errors.append([shape,glyph,'clearance'])
        fingerprints=set()
        for palette in PALETTES:
            p['palette']=palette
            svg=build(p)
            ET.fromstring(svg)
            for n in (28,112):
                im=bitmap(svg,n)
                box=im.getchannel('A').point(lambda a:255 if a>40 else 0).getbbox()
                if im.size!=(n,n) or not box or min(box[0],box[1],n-box[2],n-box[3])<=0:
                    errors.append([shape,glyph,palette,n,'empty, clipped or incorrect size'])
                if n==28:
                    fingerprints.add(im.tobytes())
                    if palette=='blue': sheet.paste(im,(i*36+4,4),im)
                total+=1
        if len(fingerprints)!=len(PALETTES): errors.append([shape,glyph,'palette collision'])
    return total,errors,sheet

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full',type=Path,metavar='FOLDER')
    parser.add_argument('--jobs',type=int,default=2,choices=(1,2,3,4))
    args=parser.parse_args()
    hashes=json.loads((ASSETS/'svg-sha256.json').read_text())
    require(len(hashes)==len(CATALOG),'recipe count')
    require({p['shape'] for p in RECIPES}==set(SHAPES),'shape coverage')
    require({p['glyph'] for p in RECIPES}==set(GLYPHS)|{'dot'},'glyph coverage')
    for p in CATALOG:
        svg=build(p)
        ET.fromstring(svg)
        require(select([p['name']])==select([p['label']])==[p],p['name'])
        require(hashes[p['name']]==hashlib.sha256(svg.encode()).hexdigest(),p['name']+' differs from baseline')
    letters=json.loads((ASSETS/'ai-sha256.json').read_text())
    for shape in SHAPES:
        svg=build({'shape':shape,'glyph':'ai'})
        require(hashlib.sha256(svg.encode()).hexdigest()==letters[shape],shape+' AI differs from baseline')
    print(len(CATALOG),'recipes and',len(SHAPES),'AI baselines match',flush=True)
    from gallery import KEYS, FOLDER, reference
    from render import SPECIAL
    require(len(set(KEYS))==len(KEYS) and set(KEYS)=={f.stem for f in FOLDER.glob('*.svg')},'reference index')
    require(set(SPECIAL)<={p['shape'] for p in CATALOG},'special silhouettes')
    for key in KEYS:
        p,raw=reference(key)
        require(build(p).encode()==raw,key+' SVG reference differs')
        ET.fromstring(raw)
    print(len(KEYS),'reference SVGs match',flush=True)
    if not args.full:
        print('SVG 自检完成。PNG 和校样环境请另运行 python3 scripts/doctor.py')
        return
    from doctor import require_png
    require_png()
    from PIL import Image, ImageDraw
    args.full.mkdir(exist_ok=True,parents=True)
    grid=Image.new('RGB',(132+36*(len(GLYPHS)+1),36*(1+len(SHAPES))),'white')
    draw=ImageDraw.Draw(grid)
    for i,g in enumerate([*GLYPHS,'dot']): draw.text((140+36*i,12),str(i+1),fill='#303C52')
    errors=[]
    total=0
    with ProcessPoolExecutor(max_workers=args.jobs) as executor:
        for row,(n,issues,sheet) in enumerate(executor.map(check_shape,SHAPES),1):
            draw.text((8,row*36+10),list(SHAPES)[row-1],fill='#303C52')
            grid.paste(sheet,(132,row*36))
            errors.extend(issues)
            total+=n
            print(row, list(SHAPES)[row-1], n, len(issues),flush=True)
    grid.save(args.full/'matrix.png')
    result={'recipes':len(CATALOG),'shapes':list(SHAPES),'columns':[*GLYPHS,'dot'],
            'palettes':list(PALETTES),'sizes':[28,112],'png_count':total,
            'errors':errors, 'scope':'SVG parse, size, canvas, distinct palettes, 112px foreground clearance. Not a semantic or accessibility test.'}
    (args.full/'matrix.json').write_text(json.dumps(result,indent=2))
    require(not errors,str(errors[:8]))
if __name__=='__main__': main()
