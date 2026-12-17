"""Regression checks for geometry-based decisions, including unfamiliar combinations."""
from collections import Counter
from render import SHAPES,GLYPHS,build
from visual import examine,reference_data,measure,ROOT
from make import RECIPES,CLOUD_AI,COMPOSITES
import json

def check(condition,message):
    if not condition: raise ValueError(message)

def run():
    for p,row in zip(RECIPES+[CLOUD_AI]+COMPOSITES,reference_data()):
        current=measure(p)
        check(p['name']==row['name'] and abs(current['ink_pct']-row['m']['ink_pct'])<.2 and
              current['structure_112']==row['m']['structure_112'],'reference changed: '+p['name'])
    close={'shape':'square','glyph_path':'M8 2V22M12 2V22M16 2V22','glyph_box':[8,2,8,20]}
    apart={'shape':'square','glyph_path':'M4 2V22M12 2V22M20 2V22','glyph_box':[4,2,16,20]}
    a,b=examine(close),examine(apart)
    check(abs(a['metrics']['ink_pct']-b['metrics']['ink_pct'])<.1,'equal-area control')
    check('细节粘连' in a['issues'] and '细节粘连' not in b['issues'],'spacing')
    check(a.get('candidate',{}).get('change')=='重排笔画','spacing repair')
    cloud=examine(dict(shape='assetCloud',glyph='figmaLines'))
    check(cloud['metrics']['structure_28']==[[3,0]]*3 and '细节粘连' not in cloud['issues'],'new cloud spacing')
    cloud=examine(dict(shape='assetCloud',glyph='figmaLines',offset=[9,-9],back_scale=100))
    check('细节粘连' in cloud['issues'],'old cloud spacing')
    check(cloud['candidate']['metrics']['structure_28']==[[3,0]]*3,'three bars intact')
    shifted=examine(dict(shape='bookmarkFigma',glyph='trend',glyph_x=5,glyph_y=-3))
    check(shifted['candidate']['change']=='平移' and '偏心' not in shifted['candidate']['issues'],'balance')
    check('偏心' not in examine(dict(shape='circle',glyph='clockHands'))['issues'],'clock anchor')
    dense=examine(dict(shape='square',glyph_path='M2 3V21M6 3V21M10 3V21M14 3V21M18 3V21M22 3V21',glyph_box=[2,3,20,18]))
    check('结构过密' in dense['issues'] and not dense.get('candidate'),'no blind shrinking')
    check(examine(dict(shape='assetStar',glyph='list',glyph_x=16,glyph_y=16,glyph_scale=140))['status']=='需返工','overflow')
    check(examine(dict(shape='wide',glyph='starFive',glyph_scale=135))['candidate']['change']=='调整占比','weight')
    from make import select
    handle=select(['会议室管理平台'])[0]
    check(not examine(handle)['issues'],'handle resting position')
    check('偏心' in examine(dict(handle,glyph_x=0,glyph_y=0))['issues'],'handle moved to center')
    check(set(examine(dict(handle,glyph_x=16,glyph_scale=140))['issues']) & {'贴边','超出前板'},'handle clearance')
    for name in ['账户','资产托管','平台应用','学习']:
        p=select([name])[0]
        check(not examine(p)['issues'],name+' source detail')
        check('偏心' in examine(dict(p,glyph_x=-10))['issues'],name+' displacement')
        check(build(dict(p,glyph='check'),layer='under')==build(p,layer='under'),name+' locked rear')
        check(build(dict(p,palette='mint'))!=build(p),name+' recolor')
    check(select(['编组.svg'])[0]['name']=='account' and select(['账户总览'])[0]['name']=='accounts','account IDs')
    counts=Counter()
    issues=Counter()
    for s in SHAPES:
        for g in [*GLYPHS,'dot']:
            p=dict(shape=s,glyph=g)
            before=build(p)
            result=examine(p)
            check(before==build(p),'mutated original')
            counts[result['status']]+=1
            issues.update(result['issues'])
            if 'candidate' in result:
                replay=examine(result['candidate']['params'],suggest=False)
                check(set(replay['issues'])<set(result['issues']) or
                      ('偏心' in replay['issues'] and set(replay['issues'])<=set(result['issues'])),str(p))
    print(json.dumps({'counts':dict(counts),'screening_hints':dict(issues)},ensure_ascii=False))

if __name__=='__main__':run()
