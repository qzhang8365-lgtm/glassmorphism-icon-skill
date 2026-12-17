"""Regression tests for plate and foreground geometry."""
from copy import deepcopy
import json
from make import ASSETS,CATALOG,select
from visual import examine
from contour import ADVICE
from render import build,PALETTES

def check(ok,case):
    if not ok:raise ValueError(case)

def run():
    original,centred,rect=json.loads((ASSETS/'contour-controls.json').read_text(encoding='utf-8'))
    default=select(['效能管理'])[0]
    check(default==select(['efficiency'])[0] and default['shape']=='wide','recipe')
    check(build(default)==build(rect),'wrong final')
    for p,issue in [(original,'内外圆心错位'),(centred,'同心后重心偏移')]:
        for pal in PALETTES:
            copy=dict(p,name='control',label='其他名称',palette=pal)
            before=deepcopy(copy)
            result=examine(copy)
            check(copy==before and issue in result['issues'],issue)
            arc=result['metrics']['fit']['arc']
            if p==original:check(abs(arc['dy']-6.18)<.3 and '偏心' not in result['issues'],'missed offset')
            else:check(arc['distance']<.35 and '偏心' in result['issues'],'missed optical shift')
            q=result['candidate']['params']
            check(build(q)==build(dict(default,palette=pal)) and not examine(q,False)['issues'],'candidate')
    m=examine(rect)['metrics']
    check(m['gaps_lrtb']==[23,23,15,15] and m['structure_28']==[[2,0]]*3,'gauge clearance')
    for d in ['M2 12A10 10 0 0 1 22 12','M2 12C2 6.48 6.48 2 12 2C17.52 2 22 6.48 22 12']:
        p=dict(shape='circle',glyph_path=d,glyph_box=[2,2,20,10])
        result=examine(p)
        check('内外圆心错位' in result['issues'] and result['candidate']['params']['glyph_path']==d,'independent arc')
        check('candidate' not in examine(dict(p,offset=[8,-7])),'custom rear')
    samples=[
        (dict(shape='wide',glyph_path='M2 10L22 13',glyph_box=[2,10,20,3],glyph_scale=130),dict(glyph_y=13)),
        (dict(shape='diamond',glyph_path='M2 2L22 22',glyph_box=[2,2,20,20]),dict(glyph_y=16,glyph_x=-16))]
    for p,offset in samples:
        check('相近边线干扰' not in examine(p)['issues'],'healthy gap')
        check('相近边线干扰' in examine(dict(p,**offset))['issues'],'missed edge')
    for shape,d in [('circle','M2 12A10 10 0 1 0 22 12A10 10 0 1 0 2 12Z'),('square','M2 2H22V22H2Z')]:
        result=examine(dict(shape=shape,glyph_path=d,glyph_box=[2,2,20,20]))
        check('内外轮廓重复' in result['issues'] and 'candidate' not in result,'nested frame')
    for p in CATALOG:
        check(not set(ADVICE).intersection(examine(p,False)['issues']),p['name'])
    print('Contour tests passed:',len(CATALOG),'presets, 20 palette controls, independent arcs, custom rears, sloped edges and nested frames')

if __name__=='__main__':run()
