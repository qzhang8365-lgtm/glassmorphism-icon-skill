"""View selected packaged reference SVGs and copy their editable parameters."""
import argparse
import json
from pathlib import Path
from make import ASSETS, select

FOLDER = ASSETS.parent/'references'/'svg'
KEYS = """service-smile meeting-room desk-management chat-archive
research video stock-oracle margin-connect
layers wallet settings union-home
efficiency accounts travel wealth
dynamic-code test-assurance remote-access assistant
ai-cloud DevOps FineBI ITSM
account assetCustody platformApplication study-blue""".split()

def reference(key):
    if key not in KEYS:
        raise ValueError('Unknown reference '+key)
    p = select([key])[0]
    return p, (FOLDER/(key+'.svg')).read_bytes()

def replace_mark(p,glyph):
    from render import SPECIAL
    if p['shape'] not in SPECIAL:
        raise ValueError('--glyph needs a special silhouette')
    if p.get('glyph')==glyph:
        return p.copy()
    q={k:v for k,v in p.items() if not k.startswith('glyph')}
    if glyph=='line' and p['shape']=='roomdoor':
        q.update(glyph_x=14,glyph_y=6,glyph_scale=66)
    return dict(q,glyph=glyph,name=p['name']+'-'+glyph)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ids', nargs='*', help='Reference IDs, default all')
    parser.add_argument('--out', type=Path, required=True)
    from render import GLYPHS
    parser.add_argument('--glyph', choices=[*GLYPHS,'dot'], help='换标记并生成专用轮廓的校样')
    args = parser.parse_args()
    from doctor import require_png
    require_png()
    from PIL import Image, ImageDraw
    from proof import bitmap, on, BACKS
    keys = list(dict.fromkeys(args.ids or KEYS))
    if set(keys)-set(KEYS):
        parser.error('Use IDs from references/gallery.md')
    if args.glyph:
        from proof import generate
        from render import SPECIAL
        selected=[reference(k)[0] for k in keys]
        if args.ids and any(p['shape'] not in SPECIAL for p in selected):
            parser.error('--glyph 仅用于八个专用轮廓，省略 ID 可检查全部八种')
        variants=[replace_mark(p,args.glyph) for p in selected if p['shape'] in SPECIAL]
        generate(variants,args.out,review_only=True)
        return
    cols = min(4,len(keys))
    board = Image.new('RGB',(cols*232,((len(keys)+cols-1)//cols)*192),'#eef3f9')
    draw = ImageDraw.Draw(board)
    params=[]
    for i,key in enumerate(keys):
        p,raw = reference(key)
        params.append(p)
        x,y = (i%cols)*232,(i//cols)*192
        draw.rectangle((x+3,y+3,x+228,y+188),fill='white')
        draw.text((x+14,y+162),key,fill='#182b48')
        svg=raw.decode('utf-8')
        board.paste(on(bitmap(svg,128),BACKS[0]),(x+9,y+17))
        small=bitmap(svg,64)
        board.paste(on(small,BACKS[0]),(x+152,y+10))
        draw.rectangle((x+146,y+78,x+221,y+153),fill=BACKS[1])
        board.paste(on(small,BACKS[1]),(x+152,y+84))
    args.out.mkdir(parents=True,exist_ok=True)
    board.save(args.out/'references.png')
    (args.out/'references.json').write_text(json.dumps(params,ensure_ascii=False,indent=2),encoding='utf-8')
    print(len(keys),'references',args.out)

if __name__=='__main__': main()
