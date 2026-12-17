#!/usr/bin/env python3
"""Render a single 112-unit icon. Python 3.9+; PNG requires resvg-py."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path
from xml.sax.saxutils import quoteattr
import _classic as classic
import custom

SHAPES, GLYPHS, PALETTES = classic.SHAPES, classic.GLYPHS, classic.PALETTES
STROKE = classic.STROKE
# Coordinates are local to the source artboard, whose centre is (52,52).
# An offset is applied to the rear only. Bounds below exclude the offset.
PARTS = {
    'folder': ('<rect x="6" y="29" width="92" height="62" rx="12"/>',
               '<path d="M10 24Q10 11 22 11H40C49 11 48 20 57 20H82Q94 20 94 32V68Q94 79 83 79H21Q10 79 10 68Z"/>',
               [6,29,92,62], [10,11,84,68], [52,60], [0,0]),
    'bubble': ('<path d="M25 24H79Q95 24 95 40V69Q95 85 79 85H48L33 96Q29 99 29 94V85H25Q9 85 9 69V40Q9 24 25 24Z"/>',
               '<rect x="12" y="24" width="80" height="56" rx="16"/>',
               [9,24,86,72], [12,24,80,56], [52,54.5], [11,-11]),
    'computer': ('<rect x="7" y="15" width="90" height="65" rx="11"/>',
                 '<path d="M23 37Q23 27 33 27H71Q81 27 81 37V55Q81 65 68 69L64 70V86H74A4 4 0 0 1 74 94H30A4 4 0 0 1 30 86H40V70L36 69Q23 65 23 55Z"/>',
                 [7,15,90,65], [23,27,58,67], [52,47.5], [0,0]),
    'file': (SHAPES['file']['markup'], '<rect x="20" y="14" width="64" height="80" rx="10"/>',
             [18,10,68,84], [20,14,64,80], [52,55], [11,-10]),
    'lock': ('<rect x="12" y="38" width="80" height="59" rx="13"/>',
             SHAPES['lock']['back_markup'], [12,38,80,59], [28,6,48,78], [52,67.5], [0,0]),
    'magnifier': ('<circle cx="52" cy="52" r="39"/>',
                  '<path d="M25 25A28 28 0 0 1 73 45L73 59L99 85A10 10 0 0 1 85 99L59 73H45A28 28 0 0 1 25 25Z"/>',
                  [13,13,78,78], [17,17,85,85], [52,52], [0,0]),
    'gem': (SHAPES['gem']['markup'],SHAPES['gem']['back_markup'],
            [6,11,92,82],[19,14,97,76],[52,43],[-9,2]),
    'wide': ('<rect x="6" y="20" width="92" height="64" rx="11"/>',
             '<rect x="9" y="20" width="86" height="62" rx="11"/>',
             [6,20,92,64],[9,20,86,62],[52,52],[9,-12]),
}
OFFSETS = {'shield':(9,7),'circle':(8,-7),'assetLocation':(8,-5),
           'assetUser':(6,-4),'assetStar':(7,-5),'diamond':(6,-6),
           'bookmarkFigma':(8,-7),'assetHeart':(7,-8),'assetHome':(8,-9),'assetPentagon':(9,-10)}
BOUNDS = {'circle':(6.64,6.64,90.72,90.72),'diamond':(5,5,94,94),'hex':(13,7,78,90)}
WHITE = '#FFFFFF'

def mix(a,b,t):
    return '#' + ''.join(f'{round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02x}' for i in (1,3,5))

def gradient(name, stops, attrs='x2="1" y2="1"', kind='linearGradient'):
    data = ''.join(f'<stop offset="{loc}" stop-color="{col}" stop-opacity="{alpha}"/>' for loc,col,alpha in stops)
    return f'<{kind} id="{name}" {attrs}>{data}</{kind}>'

def foreground(p, center, size, safe):
    if 'wordmark' in p:
        from wordmark import draw
        return draw(p['wordmark'],center)
    key = p.get('glyph')
    cx,cy = center[0]+p.get('glyph_x',0), center[1]+p.get('glyph_y',0)
    factor = p.get('glyph_scale',100)/100
    if p.get('shape')=='custom' and (key or p.get('glyph_path')) and min(*safe,.43*min(size))<=STROKE:
        raise ValueError('自绘前板可用面积太小，请调整轮廓与图案')
    if key == 'ai' and p.get('shape') != 'assetCloud':
        # Keep letter spacing and counters when reducing the two-letter lockup.
        max_w = min(.59*size[0], safe[0])
        max_h = min(.59*size[1], safe[1])
        old_width = min(max_w, (max_h-STROKE)*20/18.82+STROKE)
        width = min(38, old_width*.81, .45*size[0]) * factor
        weight = min(5.6, max(3.8, .15*width))
        unit = (width-weight)/20
        return (f'<g transform="translate({cx:.3f} {cy:.3f}) scale({unit:.6f})" '
                f'fill="none" stroke="white" stroke-width="{weight/unit:.5f}" '
                'stroke-linecap="round" stroke-linejoin="round">'
                '<path d="M-10 8L-3.6 -8L2.8 8M-7.65 2.7H.45M10 -8V8"/></g>')
    if p.get('layout') in ('layers','wallet') and key=='line':
        angle,length=(33,16) if p['layout']=='layers' else (0,20)
        r=length*factor/2
        return (f'<path transform="translate({cx} {cy}) rotate({angle})" d="M{-r} 0H{r}" '
                'stroke="white" stroke-width="6.4" stroke-linecap="round"/>')
    if p.get('layout')=='settings' and key=='dot':factor*=.78
    if key == 'dot':
        return f'<circle cx="{cx}" cy="{cy}" r="{min(size)*.148*factor}" fill="white"/>'
    if key == 'dots':
        spread = min(size[0]*.21,(safe[0]-9.6)/2)*factor
        return ''.join(f'<circle cx="{cx+i*spread}" cy="{cy}" r="4.8" fill="white"/>' for i in (-1,0,1))
    if key:
        g = GLYPHS[key]
        x,y,r,b = g['bbox']
        w,h = r-x,b-y
        solid = g['type']=='solid'
        markup = g['markup']
        if p.get('style','flat')=='flat':
            if key=='figmaChecklist':
                markup='<path d="M2 7H6.5M13.5 6.5L16.5 9.5L22 3.5M2 18.5H6.5M13.5 18L16.5 21L22 15"/>'
            if key=='question':
                markup='<path d="M5.4 7.5C5.6 4 8.4 2 12 2C16 2 18.6 4.2 18.6 7.3C18.6 10.5 12 10.2 12 12.6M12 21.99V22"/>'
            if key=='figmaStock':
                x,y,w,h=2,2,20,20
                markup=('<path d="M5.6 4.73V22M18.4 2V19.27"/>'
                        '<rect fill="white" x="3.25" y="11" width="4.7" height="4" rx=".8"/>'
                        '<rect fill="white" x="16.05" y="6.5" width="4.7" height="7.5" rx=".8"/>')
        if key=='bars':
            x,y,w,h=2,2,20,20
            markup='<path d="M2 22V15M12 22V9M22 22V2"/>'
    elif p.get('glyph_path'):
        x,y,w,h = p['glyph_box']
        solid = p.get('glyph_solid',False)
        markup = '<path d='+quoteattr(p['glyph_path'])+'/>'
    else:
        return ''
    edge = 0 if solid else STROKE
    # Account for the two rounded ends; cap tall, dense and solid glyphs separately.
    ratio = .47 if solid else .535
    if key in ('bars','list','figmaStock','figmaChecklist','ai'): ratio=.59
    if key=='line': ratio=.43
    if key=='play' and p.get('shape')=='wide' and p.get('style','flat')=='flat':
        ratio=.452
    if p.get('style','flat')=='flat':
        if key=='question' and p.get('shape')=='assetTriangle':
            safe=[safe[0],35]
            cy -= 2
        if key=='clockHands' and p.get('shape')=='assetHeart':
            factor *= .87
    sx = (min(safe[0],ratio*size[0])-edge)/w if w else math.inf
    sy = (min(safe[1],ratio*size[1])-edge)/h if h else math.inf
    scale = min(sx,sy)*factor
    if key=='play':
        camera = p.get('shape')=='wide' and p.get('style','flat')=='flat'
        cx += w*scale*(.128 if camera else .075)
    if key=='check': cy += 1
    if key=='bars': cx -= 1.5; cy -= 1
    if key=='clockHands':
        # Only a circular plate needs the hand joint at the dial centre.
        if p.get('shape') in SPECIAL and p['shape']!='ball':
            cx += w*scale*.13
            cy -= h*scale*.045
        else:
            cx += w*scale*.50
            cy -= h*scale*.1665
    if key=='starFive': cy -= 1
    return (f'<g transform="translate({cx:.3f} {cy:.3f}) scale({scale:.5f}) translate({-x-w/2:.4f} {-y-h/2:.4f})" '
            f'fill="{"white" if solid else "none"}" stroke="{"none" if solid else "white"}" '
            f'stroke-width="{edge/scale:.5f}" stroke-linecap="round" stroke-linejoin="round">{markup}</g>')

# Rear strategy is independent of the mark and palette. Offsets use local artboard units.
# Each tuple gives the design role, translation, scale percent and clockwise angle.
REARS = {
    'gem': ('右下切面',(-9,6),100,0),
    'assetLocation': ('保留针尖',(10,0),95,0),
    'assetDiamond': ('上下叠层',(0,27),100,0),
    'diamond': ('上下叠层',(0,18),100,0),
    'wallet': ('斜插卡片',(1,-18),100,-20),
    'hex': ('右下小面',(21,13),72,0),
    'assetHome': ('顺屋脊露右侧',(10,-4),100,0),
    'assetPentagon': ('避开左斜边',(10,-4),100,0),
    'assetStar': ('避开左星角',(11,-4),91,0),
    'assetCloud': ('沿右侧云瓣',(10,-6),96,0),
    'assetUser': ('头肩同向',(8,-2),96,0),
}
LAYOUTS={'wallet':('wide','line'),'layers':('assetDiamond','line'),'settings':('hex','dot')}

# Dedicated flat silhouettes stay outside the generic 26-shape matrix.
SPECIAL = json.loads((Path(__file__).resolve().parents[1]/'assets/special-shapes.json').read_text(encoding='utf-8'))
for key, spec in SPECIAL.items():
    PARTS[key] = (spec['front'],spec['back'],spec['bbox'],spec['rear_box'],spec['center'],[0,0])
    REARS[key] = (spec['role'],(0,0),100,0)

def rear_key(p):
    return 'wallet' if p.get('layout')=='wallet' else p.get('shape','square')

def rear_transform(back, box, percent, angle):
    if percent==100 and angle==0:return back,box
    x,y,w,h=box
    cx,cy=x+w/2,y+h/2
    k=percent/100
    a=math.radians(angle)
    c,s=abs(math.cos(a)),abs(math.sin(a))
    rw,rh=k*(w*c+h*s),k*(h*c+w*s)
    transform=f'translate({cx} {cy}) rotate({angle}) scale({k}) translate({-cx} {-cy})'
    return f'<g transform="{transform}">{back}</g>',(cx-rw/2,cy-rh/2,rw,rh)

def validate(p):
    if 'wordmark' in p:
        from wordmark import validate as check_word
        check_word(p['wordmark'])
        if p.get('shape')!='computer' or p.get('style','flat')!='flat' or any(k.startswith('glyph') for k in p):
            raise ValueError('wordmark needs flat computer without any glyph fields')
    allowed = {'wordmark','layout','back_scale','back_angle','shape','glyph','glyph_path','glyph_box','glyph_solid','palette','offset','glyph_x','glyph_y','glyph_scale','style','name','label'}
    if p.get('shape')=='custom':
        allowed=allowed | custom.FIELDS
    if set(p)-allowed: raise ValueError('Unknown fields: '+str(sorted(set(p)-allowed)))
    if p.get('shape') in SPECIAL:
        if p.get('style','flat')!='flat': raise ValueError('Special shapes require flat')
    elif p.get('shape')!='custom' and p.get('shape','square') not in SHAPES: raise ValueError('Invalid shape')
    if p.get('glyph') and p['glyph'] not in GLYPHS and not (p['glyph']=='dot' and p.get('style')!='classic'): raise ValueError('Invalid glyph')
    if p.get('style','flat') not in ('flat','frost','classic'): raise ValueError('Invalid style')
    def valid(v,lo,hi): return type(v) in (float,int) and lo<=v<=hi
    flat=p.get('style','flat')=='flat'
    limit=32 if flat else 16
    if not flat and {'back_scale','back_angle','layout'} & p.keys():
        raise ValueError('layout, back_scale and back_angle require flat')
    if 'layout' in p and (p['layout'] not in LAYOUTS or LAYOUTS[p['layout']][0]!=p.get('shape')):
        raise ValueError('layout requires its matching shape')
    if not valid(p.get('back_scale',100),55,110) or not valid(p.get('back_angle',0),-35,35):
        raise ValueError('back_scale 55..110, back_angle ±35')
    offset = p.get('offset',[0,0])
    if not isinstance(offset,(list,tuple)) or len(offset)!=2 or not all(valid(v,-limit,limit) for v in offset):
        raise ValueError(f'offset must be [dx,dy], each within ±{limit}')
    if not all(valid(p.get(k,0),-16,16) for k in ('glyph_x','glyph_y')) or not valid(p.get('glyph_scale',100),50,140):
        raise ValueError('glyph_x/y ±16, glyph_scale 50..140')
    if ('glyph_box' in p or 'glyph_solid' in p) and not p.get('glyph_path'):
        raise ValueError('glyph_box and glyph_solid require glyph_path')
    if p.get('glyph_path'):
        if p.get('glyph') or not re.fullmatch(r'\s*[Mm][MLHVCSQTAZmlhvcsqtaz0-9eE.,+\s-]+',p['glyph_path']):
            raise ValueError('Supply one glyph or one SVG path')
        if p.get('style')=='classic' and 0 in p.get('glyph_box',[])[2:]:
            raise ValueError('classic needs nonzero custom dimensions')
        box=p.get('glyph_box',[])
        if len(box)!=4 or not all(valid(v,-1e5,1e5) for v in box) or min(box[2:])<0 or max(box[2:])==0:
            raise ValueError('glyph_box requires [x,y,width,height]')
    if p.get('style')=='classic' and (p.get('glyph_solid') or p.get('palette','blue') not in PALETTES):
        raise ValueError('classic uses built-in palettes and stroked custom paths')

    if p.get('shape')=='custom':return custom.geometry(p)

# Match the source family at 112 units, leaving optical centres and boxes alone.
FLAT_RADII = {'square':7, 'wide':7, 'tall':7, 'folder':7, 'file':7,
              'computer':6.5, 'lock':6, 'bubble':8.4}

def flat_corners(shape, front, back):
    if shape not in FLAT_RADII:
        return front, back
    radius = FLAT_RADII[shape]
    def panel(markup):
        if not markup.startswith('<rect '):
            return markup
        return re.sub(r'rx="[0-9.]+"', f'rx="{radius}"', markup)
    front, back = panel(front), panel(back)
    if shape == 'folder':
        back = ('<path d="M10 18A7 7 0 0 1 17 11H40C49 11 48 20 57 20H87'
                'A7 7 0 0 1 94 27V72A7 7 0 0 1 87 79H17A7 7 0 0 1 10 72Z"/>')
    elif shape == 'bubble':
        front = ('<path d="M17.4 24H86.6A8.4 8.4 0 0 1 95 32.4V76.6'
                 'A8.4 8.4 0 0 1 86.6 85H48L33 96Q29 99 29 94V85H17.4'
                 'A8.4 8.4 0 0 1 9 76.6V32.4A8.4 8.4 0 0 1 17.4 24Z"/>')
    return front, back

def build(p, *, layer="all"):
    spec=validate(p)
    if p.get('style')=='classic':
        if layer!='all': raise ValueError("Diagnostic layers require flat or frost")
        return classic.build(p)
    k = p.get('shape','square')
    s = spec if k=='custom' else (SPECIAL[k] if k in SPECIAL else SHAPES[k])
    flat = p.get('style','flat') == 'flat'
    camera = k == 'wide' and p.get('glyph') == 'play'
    camera = camera and p.get('layout')!='wallet'
    photo = flat and camera
    palette = p.get('palette','cameraBlue' if photo else 'blue')
    if palette=='cameraBlue':
        if not photo: raise ValueError('cameraBlue requires flat wide + play')
        light,mid,base='#E5F2FF','#AFD3FF','#3B98FF'
    elif palette in PALETTES: light,mid,base = PALETTES[palette]
    elif isinstance(palette,str) and re.fullmatch('#[0-9a-fA-F]{6}',palette):
        base=palette
        light,mid=mix(base,WHITE,.85),mix(base,WHITE,.36)
    else: raise ValueError('Expected a palette name or #RRGGBB')
    layout=p.get('layout')
    if k=='custom':
        geo,back=s['front'],s['back']
        box,bbox,center,offset=s['bbox'],s['rear_box'],s['center'],[0,0]
    elif layout=='wallet':
        geo='<rect x="7" y="22" width="90" height="60" rx="7"/>'
        back='<rect x="14" y="29" width="76" height="46" rx="6"/>'
        box,bbox,center,offset=[7,22,90,60],[14,29,76,46],[52,52],[0,0]
        if p.get('glyph')=='line':center=[72,52]
    elif flat and k=='assetDiamond':
        geo=back=('<path d="M47 19.7Q52 16.5 57 19.7L95.6 45.1Q105.6 52 95.6 58.9'
                  'L57 84.3Q52 87.5 47 84.3L8.4 58.9Q-1.6 52 8.4 45.1Z"/>')
        box=bbox=[3.4,18.1,97.2,67.8]
        center=[64,43] if layout=='layers' and p.get('glyph')=='line' else [52,52]
        offset=[0,0]
    elif photo:
        # Reference proportions in the 112-unit frame. The lens meets most of the body height.
        geo='<rect x="6.5" y="19.25" width="79" height="73.5" rx="7"/>'
        back=('<path d="M64 47L95.1 28.55C99.7 25.85 105.5 29.18 105.5 34.61'
              'V78C105.5 83.44 99.7 86.78 95.1 84.08L64 65.6Z"/>')
        box,bbox,center,offset=[6.5,19.25,79,73.5],[64,27.55,41.5,57.5],[46,56],[0,0]
    elif flat and k == 'computer':
        # Retain the optically aligned screen and fit the original triangular base to its lower edge.
        geo,_,box,_,center,offset = PARTS[k]
        back=('<g transform="translate(52 80) scale(1.08) translate(-52 -81.116474)">'
              + s['back_markup'] + '</g>')
        bbox=[14.4,22.9,75.2,74.4]
    elif camera:
        geo='<rect x="14" y="19" width="76" height="66" rx="13"/>'
        back='<path d="M37 39Q37 31 45 31H70L100 19Q111 15 111 26V78Q111 89 100 85L70 73H45Q37 73 37 65Z"/>'
        box,bbox,center,offset=[14,19,76,66],[37,18,74,68],[52,52],[0,0]
    elif k in PARTS:
        geo,back,box,bbox,center,offset = PARTS[k]
    else:
        geo = back = s['markup']
        if p.get('style')=='frost':
            geo = back = geo.replace('rx="7"', 'rx="12"')
        box = bbox = BOUNDS.get(k,s['bbox'])
        center = [52,47] if k=='assetLocation' else s['center']
        offset = OFFSETS.get(k,(9,-9))
    if p.get('style','flat') == 'flat':
        geo,back = flat_corners(k, geo, back)
        role,offset,percent,angle=REARS.get(rear_key(p),('独立部件' if k in PARTS else '错位叠放',offset,100,0))
        if k=='custom':role=s['role']
        percent=p.get('back_scale',percent)
        angle=p.get('back_angle',angle)
        back,bbox=rear_transform(back,bbox,percent,angle)
        if layer=='layout':
            return dict(role=role,offset=list(p.get('offset',offset)),back_scale=percent,back_angle=angle)
    x,y,w,h = box
    bx,by,bw,bh = bbox
    dx,dy = p.get('offset',offset)
    left,top=min(x,bx+dx),min(y,by+dy)
    width,height=max(x+w,bx+bw+dx)-left,max(y+h,by+bh+dy)-top
    scale=min(s.get('shape_scale',1) if k not in PARTS else s.get('unit',1),102/width,102/height)
    mx,my=left+width/2,top+height/2
    if photo: my -= 1 / scale
    cx,cy=[56+(v-m)*scale for v,m in zip(center,(mx,my))]
    # The account handle is low on the lid. Content belongs near its area centroid.
    if k=='accountCover' and p.get('glyph')!='line':
        cy -= .85*scale
    if layer=="anchor": return (cx, cy)
    if 'detail' in s and p.get('glyph')=='line':
        # Keep a raised highlight or lower handle at its source anchor, including the cap angle.
        factor = scale*p.get('glyph_scale',100)/100
        gx,gy=cx+p.get('glyph_x',0),cy+p.get('glyph_y',0)
        glyph=(f'<g transform="translate({gx} {gy}) scale({factor}) translate({-center[0]} {-center[1]})" '
               f'fill="white">{s["detail"]}</g>')
    else:
        glyph=foreground(p,(cx,cy),(w*scale,h*scale),[v*scale for v in s['safe_box']])
    transform = f'translate(56 56) scale({scale}) translate({-mx} {-my})'
    if layer!='all':
        plate=f'<g transform="{transform}">{geo}</g>'
        rear=f'<g transform="{transform}"><g transform="translate({dx} {dy})">{back}</g></g>'
        part={'front':plate,'rear':rear,'glyph':glyph,'silhouette':rear+plate,'under':''}[layer]
        if layer!='under':
            return f'<svg xmlns="http://www.w3.org/2000/svg" width="112" height="112" viewBox="0 0 112 112">{part}</svg>'
        glyph=''
    if palette=='cameraBlue':
        # Calibrated on white. Preserve slight transmission on dark UI surfaces.
        body = gradient('body',[(0,'#A6CDFF',.96),(.20,'#AFD3FF',.96),
                       (.38,'#C0DDFF',.94),(.57,'#D2E7FF',.92),
                       (.80,'#DFEFFF',.90),(1,'#E2F1FF',.90)],
                       'cx="1.18" cy=".5" r="1.09" gradientTransform="translate(0 .5) scale(1 .84) translate(0 -.5)"',
                       'radialGradient')
        lens = gradient('lens',[(0,base,1),(1,'#44ACFF',1)],
                        'gradientUnits="userSpaceOnUse" x1="85.5" x2="105.5" y1="0" y2="0"')
        return unique_ids(f'''<svg xmlns="http://www.w3.org/2000/svg" width="112" height="112" viewBox="0 0 112 112">
<defs>{body}{lens}<mask id="outside" maskUnits="userSpaceOnUse" x="-32" y="-32" width="176" height="176">
<rect x="-32" y="-32" width="176" height="176" fill="white"/><g fill="black">{geo}</g></mask></defs>
<g transform="{transform}"><g mask="url(#outside)"><g transform="translate({dx} {dy})" fill="url(#lens)">{back}</g></g>
<g fill="url(#body)" stroke="white" stroke-opacity=".25" stroke-width="1">{geo}</g></g>{glyph}</svg>''')
    if 'gradient' in s and 'palette' not in p:
        return component_glass(s,geo,back,transform,dx,dy,glyph)
    # Stroke in source coordinates; some asset paths have their own local transform.
    inner=re.search(r'scale\(([\d.]+)',geo)
    unit=1/(scale*(float(inner[1]) if inner else 1))
    if p.get('style','flat') == 'flat':
        svg = classic.paint(geo, back, dx, dy, light, mid, base, glyph,
                            f'<g transform="{transform}">', '</g>{glyph}', rim=round(unit,5))
        return unique_ids(svg)
    deep=mix(base,'#09154B',.39)
    # Keep the bright accent at the edge and a deeper hue under the white mark.
    ink=mix(base,'#122250',.20 if palette in ('mint','cyan','peach','pink','gold','gray') else .10)
    if palette in ('peach','gold'):
        if palette=='peach':
            mid=mix(mid,'#FF812B',.45)
            base=mix(base,'#F85A07',.42)
        ink=mix(base,'#CE4C09',.40)
        deep=mix(base,'#AD4000',.56)
    gradients = [
        gradient('back',[(0,mix(mid,base,.30),1),(.35,base,1),(1,deep,1)],'x1=".05" y1="0" x2=".88" y2="1"'),
        gradient('tint',[(0,light,.81),(.32,mid,.63),(.58,ink,.39),(.90,mid,.83),(1,light,.82)]),
        gradient('rim',[(0,WHITE,1),(.34,WHITE,.82),(.58,WHITE,.46),(.82,WHITE,.57),(1,WHITE,.94)]),
        gradient('glow',[(0,WHITE,.66),(.52,light,.22),(1,light,0)],'cx=".02" cy=".92" r=".54"','radialGradient'),
        gradient('light',[(0,WHITE,.62),(.50,WHITE,.07),(1,WHITE,0)],'cx=".09" cy="0" r=".65"','radialGradient'),
    ]
    rect=f'x="{x-1}" y="{y-1}" width="{w+2}" height="{h+2}"'
    area='x="-45" y="-45" width="210" height="210"'
    defs=''.join(gradients)+f'<clipPath id="cut">{geo}</clipPath>'
    defs+=f'<mask id="outside" maskUnits="userSpaceOnUse" {area}><rect {area} fill="white"/><g fill="black">{geo}</g></mask>'
    for name,sigma in [('frost',7),('soft',2.5),('contact',1.45)]:
        defs+=f'<filter id="{name}" filterUnits="userSpaceOnUse" {area} color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="{sigma}"/></filter>'
    rear=f'<g transform="translate({dx} {dy})" fill="url(#back)">{back}</g>'
    edge=f'<g fill="none" stroke-linejoin="round" stroke="url(#rim)" stroke-width="{1.55*unit:.4f}">{geo}</g>'
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="112" height="112" viewBox="0 0 112 112">
<defs>{defs}</defs>
<g transform="{transform}">
<g mask="url(#outside)">{rear}</g>
<g transform="translate(0 2)" opacity=".14" fill="{deep}" filter="url(#soft)">{geo}</g>
<g clip-path="url(#cut)">
<rect {rect} fill="{ink}" opacity=".40"/>
<g filter="url(#frost)">{rear}</g>
<rect {rect} fill="url(#tint)"/>
<rect {rect} fill="url(#glow)"/>
<rect {rect} fill="url(#light)"/>
<g fill="none" stroke="white" stroke-width="{5*unit:.4f}" opacity=".35" filter="url(#soft)">{geo}</g>
</g>{edge}</g>
<g transform="translate(0 1.3)" opacity=".26" filter="url(#contact)" style="color:{deep}">{glyph.replace('white',deep)}</g>
{glyph}</svg>'''
    return unique_ids(svg)

def component_glass(spec,front,back,transform,dx,dy,glyph):
    """Portable approximation of the source backdrop blur over a transparent canvas."""
    x1,y1,x2,y2,a,b = spec['gradient']
    tint=gradient('back',[(0,a,1),(1,b,1)],
                  f'gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"')
    rear=f'<g fill="url(#back)" transform="translate({dx} {dy})">{back}</g>'
    area='x="-80" y="-80" width="240" height="240"'
    return unique_ids(f"""<svg xmlns="http://www.w3.org/2000/svg" width="112" height="112" viewBox="0 0 112 112">
<defs>{tint}<clipPath id="face">{front}</clipPath>
<mask id="outside" maskUnits="userSpaceOnUse" {area}><rect {area} fill="white"/><g fill="black">{front}</g></mask>
<filter id="blur" filterUnits="userSpaceOnUse" {area} color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="13.59"/></filter></defs>
<g transform="{transform}"><g mask="url(#outside)">{rear}</g>
<g clip-path="url(#face)"><g filter="url(#blur)">{rear}</g></g>
<g fill="#BDDEFF" fill-opacity=".4" stroke="white" stroke-opacity=".2" stroke-width="1">{front}</g></g>{glyph}</svg>""")

def unique_ids(svg):
    # Prevent paint-server collisions when a set is inlined into one page.
    prefix='i'+hashlib.sha1(svg.encode()).hexdigest()[:10]+'-'
    return svg.replace('id="','id="'+prefix).replace('url(#','url(#'+prefix)

def component_svg(svg):
    """Set the intrinsic size only. Paths and the canonical 112-unit viewBox stay intact."""
    return svg.replace('width="112" height="112"', 'width="64" height="64"', 1)

def raster(svg,size):
    import resvg_py
    if not 1<=size<=4096: raise ValueError('size must be 1..4096')
    return bytes(resvg_py.svg_to_bytes(svg_string=svg,width=size,height=size))

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('params',type=Path)
    cli.add_argument('svg',type=Path)
    cli.add_argument('--png',type=Path)
    cli.add_argument('--size',type=int,default=64)
    args=cli.parse_args()
    svg=component_svg(build(json.loads(args.params.read_text(encoding='utf-8'))))
    args.svg.write_text(svg,encoding='utf-8')
    if args.png: args.png.write_bytes(raster(svg,args.size))
