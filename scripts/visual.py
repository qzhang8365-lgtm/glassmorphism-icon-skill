"""Geometry and small-size screening. Measurements are evidence, not aesthetic approval."""
import math
from functools import lru_cache
from statistics import median
from pathlib import Path
import json
from PIL import Image, ImageChops, ImageFilter
from render import build, SPECIAL
import io
from render import raster

def bitmap(svg, size):
    return Image.open(io.BytesIO(raster(svg,size))).convert('RGBA')

ROOT = Path(__file__).resolve().parents[1]
AXES = ('glyph_x','glyph_y','glyph_scale')
STRUCTURE = {'细节粘连','笔画断开','内孔消失','内孔变形','结构过密','小尺寸不稳'}
CRITICAL = {'超出前板','画布裁切','图案为空'}
POSITION = {'偏心','贴边','前板局部留白不足'}
SIZE = {'偏重','偏轻','铺得过满','过于局促'}

def topology(alpha, cutoff):
    """8-connected ink and complementary 4-connected background, padded by one."""
    w,h=alpha.size
    pitch=w+2
    data=bytearray(pitch*(h+2))
    for i,v in enumerate(alpha.tobytes()):
        if v>=cutoff: data[(i//w+1)*pitch+1+i%w]=1
    counts=[0,0]
    adj=(-1,1,pitch,-pitch)
    for i,c in enumerate(data):
        if c>1: continue
        counts[c]+=1
        data[i]=2
        queue=[i]
        steps=adj+(-pitch-1,1-pitch,pitch-1,pitch+1) if c else adj
        for q in queue:
            for step in steps:
                j=q+step
                if 0<=j<len(data) and data[j]==c:
                    data[j]=2
                    queue.append(j)
    return [counts[1],counts[0]-1]

def centroid(mask):
    buf=mask.tobytes()
    w,h=mask.size
    total=max(1,sum(buf))
    return [sum((i+.5)*sum(buf[i::w]) for i in range(w))/total,
            sum((i+.5)*sum(buf[i*w:(i+1)*w]) for i in range(h))/total]

def gaps(front,ink):
    """Per scanline distances to first plate exit, including cutouts and concavities."""
    result=[]
    for rotate in [False,True]:
        if rotate: front,ink=front.transpose(Image.Transpose.TRANSPOSE),ink.transpose(Image.Transpose.TRANSPOSE)
        w,h=front.size
        f=front.tobytes()
        b=ink.tobytes()
        left,right=[],[]
        for row in range(0,w*h,w):
            mask=b[row:row+w]
            l,r=mask.find(b'\xff'),mask.rfind(b'\xff')
            if l<0: continue
            line=f[row:row+w]
            left.append(l-line.rfind(b'\0',0,l+1)-1)
            idx=line.find(b'\0',r)
            right.append((idx if idx>=0 else w)-r-1)
        result.extend([min(left,default=0),min(right,default=0)])
    return result

@lru_cache(maxsize=160)
def plate(svg):
    f=bitmap(svg,112).getchannel('A')
    binary=f.point(lambda x:255 if x>=128 else 0)
    return sum(f.tobytes())/255,binary,binary.filter(ImageFilter.MinFilter(9))

@lru_cache(maxsize=80)
def edge_points(svg):
    mask=bitmap(svg,224).getchannel('A').point(lambda a:255 if a>=128 else 0)
    edge=ImageChops.subtract(mask,mask.filter(ImageFilter.MinFilter(3)))
    return tuple((i%224,i//224) for i,b in enumerate(edge.tobytes()) if b)

def nearest_gap(front,mark):
    # Euclidean distance between both inner rims. Includes V notches and diagonal edges.
    edge=edge_points(front)
    best=224**2
    for x,y in edge_points(mark):
        for u,v in edge:
            d=(x-u)*(x-u)
            if d<best:
                best=min(best,d+(y-v)*(y-v))
    return round(math.sqrt(best)/2,1)

def measure(p):
    area,front,inside=plate(build(p,layer='front'))
    svg=build(p,layer='glyph')
    alpha=bitmap(svg,112).getchannel('A')
    ink=alpha.point(lambda x:255 if x>=128 else 0)
    box=ink.getbbox()
    if not box or area==0: return None
    x,y,r,b=box
    w,h=r-x,b-y
    mass=sum(alpha.tobytes())/255
    cx,cy=centroid(alpha)
    ax,ay=build(p,layer='anchor')
    # Optical estimate between alpha centre and extents. Compensate learned asymmetry below.
    dx=.55*cx+.45*(x+r)/2-ax
    dy=.55*cy+.45*(y+b)/2-ay
    fw,fh=front.getbbox()[2]-front.getbbox()[0],front.getbbox()[3]-front.getbbox()[1]
    length=math.sqrt(area)
    stencil=ink.crop(box)
    base=topology(stencil,128)
    def structures(n):
        small=bitmap(svg,n).getchannel('A')
        bbox=small.getbbox()
        crop=small.crop(bbox) if bbox else small
        return [topology(crop,t) for t in (96,128,160)]
    # Digital perimeter divided by sqrt(area) compares contour burden across sizes.
    padded=Image.new('L',(w+2,h+2))
    padded.paste(stencil,(1,1))
    perimeter=sum(ImageChops.difference(padded,ImageChops.offset(padded,*off)).histogram()[255]
                  for off in [(0,1),(1,0)])
    metrics={'ink_pct':round(100*mass/area,2),'footprint_pct':round(100*w*h/area,2),
            'density':round(mass/(w*h),3),'complexity':round(perimeter/math.sqrt(mass),2),
            'plate_aspect':round(fw/fh,3),'glyph_aspect':round(w/h,3),'span':round(max(w/fw,h/fh),3),
            'plate_fill':round(area/(fw*fh),3),'anchor':[round(ax,2),round(ay,2)],
            'centroid':[round(cx,2),round(cy,2)],'optical_delta':[round(dx,2),round(dy,2)],
            'unit':round(length,2),'gaps_lrtb':gaps(front,ink),'structure_112':base,'structure_64':structures(64),'structure_28':structures(28),
            'outside':ImageChops.subtract(ink,front).getbbox() is not None,
            'tight':ImageChops.subtract(ink,inside).getbbox() is not None,
            'cut':x==0 or y==0 or r==112 or b==112}
    if p.get('shape') in SPECIAL or p.get('shape')=='custom':
        metrics['front_gap']=0 if metrics['outside'] else nearest_gap(build(p,layer='front'),svg)
    return metrics

@lru_cache(maxsize=1)
def reference_data():
    return json.loads((ROOT/'assets/visual-baseline.json').read_text(encoding='utf-8'))

def distance(a,b):
    # No size, position or ink area in the neighbour search.
    parts,holes=a['structure_112']
    other,cutouts=b['structure_112']
    return (abs(math.log(a['glyph_aspect']/b['glyph_aspect']))*.8+
            abs(math.log(a['plate_aspect']/b['plate_aspect']))*.45+
            abs(a['plate_fill']-b['plate_fill'])+
            abs(math.log(a['complexity']/b['complexity']))*1.4+
            .42*abs(parts-other)+.42*abs(holes-cutouts))

def profile(p,m,bank=None):
    bank=bank or reference_data()
    layout = 'door-handle' if p.get('shape')=='roomdoor' and p.get('glyph')=='line' else p.get('layout')
    if p.get('glyph')=='line' and 'detail' in SPECIAL.get(p.get('shape'),{}):
        layout=p['shape']
    if layout and any(r.get('layout')==layout and r['glyph']==p.get('glyph') for r in bank):
        # The short clasp or layer highlight is a detail, not a central minus symbol.
        local=[r for r in bank if r.get('layout')==layout]
        if local:bank=local
    else:
        bank=[r for r in bank if not r.get('layout')]
    same=[r for r in bank if p.get('glyph') and r['glyph']==p.get('glyph')]
    pool=sorted(bank,key=lambda r: distance(m,r['m'])+(0 if r in same else .55))
    # Do not let variations of one wordmark dominate unrelated glyphs.
    peers=[]
    for row in pool:
        if row not in same and sum(a['glyph']==row['glyph'] for a in peers)>=2: continue
        peers.append(row)
        if len(peers)>=7:break
    if not peers:raise ValueError('No comparison samples')
    def typical(key):
        matched=[r for r in peers if r in same]
        pool=matched[:3] or peers
        return median(r['m'][key] for r in pool)
    target=typical('ink_pct')
    span=typical('span')
    # A play symbol and a clock have intentionally noncentral mass.
    bias=[median(r['m']['optical_delta'][i]/r['m']['unit'] for r in same) if same else 0 for i in (0,1)]
    if p.get('shape') in SPECIAL and p['shape']!='ball' and p.get('glyph')=='clockHands':
        bias=[0,0]
    # Account for variation across plates in the same family. Extremes are alerts, not targets.
    similar=[r['m']['ink_pct'] for r in same] or [r['m']['ink_pct'] for r in peers]
    lo=min(target*.72,median(similar)*.7)
    hi=max(target*1.30,median(similar)*1.30)
    return {'min_front_gap':5.5 if layout=='door-handle' else 6,'examples':[r['name'] for r in peers[:3]],'ink_target':round(target,2),
            'ink_band':[round(lo,2),round(hi,2)],'span_target':round(span,3),
            'density_target':round(typical('density'),3),'bias':bias,
            'complexity_limit':round(max(r['m']['complexity'] for r in bank)*1.12,2),
            'component_limit':max(r['m']['structure_112'][0] for r in bank),
            'no_same_glyph':not bool(same), 'peer_count':len(same)}

def assess(m,ref):
    issues=[]
    if m['cut']:issues.append('画布裁切')
    if m['outside']:issues.append('超出前板')
    elif m['tight']:issues.append('贴边')
    elif m.get('front_gap',10)<ref['min_front_gap']:issues.append('前板局部留白不足')
    residual=[round(x-v*m['unit'],2) for x,v in zip(m['optical_delta'],ref['bias'])]
    m['balance_error']=residual
    if math.hypot(*residual)>max(2.6,.048*m['unit']): issues.append('偏心')
    lo,hi=ref['ink_band']
    if m['ink_pct']>hi: issues.append('偏重')
    if m['ink_pct']<lo: issues.append('偏轻')
    if m['span']>max(.64,ref['span_target']*1.25): issues.append('铺得过满')
    if m['span']<ref['span_target']*.72 and m['ink_pct']<ref['ink_target']*.88: issues.append('过于局促')
    components,holes=m['structure_112']
    if components>ref['component_limit'] or m['complexity']>ref['complexity_limit']:
        issues.append('结构过密')
    small=m['structure_28']
    for i,n,less,more in [(0,components,'细节粘连','笔画断开'),(1,holes,'内孔消失','内孔变形')]:
        if sum(v[i]<n for v in small)>=2:issues.append(less)
        elif sum(v[i]>n for v in small)>=2:issues.append(more)
    if len({tuple(pair) for pair in small})>1 and not STRUCTURE.intersection(issues):
        issues.append('小尺寸不稳')
    return issues

def parallel_lines(p):
    """Only independent, parallel straight strokes can be re-spaced without redrawing."""
    from audit import parse
    from render import GLYPHS
    from xml.etree import ElementTree as ET
    if p.get('glyph_solid'): return None
    d=p.get('glyph_path')
    if not d:
        g=GLYPHS.get(p.get('glyph'))
        if not g or g['type']!='stroke': return None
        root=ET.fromstring('<g>'+g['markup']+'</g>')
        if len(root)!=1 or root[0].tag!='path':return None
        d=root[0].get('d')
    try: _,_,_,curve,moves,lines=parse(d)
    except (TypeError,ValueError):return None
    if curve or moves!=len(lines) or not 2<=len(lines)<=30:return None
    for axis in range(2):
        if all(a[axis]==b[axis] for a,b in lines) and len({a[axis] for a,b in lines})==len(lines):
            return axis,lines

def spread(p,parts,ratio):
    axis,lines=parts
    coords=[a[axis] for a,b in lines]
    mid=(max(coords)+min(coords))/2
    pivot=[(max(t)+min(t))/2 for t in zip(*(pt for line in lines for pt in line))]
    points=[]
    for line in lines:
        for pt in line:
            q=list(pt)
            q[axis]=mid+ratio*(q[axis]-mid)
            points.append(q)
    # Normalize the path to the 24-unit grid without altering the relative stroke lengths.
    unit=max(abs(pt[i]-pivot[i]) for pt in points for i in range(2))/10
    points=[[round(12+(v-pivot[i])/unit,4) for i,v in enumerate(pt)] for pt in points]
    d=''.join(('M' if i%2==0 else 'L')+f'{x} {y}' for i,(x,y) in enumerate(points))
    x,y=zip(*points)
    candidate={k:v for k,v in p.items() if k!='glyph'}
    candidate.update(glyph_path=d,glyph_box=[min(x),min(y),max(x)-min(x),max(y)-min(y)])
    return candidate

def _screen(p, suggest=True):
    if p.get('style')=='classic' or not (p.get('glyph') or p.get('glyph_path')):
        return {'status':'未测量','issues':[],'action':'该模式缺少独立的前板或图案，请查看实图。'}
    m=measure(p)
    if not m:return {'status':'需返工','issues':['图案为空'],'action':'检查路径和包围盒。'}
    parts=parallel_lines(p)
    proxy=m
    if parts and m['structure_112'][0] < len(parts[1]):
        proxy=dict(m,structure_112=[len(parts[1]),0])
    ref=profile(p,proxy)
    issues=assess(m,ref)
    if parts and m['structure_112'][0]<len(parts[1]): issues.append('细节粘连')
    if parts and len(parts[1])>ref['component_limit']: issues.append('结构过密')
    if parts and '细节粘连' in issues and ref['no_same_glyph']:
        # A merged group changes the apparent component class; do not infer scale from it.
        issues=[s for s in issues if s not in SIZE]
    issues=list(dict.fromkeys(issues))
    codes=set(issues)
    explain=[]
    if codes&CRITICAL: explain.append('检查裁切和越界，先恢复完整轮廓。')
    if '结构过密' in codes: explain.append('先删除重复细节或分解信息，再看 64px。')
    if '内孔消失' in codes or '内孔变形' in codes: explain.append('检查小图的封闭空间，打开内孔或减轻局部笔画。')
    if '细节粘连' in codes: explain.append('先拉开相邻笔画，保留笔画数量。')
    if '笔画断开' in codes: explain.append('检查连接点和过细笔画。')
    if '小尺寸不稳' in codes: explain.append('28px 细节对抗锯齿敏感，放回实际背景检查。')
    if '前板局部留白不足' in codes:
        explain.append('看最靠近斜边或凹口的笔端。先试平移，若另一侧也拥挤，简化笔画或更换前板。')
    if codes&POSITION: explain.append('对照前板的可用区域调整位置，保留有意的方向偏移。')
    if codes&SIZE:
        if m['density']>ref['density_target']*1.25 and '偏重' in codes:
            explain.append('图案内部过实，优先增加负空间。')
        elif not codes&STRUCTURE:
            explain.append('同时对照白色面积和图案跨度，检查是否需要改变占比。')
    if ref['no_same_glyph']:explain.append('没有同图案样例，请人工核对含义和方向。')
    if not explain:explain.append('保留当前参数，实际尺寸确认语义和颜色。')
    result={'status':'需返工' if codes&CRITICAL else '需复核' if issues or ref['no_same_glyph'] else '待看图',
            'issues':issues,'metrics':m,'comparison':ref,'action':' '.join(explain)}
    if not suggest or not issues or codes&CRITICAL:return result
    # Compare alternatives against the same peers. Protect topology before optimization.
    candidates=[]
    if parts and '结构过密' not in codes and codes&{'细节粘连','小尺寸不稳'}:
        candidates.extend(('重排笔画',spread(p,parts,t)) for t in (1.15,1.3,1.5,1.8,2,2.1))
    if not codes&STRUCTURE:
        if codes&POSITION or '超出前板' in codes:
            move=dict(p)
            for k,v in zip(AXES,m['balance_error']):
                move[k]=max(-16,min(16,p.get(k,0)-max(-4,min(4,round(v*2)/2))))
            candidates.append(('平移',move))
            if 'front_gap' in m and codes&{'贴边','前板局部留白不足'}:
                # Search around the optical anchor without changing the plate or stroke.
                for dx,dy in ((0,2),(0,-2),(2,0),(-2,0),(2,2),(-2,2),(2,-2),(-2,-2)):
                    x,y=p.get('glyph_x',0)+dx,p.get('glyph_y',0)+dy
                    if max(abs(x),abs(y))<=16:
                        candidates.append(('平移',dict(p,glyph_x=x,glyph_y=y)))
        if codes&SIZE and not codes&POSITION and not ('偏重' in codes and m['density']>ref['density_target']*1.25):
            for step in (5,10):
                if codes&{'偏重','铺得过满'}: step=-step
                val=p.get('glyph_scale',100)+step
                if 50<=val<=140: candidates.append(('调整占比',dict(p,glyph_scale=val)))
    ranked=[]
    for kind,q in candidates:
        candidate=measure(q)
        if not candidate:continue
        comparison=profile(q,candidate) if kind=='重排笔画' else ref
        flags=assess(candidate,comparison)
        if set(flags)&(CRITICAL|STRUCTURE):continue
        if kind=='重排笔画':
            if candidate['structure_112'][0]!=len(parts[1]):continue
            if set(flags)-codes:continue
        elif candidate['structure_112']!=m['structure_112']:continue
        if 'front_gap' in m and kind=='平移' and codes&{'贴边','前板局部留白不足'}:
            if candidate['front_gap']<comparison['min_front_gap'] or candidate['front_gap']<=m['front_gap']:continue
        if not set(flags)<codes and not (kind=='平移' and set(flags)<=codes and
            math.hypot(*candidate['balance_error'])+1<math.hypot(*m['balance_error'])):continue
        ranked.append((len(flags),math.hypot(*candidate['balance_error']) if kind=='平移' else 0,
                       {'change':kind,'params':q,'metrics':candidate,'issues':flags}))
    if ranked:
        choice=min(ranked,key=lambda item:item[:2])[2]
        replay=examine(choice['params'],suggest=False)
        if set(replay['issues'])<=set(choice['issues']):
            choice.update(issues=replay['issues'],metrics=replay['metrics'])
            result['candidate']=choice
    return result

def examine(p,suggest=True):
    if p.get('shape') in SPECIAL or p.get('shape')=='custom':
        from choice import check_choice
        result=_geometry(p,False)
        final=check_choice(p,result,suggest)
        test=final.get('metrics',{}).get('placement')
        if suggest and final['issues'] and (test is None or test['original']):
            return _geometry(p,True)
        return final
    return _geometry(p,suggest)

def _geometry(p,suggest=True):
    """Screen the rendered mark before offering a size or position adjustment."""
    if 'wordmark' in p:
        return check_letters(p)
    from fit import assess_fit, ADVICE
    result=_screen(p,suggest)
    if p.get('style','flat')!='flat' or not result.get('metrics'):return result
    metrics=result['metrics']
    info,flags=assess_fit(p,metrics,parallel_lines(p))
    from contour import relation, ADVICE as contour_advice
    geometry,conflicts=relation(p,metrics)
    info.update(geometry)
    if info:metrics['fit']=info
    if conflicts:
        result['issues'].extend(flags+conflicts)
        if result['status']!='需返工':
            result['status']='需复核'
        notes=[ADVICE[k] for k in flags]+[contour_advice[k] for k in conflicts]
        if 'arc' in geometry or 'similarity' in geometry:
            # Moving or shrinking can hide the old warning while creating the opposite one.
            result.pop('candidate',None)
            if not flags and result['status']!='需返工' and suggest and any(k in conflicts for k in ('内外圆心错位','同心后重心偏移')):
                candidate=compare_plate(p)
                if candidate:result['candidate']=candidate
        elif result.get('action') and result['issues']!=conflicts:
            notes.append(result['action'])
        result['action']=' '.join(notes)
        return result
    if not flags:return result
    result.pop('candidate',None)
    result['issues'].extend(flags)
    if result['status']=='需返工':return result
    result['status']='需复核'
    result['action']=' '.join(ADVICE[k] for k in flags)
    if not suggest:return result
    # Offer an existing solution only for the same business and same base.
    # Keep explicit palette and rear parameters. Never rewrite the input.
    from make import INDEX
    fixes={'wealth':'双横符号','funds':'简化菱形','accounts':'重排柱高','travel':'圆角光标'}
    known=INDEX.get(p.get('label')) or INDEX.get(p.get('name'))
    if not known or known['name'] not in fixes or known['shape']!=p.get('shape'):return result
    q={k:v for k,v in p.items() if not k.startswith('glyph')}
    q.update({k:v for k,v in known.items() if k.startswith('glyph') or k=='layout'})
    if build(p,layer='under')!=build(q,layer='under'):return result
    other=examine(q,False)
    if other['issues'] or other['status']=='需返工':return result
    result['candidate']=dict(change=fixes[known['name']],params=q,
                             metrics=other['metrics'],issues=other['issues'])
    return result

def compare_plate(p):
    # Only ordinary circular plates are interchangeable. Keep semantic parts intact.
    if p.get('shape')!='circle' or any(k in p for k in ('layout','offset','back_scale','back_angle')):
        return None
    from make import EFFICIENCY,ASSETS
    controls=json.loads((ASSETS/'contour-controls.json').read_text(encoding='utf-8'))
    if any(build(p,layer='glyph')==build(q,layer='glyph') for q in controls[:2]):
        options=[dict(EFFICIENCY,**{k:p[k] for k in ('palette','name','label') if k in p})]
    else:
        # Never substitute a different mark on the basis of its title.
        options=[dict(p,shape='wide'),dict(p,shape='square')]
    for q in options:
        check=examine(q,suggest=False)
        if check['issues']:continue
        return dict(change='比较矩形前板',params=q,metrics=check['metrics'],issues=[])
    return None

def check_letters(p):
    """Type is evaluated against the screen inset and counters, not the icon area median."""
    from wordmark import layout
    text=p['wordmark']
    letters,width,scale,weight=layout(text)
    m=measure(p)
    if not m:return dict(status='需返工',issues=['图案为空'],action='保留完整名称，检查字形。')
    m['balance_error']=m['optical_delta']
    m['fit']=dict(wordmark=text,width=round((width+weight)*scale,2),stroke=round(weight*scale,3),cap64=round((10+weight)*scale*64/112,2),cap28=round((10+weight)*scale/4,2))
    issues=[]
    if m['outside'] or m['cut']:issues.append('超出前板')
    if min(m['gaps_lrtb'])<7:issues.append('安全边距不足')
    if m['structure_112'][0]<len(letters):issues.append('检查原尺寸字距')
    if m['structure_28'][1]!=m['structure_112']:issues.append('28px 字形细节有损失')
    elif any(v!=m['structure_112'] for v in m['structure_28']):issues.append('28px 受抗锯齿影响')
    if scale*(10+weight)<16:issues.append('小字需配标题')
    return dict(status='需返工' if m['outside'] or m['cut'] else '需复核' if issues else '待看图',
                issues=issues,metrics=m,action='逐字核对名称、大小写、字距与内孔。小尺寸难读时保留全名，配外部标题或增大展示尺寸。')
