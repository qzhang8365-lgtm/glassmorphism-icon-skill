"""Screen exposed rear silhouettes independently of the foreground mark."""
from functools import lru_cache
from PIL import ImageChops, ImageFilter, ImageOps
from render import build, rear_key, PARTS
from visual import bitmap

def islands(mask):
    """Area and longest bounding dimension of each 8-connected component."""
    box=mask.getbbox()
    if not box:return []
    crop=mask.crop(box)
    w,h=crop.size
    pitch=w+2
    buf=bytearray(pitch*(h+2))
    data=crop.tobytes()
    for y in range(h):
        a=(y+1)*pitch+1
        buf[a:a+w]=data[y*w:y*w+w]
    steps=(-1,1,-pitch,pitch,-pitch-1,-pitch+1,pitch-1,pitch+1)
    found=[]
    pos=0
    while True:
        pos=buf.find(b'\xff',pos)
        if pos<0:break
        x1=x2=pos%pitch
        y1=y2=pos//pitch
        buf[pos]=0
        queue=[pos]
        for idx in queue:
            y,x=divmod(idx,pitch)
            if x<x1:x1=x
            if x>x2:x2=x
            if y<y1:y1=y
            if y>y2:y2=y
            for step in steps:
                j=idx+step
                if buf[j]:
                    buf[j]=0
                    queue.append(j)
        found.append((len(queue),max(x2-x1,y2-y1)+1))
    return sorted(found,reverse=True)

@lru_cache(maxsize=256)
def geometry(front_svg,back_svg):
    def alpha(svg,size):
        return bitmap(svg,size).getchannel('A').point(lambda a:255 if a>=128 else 0)
    front,back=[alpha(s,224) for s in (front_svg,back_svg)]
    outside=ImageChops.subtract(back,front)
    area=outside.histogram()[255]
    front_area=front.histogram()[255]
    parts=[(n/4,r/2) for n,r in islands(outside) if n>=4]
    # Find narrow protrusions well beyond the core, including attached tails.
    # Work in a tight region and expand the core a little past its original rim.
    crop=outside.crop(outside.getbbox() or (0,0,1,1))
    crop=ImageOps.expand(crop,8)
    core=crop.filter(ImageFilter.MinFilter(7))
    tails=ImageChops.subtract(crop,core.filter(ImageFilter.MaxFilter(13)))
    thin=max((r/2 for n,r in islands(tails) if n>=8),default=0)
    small=ImageChops.subtract(alpha(back_svg,28),alpha(front_svg,28))
    l,t,r,b=front.getbbox()
    corner=outside.crop((0,0,(l+r)//2,(t+b)//2)).histogram()[255]
    spill=outside.crop((0,t+2,224,224)).histogram()[255]
    return dict(upper_left_pct=round(100*corner/max(1,area),2),spill_below_top=spill/4,
                exposure_pct=round(100*area/max(1,front_area),2),
                overlap_pct=round(100*(1-area/max(1,back.histogram()[255])),2),
                regions=[a for a,r in parts],thin_span=thin,small_pixels=small.histogram()[255])

def measure_rear(p):
    layout=build(p,layer='layout')
    metrics=geometry(build(p,layer='front'),build(p,layer='rear'))
    return dict(layout,**metrics)

def diagnose(m,key):
    issues=[]
    dx,dy=m['offset']
    if len(m['regions'])>1:issues.append('核对分离部件' if key=='custom' and m['role']=='独立部件' else '后层碎片')
    if m['thin_span']>=16:issues.append('狭长露边')
    if m['small_pixels']<8 or m['exposure_pct']<4:issues.append('后层不清')
    if m['overlap_pct']<20:issues.append('前后脱节')
    if key in ('assetDiamond','diamond'):
        if abs(dx)>1 or dy<=0 or m['back_angle']!=0:issues.append('叠层偏轴')
    elif key=='wallet':
        if not -28<=m['back_angle']<=-12 or dy>=0 or m['spill_below_top']>2:
            issues.append('检查插卡方向')
    elif key=='hex':
        if dx<=0 or dy<=0 or not 60<=m['back_scale']<=85:issues.append('检查右下小面')
    elif key in ('assetUser','assetCloud','assetStar','assetPentagon','assetHome'):
        if m['upper_left_pct']>(4 if key=='assetCloud' else 1):issues.append('左上漏边')
    return issues

def alternatives(p):
    """Keep the same semantic role. Never exchange a lens, stand or tab for a shadow."""
    key=rear_key(p)
    if key=='custom':
        layout=build(p,layer='layout')
        if layout['role']=='独立部件':return
        x,y=layout['offset']
        for dx,dy in dict.fromkeys(((x,0),(0,y),(x,y))):
            for scale in (layout['back_scale'],max(55,layout['back_scale']-6)):
                if not (dx or dy):continue
                if (dx,dy,scale)!=(x,y,layout['back_scale']):
                    yield dict(p,offset=[dx,dy],back_scale=scale)
        return
    if key in PARTS and key!='gem':return
    base={k:v for k,v in p.items() if k not in ('offset','back_angle','back_scale')}
    spec=build(base,layer='layout')
    x,y=spec['offset']
    s=spec['back_scale']
    yield base
    if key=='wallet':
        for angle in (-17,-23):yield dict(base,back_angle=angle)
    elif key in ('assetDiamond','diamond'):
        for step in (-4,4):yield dict(base,offset=[0,y+step])
    elif key=='hex':
        for size in (68,77):yield dict(base,back_scale=size)
    elif key=='gem':
        for dy in (5,7):yield dict(base,offset=[x,dy])
    else:
        for dx,dy,size in [(x,0,s),(x,y+3,s),(x+2,y,s-4),(x+2,y+3,s-4)]:
            yield dict(base,offset=[dx,dy],back_scale=size)

def check_rear(p,compare=False):
    key=rear_key(p)
    m=measure_rear(p)
    m['issues']=diagnose(m,key)
    if not (compare or m['issues']):return m
    choices=[]
    for q in alternatives(p):
        candidate=measure_rear(q)
        if candidate=={k:v for k,v in m.items() if k!='issues'}:continue
        candidate['issues']=diagnose(candidate,key)
        choices.append(dict(params=q,metrics=candidate))
    m['alternatives']=choices
    return m
