"""Exercise the business examples and geometry-based controls without editing any inputs."""
from copy import deepcopy
import json
from make import ASSETS,BUSINESS,CATALOG,select
from render import build,PALETTES
from visual import examine

def require(ok,case):
    if not ok:raise ValueError(case)

def run():
    controls=json.loads((ASSETS/'fit-controls.json').read_text(encoding='utf-8'))
    flags={'wealth':'人民币双横缺失或粘连','funds':'窄面图案过繁',
           'accounts':'局部笔端贴边','travel':'实心图案尖角'}
    require(set(flags)=={p['name'] for p in controls},'controls')
    require(select(['资产总览'])==select(['账户总览']),'account alias')
    for p in controls:
        name=p['name']
        correct=select([name])[0]
        before=deepcopy(p)
        a=examine(p)
        require(p==before and flags[name] in a['issues'],name)
        candidate=a['candidate']['params']
        require(build(candidate)==build(correct),name+' candidate differs')
        require(build(p,layer='under')==build(candidate,layer='under'),name+' changed background')
        # The currency rule needs semantic context. Other controls must work without it.
        other=dict(p,name='test',label='CNY' if name=='wealth' else '未命名',palette='mint')
        r=examine(other)
        require(flags[name] in r['issues'] and 'candidate' not in r,name+' independent geometry')
        for c in PALETTES:
            test=examine(dict(p,palette=c))['candidate']['params']
            require(test['palette']==c and build(test)==build(dict(correct,palette=c)),name+' palette')
    for p in BUSINESS:
        a=examine(p)
        require(not a['issues'],(p['name'],a['issues']))
        m=a['metrics']
        require(m['structure_28']==[m['structure_112']]*3,p['name']+' small detail')
        fit=m.get('fit',{})
        if p['name']=='wealth':require(fit['cny_bars']==[2,2],'currency')
        if p['name']=='accounts':
            require(len(fit['cap_gaps'])==3 and min(min(pair) for pair in fit['cap_gaps'])>12,'bar tips')
        if p['name']=='travel':require(fit['sharp_sites']==0,'rounded pointer')
    for p in CATALOG:
        from fit import ADVICE
        require(not set(examine(p,False)['issues']).intersection(ADVICE),p['name'])
    # A different glyph with flat faces and sharp corners on an unrelated plate.
    box=dict(shape='circle',glyph_path='M2 2H22V22H2Z',glyph_box=[2,2,20,20],glyph_solid=True)
    require('实心图案尖角' in examine(box)['issues'],'sharp square')
    rounded=dict(box,glyph_path='M7 2H17Q22 2 22 7V17Q22 22 17 22H7Q2 22 2 17V7Q2 2 7 2Z')
    require('实心图案尖角' not in examine(rounded)['issues'],'rounded square')
    print(f'4 original failures, 4 independent controls, 40 recolorings, 9 business marks, {len(CATALOG)} recipes, corner pair OK')

if __name__=='__main__':run()
