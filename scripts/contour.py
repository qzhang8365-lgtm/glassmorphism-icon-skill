"""Compare the mark and glass face in the same 112-unit coordinate frame."""
from functools import lru_cache
import math
from PIL import Image, ImageOps, ImageDraw, ImageChops
from fit import mask
from render import build

# At 4x, exterior scanlines describe visible straight runs including oblique ones.
def simplify(points):
    if len(points)<2:return []
    a,b=points[0],points[-1]
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=math.hypot(dx,dy)
    if length<15:return []
    err,i=max((abs(dx*(y-a[1])-dy*(x-a[0])),i) for i,(x,y) in enumerate(points))
    if err<=.31*length:return [(a,b,length)]
    return simplify(points[:i+1])+simplify(points[i:])

@lru_cache(maxsize=96)
def outline(svg):
    im=mask(svg,448)
    if not im.getbbox():return None
    x,y,r,b=im.getbbox()
    edges=[]
    for flip in (False,True):
        raw=(im.transpose(Image.Transpose.TRANSPOSE) if flip else im).tobytes()
        sides=[[],[]]
        for j in range(448):
            row=raw[j*448:j*448+448]
            first=row.find(b'\xff')
            if first<0:continue
            for pts,k in zip(sides,(first,row.rfind(b'\xff'))):
                px,py=(k+.5)/4,(j+.5)/4
                pts.append((py,px) if flip else (px,py))
        edges.extend(sides)
    lines=[]
    for side in edges:
        start=0
        for i in range(1,len(side)):
            if math.dist(side[i-1],side[i])>1.0:
                lines.extend(simplify(side[start:i]))
                start=i
        lines.extend(simplify(side[start:]))
    # Closed frames and filled versions should have the same outer silhouette.
    crop=im.crop((x,y,r,b))
    small=ImageOps.expand(crop.resize((64,64),Image.Resampling.NEAREST),1)
    ImageDraw.floodfill(small,(0,0),128)
    filled=small.point(lambda v:0 if v==128 else 255)
    return ((x+r)/8,(y+b)/8,(r-x)/4,(b-y)/4),edges,lines,filled

# Support of a circular arc in direction u is centre.u + radius. Fit a common
# centre over a continuous 150 degree window. This works for paths and Beziers.
DIRS=[(math.cos(math.radians(a)),math.sin(math.radians(a))) for a in range(0,360,10)]
def arc_fit(points):
    h=[max(x*u+y*v for x,y in points) for u,v in DIRS]
    candidates=[]
    for i in range(36):
        window=[(*DIRS[j%36],h[j%36]) for j in range(i,i+16)]
        a,b,c=[sum(q)/16 for q in zip(*window)]
        uu=vv=uv=uh=vh=0
        for u,v,t in window:
            u-=a;v-=b;t-=c
            uu+=u*u;vv+=v*v;uv+=u*v;uh+=u*t;vh+=v*t
        det=uu*vv-uv*uv
        x=(uh*vv-vh*uv)/det
        y=(vh*uu-uh*uv)/det
        r=c-a*x-b*y
        err=max(abs(t-x*u-y*v-r) for u,v,t in window)
        if err<=.18 and r>=10:
            candidates.append((err,x,y,r))
    return min(candidates) if candidates else None

def circle_offset(plate,mark):
    (cx,cy,w,h),sides,_,_=plate
    if abs(w-h)>.5:return None
    radius=w/2
    if any(abs(math.hypot(x-cx,y-cy)-radius)>.5 for side in sides for x,y in side):return None
    arc=arc_fit(mark[1][0]+mark[1][1])
    if not arc:return None
    _,x,y,r=arc
    if not .28<=r/radius<=.9:return None
    return dict(dx=round(x-cx,1),dy=round(y-cy,1),distance=round(math.hypot(x-cx,y-cy),1),
                limit=round(max(2,.08*radius),1))

def edge_risk(plate,mark):
    # Compare only overlapping long segments on the same side of the face.
    risks=[]
    for (x,y),(x2,y2),length in plate[2]:
        u,v=(x2-x)/length,(y2-y)/length
        for (a,b),(c,d),size in mark[2]:
            tilt=abs((c-a)*v-(d-b)*u)/size
            if tilt>math.sin(math.radians(12)):continue
            start,end=sorted(((a-x)*u+(b-y)*v,(c-x)*u+(d-y)*v))
            overlap=min(length,end)-max(0,start)
            if overlap<14 or overlap<size*.7:continue
            d1,d2=(a-x)*v-(b-y)*u,(c-x)*v-(d-y)*u
            if d1*d2<=0:continue
            low,high=sorted((abs(d1),abs(d2)))
            angle=math.degrees(math.asin(tilt))
            if low<7 or (low<13 and high-low>=2.5 and angle>=3):
                risks.append((low,high,angle))
    if not risks:return None
    lo,hi,delta=min(risks)
    return dict(nearest=round(lo,1),farthest=round(hi,1),angle=round(delta,1))

def relation(p,m):
    front=outline(build(p,layer='front'))
    mark=outline(build(p,layer='glyph'))
    if not front or not mark:return {},[]
    info={};issues=[]
    shift=circle_offset(front,mark)
    if shift:
        info['arc']=shift
        if shift['distance']>shift['limit']:issues.append('内外圆心错位')
        elif 'balance_error' in m and math.hypot(*m['balance_error'])>max(2.6,.048*m['unit']):
            issues.append('同心后重心偏移')
    risk=edge_risk(front,mark)
    if risk:
        info['edge']=risk
        issues.append('相近边线干扰')
    if m['span']>=.38 and m['structure_112'][0]==1 and abs(math.log(m['plate_aspect']/m['glyph_aspect']))<.13:
        a,b=front[3],mark[3]
        score=ImageChops.darker(a,b).histogram()[255]/max(1,ImageChops.lighter(a,b).histogram()[255])
        if score>=.90:
            info['similarity']=round(score,3)
            issues.append('内外轮廓重复')
    return info,issues

ADVICE={
 '内外圆心错位':'比较同心版与矩形版，检查弧线两端间距和图案重心。',
 '同心后重心偏移':'同心后仍有光学偏移。优先比较矩形底板，避免在两个位置之间来回平移。',
 '相近边线干扰':'检查同侧长边的间隙与夹角，留意斜边间的楔形空隙。保留有意平行的结构。',
 '内外轮廓重复':'遮住白色图案检查语义，若仅重复底板，改用动作标记或不同的底板。'}
