"""Compare the complete silhouette, including negative space, independently of the mark."""
import math
from functools import lru_cache
from PIL import ImageChops, ImageOps
from render import build, SPECIAL
from visual import bitmap, topology

def boundary(alpha):
    # Four-direction Crofton approximation, normalized for scale.
    mask=ImageOps.expand(alpha.point(lambda a:255 if a>=128 else 0),1)
    area=mask.histogram()[255]
    def changes(x,y):
        return ImageChops.difference(mask,ImageChops.offset(mask,x,y)).histogram()[255]
    length=math.pi/8*(changes(1,0)+changes(0,1)+(changes(1,1)+changes(1,-1))/math.sqrt(2))
    return round(length/math.sqrt(max(area,1)),2)

@lru_cache(maxsize=128)
def inspect_outline(svg):
    alpha=bitmap(svg,112).getchannel('A')
    base=topology(alpha,128)
    result={'complexity':boundary(alpha),'structure_112':base,'issues':[]}
    for n in (64,56,28):
        small=bitmap(svg,n).getchannel('A')
        readings=[topology(small,t) for t in (96,128,160)]
        result['structure_'+str(n)]=readings
        if readings[1]!=base:
            result['issues'].append(f'{n}px 外轮廓断开或合并' if readings[1][0]!=base[0] else f'{n}px 透明间隙变化')
        elif any(r!=base for r in readings):
            result['issues'].append(f'{n}px 轮廓对抗锯齿敏感')
    return result

def check_outline(p):
    # Source glass at 40% opacity can cross the 50% threshold within a solid panel.
    layer='silhouette' if 'gradient' in SPECIAL.get(p.get('shape'),{}) else 'under'
    return inspect_outline(build(p,layer=layer))

def outline_hint(metrics):
    flags=list(metrics['issues'])
    if metrics['complexity']>5.6:
        flags.append('外轮廓繁复')
    return flags
