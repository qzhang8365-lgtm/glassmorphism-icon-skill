#!/usr/bin/env python3
"""Render a manifest (one object or a list) into SVGs, PNGs and proof sheets."""
import argparse
import io
import json
import re
from pathlib import Path
from tempfile import mkdtemp
from delivery import DEFAULT_SIZES, options, check_dest, export
if __name__=='__main__':
    from doctor import require_png
    require_png()
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from render import build, raster
from visual import examine
from rear import check_rear
from outline import check_outline, outline_hint
from review import report_page

BACKS = ('#ffffff','#101B32')
def bitmap(svg, size):
    return Image.open(io.BytesIO(raster(svg,size))).convert('RGBA')

def on(im,bg):
    base=Image.new('RGBA', im.size,bg)
    return Image.alpha_composite(base,im).convert('RGB')

def pixels(im):
    return im.get_flattened_data() if hasattr(im,'get_flattened_data') else im.getdata()

def luminance(rgb):
    def channel(v):
        x=v/255
        return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    return sum(c*channel(v) for c,v in zip((.2126,.7152,.0722),rgb))

def inspect(p,im):
    flags=[]
    box=im.getchannel('A').point(lambda a:255 if a>40 else 0).getbbox()
    if not box or min(box[0],box[1],112-box[2],112-box[3])<=0: flags.append('canvas_edge')
    info={'flags':flags,'bounds_112':box}
    if p.get('style')=='classic' or not (p.get('glyph') or p.get('glyph_path') or p.get('wordmark')): return info
    def image(layer): return bitmap(build(p,layer=layer),112)
    front=image('front').getchannel('A')
    mark=image('glyph').getchannel('A')
    under=image('under')
    if not mark.getbbox():
        flags.append('empty_glyph')
        return info
    interior=front.filter(ImageFilter.MinFilter(9))
    if ImageChops.subtract(mark,interior).getextrema()[1]>128: flags.append('edge_clearance')
    info['white_share_pct']=round(100*sum(pixels(mark))/max(sum(pixels(front)),1),1)
    for bg in BACKS:
        plate=on(under,bg)
        ratios=sorted(1.05/(.05+luminance(rgb)) for rgb,a in zip(pixels(plate),pixels(mark)) if a>=230)
        if ratios:
            info[bg]={'contrast_p10':round(ratios[len(ratios)//10],2),
                      'contrast_median':round(ratios[len(ratios)//2],2)}
            if ratios[len(ratios)//10]<2: flags.append('pale_'+bg)
        elif 'thin_glyph' not in flags: flags.append('thin_glyph')
    return info

def check_duplicates(entries,report):
    # Compare geometry independently of palette. Different paths can still look alike.
    groups={}
    for p in entries:
        if p.get('style','flat')!='flat':continue
        key=tuple(build(p,layer=k) for k in ('front','rear','glyph'))
        groups.setdefault(key,[]).append(p)
    for rows in groups.values():
        if len({str(p.get('label') or p['name']) for p in rows})<2:continue
        for p in rows:
            check=report[p['name']]['visual']
            peers=[q['name'] for q in rows if q is not p]
            if check['status']!='需返工':check['status']='需复核'
            check['issues'].append('同批构图重复')
            check['action']='与 '+', '.join(peers)+' 的轮廓和标记一致。若须区分业务，按 workflows/custom.md 补画对照。 '+check['action']

def generate(params,dest,sizes=DEFAULT_SIZES,archive=False,compare_rear=False,review_only=False):
    check_dest(dest)
    entries=params if isinstance(params,list) else [params]
    if not entries or not sizes or not all(1<=n<=4096 for n in sizes):
        raise ValueError('Need at least one icon and sizes in 1..4096')
    names=[p.get('name','icon' if len(entries)==1 else f'icon{i+1}') for i,p in enumerate(entries)]
    if len(set(n.lower() for n in names))!=len(names) or not all(re.fullmatch('[a-zA-Z0-9_-]{1,64}',n) for n in names):
        raise ValueError('Use unique names of 1..64 letters, numbers, _ or -')
    entries=[dict(p,name=name) for p,name in zip(entries,names)]
    svgs=[build(p) for p in entries]
    work=dest if review_only else Path(mkdtemp(prefix="glass-icon-review-"))
    def save(path,data):
        path=work/path
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    report={}
    for i,(p,name,svg) in enumerate(zip(entries,names,svgs)):
        if p.get('shape')=='custom':
            for layer in ('front','rear'):
                mask=bitmap(build(p,layer=layer),224).getchannel('A')
                if mask.getextrema()[1]<128:
                    raise ValueError(f'{name} 的 {layer} 轮廓无可见面积，请检查路径和镂空')
        ims={n:bitmap(svg,n) for n in (64,112,128,512)}
        report[name]=inspect(p,ims[112])
        check=examine(p)
        if 'canvas_edge' in report[name]['flags']:
            check['status']='需返工'
            check['issues'].append('画布边界')
            check['action']='检查画布边缘和整体裁切。'
            check.pop('candidate',None)
        if p.get('style','flat')=='flat':
            rear=check_rear(p,compare_rear)
            report[name]['rear']=rear
            if rear['issues']:
                if check['status']!='需返工':check['status']='需复核'
                check['issues'].extend(rear['issues'])
                check['action']='先看后层能否表达对象，检查孤立色块和狭长露边，选定轮廓后复测白色图案。'
                check.pop('candidate',None)
            outline=check_outline(p)
            hints=outline_hint(outline)
            report[name]['outline']=dict(outline,issues=hints)
            if hints:
                if check['status']!='需返工':
                    check['status']='需复核'
                    check['action']='先用已有轮廓做对照。检查小尺寸间隙，去掉不影响识别的转折和附件。保留识别所需的结构。'
                check['issues'].extend(hints)
                check.pop('candidate',None)
            for j,alt in enumerate(rear.get('alternatives',[]),1):
                q=alt['params']
                trial=check_outline(q)
                alt['outline']=dict(trial,issues=outline_hint(trial))
                alt['visual']=examine(q,suggest=False)
                alt['inspection']=inspect(q,bitmap(build(q),112))
                stem=f'candidates/{name}-rear-{j}'
                save(stem+'.json',json.dumps(q,ensure_ascii=False,indent=2).encode())
                save(stem+'.svg',build(q).encode())
        report[name]['visual']=check
        if 'candidate' in check:
            candidate=check['candidate']
            q=candidate['params']
            if candidate['change']=='重排笔画':
                candidate['provenance']='由原图案重新排布的独立路径'
            svg2=build(q)
            secondary=inspect(q,bitmap(svg2,112))
            if 'canvas_edge' in secondary['flags'] or 'edge_clearance' in secondary['flags']:
                check.pop('candidate')
            else:
                candidate['inspection']=secondary
                save('candidates/'+name+'.svg',svg2.encode())
                save('candidates/'+name+'.json',json.dumps(q,ensure_ascii=False,indent=2).encode())
        if i%4==0:
            rows=min(4,len(entries)-i)
            sheet=Image.new('RGB',(1536,rows*550),'#e4e9f1')
        y=i%4*550
        draw=ImageDraw.Draw(sheet)
        draw.text((12,y+6),name,fill='#24334A')
        for j,bg in enumerate(BACKS):
            x=j*768
            draw.rectangle((x,y+27,x+767,y+549),fill=bg)
            for dx,n in [(10,512),(544,128),(692,64)]:
                sheet.paste(on(ims[n],bg),(x+dx,y+288-n//2))
        if i%4==3 or i==len(entries)-1:
            buf=io.BytesIO()
            sheet.save(buf,format='PNG')
            save(f'proof-{i//4+1:02d}.png',buf.getvalue())
    check_duplicates(entries,report)
    for name,data in [('proof',report),('params',entries)]:
        save(name+'.json',json.dumps(data,ensure_ascii=False,indent=2).encode())
    save('review.html',report_page(entries,report).encode())
    if not review_only:
        export(dest,names,svgs,sizes,archive,entries=entries)
    for name,info in report.items():
        review=info['visual']
        print(name,review['status'],','.join(review['issues']), '有候选' if 'candidate' in review else '')
    print('内部校样（不交付）',work.resolve()/'review.html')
    if not review_only and not archive: print('图标总览',dest.resolve()/'review.html')
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('params',type=Path)
    parser.add_argument('dest',type=Path)
    options(parser)
    parser.add_argument('--only',nargs='+',metavar='ID',help='只重绘已选定的 name，多个 ID 用空格分隔')
    parser.add_argument('--compare-rear',action='store_true',help='Show alternatives within the same rear role')
    parser.add_argument('--decisions',action='store_true',help='Read saved review decisions and export only selected items')
    args=parser.parse_args()
    entries=json.loads(args.params.read_text(encoding='utf-8'))
    if args.decisions:
        chosen=[]
        for row in entries:
            if row.get('decision') in ('采用原稿','采用候选') or re.fullmatch(r'采用后层 [1-9][0-9]*',str(row.get('decision'))):
                q=row.get('params')
                if not q or examine(q,suggest=False)['status']=='需返工':
                    parser.error('存在未解决的结构问题，需先返工')
                chosen.append(dict(q,name=row['name']))
        if not chosen:parser.error('没有选定的图标')
        print('选定',len(chosen),'跳过未选或退回',len(entries)-len(chosen))
        entries=chosen
    if args.only:
        rows=entries if isinstance(entries,list) else [entries]
        by_name={row.get('name'):row for row in rows}
        if len(by_name)!=len(rows) or None in by_name:
            parser.error('--only 需要每一项有唯一的 name')
        missing=[key for key in args.only if key not in by_name]
        if missing:parser.error('找不到选定 ID '+', '.join(missing))
        entries=[by_name[key] for key in dict.fromkeys(args.only)]
    try: generate(entries,args.dest,args.sizes,args.zip,args.compare_rear,args.review_only)
    except ValueError as e: parser.error(str(e))
