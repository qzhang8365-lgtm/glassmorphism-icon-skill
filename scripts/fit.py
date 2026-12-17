"""Check shape-dependent mark fit on rendered masks. All lengths use the 112px canvas."""
from functools import lru_cache
import math
from PIL import Image,ImageChops,ImageFilter,ImageOps
from render import build

def mask(svg,n):
    from visual import bitmap
    return bitmap(svg,n).getchannel('A').point(lambda a:255 if a>=128 else 0)

def runs(values):
    out=[]
    for k in values:
        if not out or k>out[-1][1]+1:out.append([k,k])
        else:out[-1][1]=k
    return out

def horizontal_count(svg,n):
    # Two broad runs separated by a narrow staff below the fork.
    image=mask(svg,n)
    if not image.getbbox():return 0
    image=image.crop(image.getbbox())
    w,h=image.size
    data=image.tobytes()
    wide=[]
    for y in range(int(.32*h),h):
        row=data[y*w:(y+1)*w]
        if row[w//2] and max(map(len,row.split(b'\x00')))>=w*.65:wide.append(y)
    return len(runs(wide))

@lru_cache(maxsize=72)
def boundary(svg):
    f=mask(svg,448)
    rim=ImageChops.subtract(f,f.filter(ImageFilter.MinFilter(3)))
    return [(i%448,i//448) for i,v in enumerate(rim.tobytes()) if v]

def endpoint_gaps(front,mark,axis):
    # Across each separate stroke, find the two round cap centres. Check both
    # against the nearest true plate edge, including sloping shoulders.
    edge=boundary(front)
    g=mask(mark,448)
    if axis:g=g.transpose(Image.Transpose.TRANSPOSE)
    data=g.tobytes()
    groups=runs(x for x in range(448) if any(data[x::448]))
    if not 2<=len(groups)<=30 or not edge:return []
    gaps=[]
    for a,b in groups:
        l,t,r,d=g.crop((a,0,b+1,448)).getbbox()
        radius=(b-a+1)/2
        if d-t<2*radius-1:return []
        pair=[]
        for v in (t+radius,d-radius):
            u=(a+b+1)/2
            x,y=(v,u) if axis else (u,v)
            ds=min((i+.5-x)**2+(j+.5-y)**2 for i,j in edge)
            pair.append(round(max(0,math.sqrt(ds)-radius+.5)/4,1))
        gaps.append(pair)
    return gaps

@lru_cache(maxsize=128)
def corners(svg):
    # On a 4x mask sample the ink around each boundary point at radius 2px.
    # A narrow convex tip occupies much less of the ring than a smooth arc.
    g=mask(svg,448)
    if not g.getbbox():return []
    g=ImageOps.expand(g.crop(g.getbbox()),12)
    rim=ImageChops.subtract(g,g.filter(ImageFilter.MinFilter(3)))
    w=g.width
    quarter={(round(8*math.cos(a*math.pi/80)),round(8*math.sin(a*math.pi/80))) for a in range(41)}
    steps={sx*x+w*sy*y for x,y in quarter for sx in (-1,1) for sy in (-1,1)}
    data=g.tobytes()
    tips=[]
    for i,v in enumerate(rim.tobytes()):
        if not v:continue
        occupied=sum(bool(data[i+s]) for s in steps)/len(steps)
        if occupied<.29:tips.append((occupied,i%w,i//w))
    sites=[]
    for _,x,y in sorted(tips):
        if all((i-x)**2+(j-y)**2>16**2 for i,j in sites):sites.append((x,y))
    return sites

def assess_fit(p,m,parallel):
    key=p.get('shape','square')
    mark=build(p,layer='glyph')
    info={};issues=[]
    terms={str(p.get(k,'')).strip().lower() for k in ('name','label')}
    if terms.intersection({'理财','人民币','人民币符号','wealth','cny','rmb','￥','¥'}):
        bars=[horizontal_count(mark,n) for n in (112,28)]
        info['cny_bars']=bars
        if bars!=[2,2]:issues.append('人民币双横缺失或粘连')
    if key in ('assetDiamond','diamond') or m['plate_fill']<.62:
        info['limited_plate']=True
        groups,holes=m['structure_112']
        if (groups>1 and (m['density']>.48 or m['complexity']>9.5)) or holes or m['complexity']>10:
            issues.append('窄面图案过繁')
    if parallel and len(parallel[1])<=12:
        axis=parallel[0]
        pairs=endpoint_gaps(build(p,layer='front'),mark,axis)
        if len(pairs)==len(parallel[1]):
            info['cap_gaps']=pairs
            info['axis']='左右' if axis else '上下'
            for ends in zip(*pairs):
                lo,hi=min(ends),max(ends)
                if lo<8 and hi-lo>=5 and hi>1.65*lo:
                    issues.append('局部笔端贴边')
                    break
    if p.get('glyph_solid'):
        count=len(corners(mark))
        info['sharp_sites']=count
        if count>=3 or (count and terms.intersection({'导航','出行','光标','travel','navigation','cursor'})):
            issues.append('实心图案尖角')
    return info,issues

ADVICE={
 '人民币双横缺失或粘连':'对照双横人民币样例，检查上叉、两横、竖脚和缩小后的净距。',
 '窄面图案过繁':'先试单根圆头线或单一记号。若必须画细分扇区，换用更宽的底板。',
 '局部笔端贴边':'检查各笔端到真实轮廓的距离。先重排高度和间距，保留有数据含义的顺序。',
 '实心图案尖角':'检查凸角和内凹连接，用相切圆弧重画路径，保留识别所需的尖端。'}
