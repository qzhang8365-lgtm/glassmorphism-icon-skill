"""Check whether the actual ink can fit the face without losing optical balance."""
import math
from functools import lru_cache
from PIL import ImageChops, ImageDraw
from render import build, SPECIAL
from visual import bitmap, edge_points

@lru_cache(maxsize=48)
def inset(front, radius):
    # Exclude a disk at every contour pixel. Concave cuts remain excluded.
    face=bitmap(front,224).getchannel('A').point(lambda a:255 if a>=128 else 0)
    draw=ImageDraw.Draw(face)
    for x,y in edge_points(front):
        draw.ellipse((x-radius,y-radius,x+radius,y+radius),0)
    return face

def positions(p,m):
    # Probe 0.5 px translations of the unchanged mark over its entire balanced region.
    unit=m['unit']
    radius=round(unit*.17*2)
    tolerance=round(unit*.03,2)
    limit=tolerance*2
    x,y=[v*2 for v in m['balance_error']]
    choices=[]
    for dx in range(math.ceil(-x-limit),math.floor(-x+limit)+1):
        for dy in range(math.ceil(-y-limit),math.floor(-y+limit)+1):
            error=math.hypot(x+dx,y+dy)
            if error>limit:continue
            if abs(p.get('glyph_x',0)+dx/2)>16 or abs(p.get('glyph_y',0)+dy/2)>16:continue
            choices.append((error,dx,dy))
    valid=[]
    if m['front_gap']>=radius/2+1 and math.hypot(x,y)<=limit:
        return None
    safe=inset(build(p,layer='front'),radius-1)
    ink=bitmap(build(p,layer='glyph'),224).getchannel('A').point(lambda a:255 if a>=128 else 0)
    if not ink.getbbox():return None
    left,top,right,bottom=ink.getbbox()
    for error,dx,dy in sorted(choices):
        if min(left+dx,top+dy,224-right-dx,224-bottom-dy)<0:continue
        if not ImageChops.subtract(ImageChops.offset(ink,dx,dy),safe).getbbox():
            valid.append((dx/2,dy/2))
    return dict(gap_target=radius/2,balance_limit=tolerance,probes=len(choices),fits=len(valid),
                shift=valid[0] if valid else None,original=(0,0) in valid)

def check_choice(p,result,suggest):
    from make import EXTENDED, INDEX
    from visual import examine
    m=result.get('metrics')
    if not m or p.get('shape') not in SPECIAL or m['cut'] or m['outside']:return result
    base=next((a for a in EXTENDED if a['shape']==p['shape']),None)
    # Object details have a different anchor. Their own baseline checks still run.
    if not base or (base.get('glyph') and base.get('glyph')==p.get('glyph')) or (
        base.get('glyph_path') and base['glyph_path']==p.get('glyph_path')):return result
    test=positions(p,m)
    if test is None:return result
    m['placement']=test
    if test['original']:return result
    result.pop('candidate',None)
    if result['status']!='需返工':result['status']='需复核'
    if test['fits']:
        result['issues'].append('复核前板留白')
        result['action']='有位置能同时留出边距和保持平衡。先看移动后的笔画和小图。 '+result['action']
        dx,dy=test['shift']
        q=dict(p,glyph_x=p.get('glyph_x',0)+dx,glyph_y=p.get('glyph_y',0)+dy)
        change='平移'
    else:
        result['issues'].append('建议另选图案')
        result['action']='在平衡范围内未找到留白充足的位置。停止微调，比较更贴合前板的简洁标记。若当前符号是必需信息，保留符号并另选底板。'
        # The reference detail is an option only for the original subject.
        label=p.get('label')
        if label and INDEX.get(label)!=base:return result
        q={k:v for k,v in p.items() if not k.startswith('glyph')}
        q.update({k:v for k,v in base.items() if k.startswith('glyph')})
        change='换图案对照'
    if not suggest or result['status']=='需返工':return result
    other=examine(q,False)
    if other['issues'] or other['status']=='需返工':return result
    if build(p,layer='under')!=build(q,layer='under'):return result
    result['candidate']=dict(change=change,params=q,metrics=other['metrics'],issues=[])
    return result
