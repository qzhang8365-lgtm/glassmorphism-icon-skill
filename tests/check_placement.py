"""Compare the front and the visible mark, independent of the rear and palette."""
from collections import Counter
from gallery import replace_mark
from make import select
from render import build, SPECIAL, GLYPHS
from visual import examine

def require(ok,reason):
    if not ok: raise AssertionError(reason)

def run():
    door=select(['meeting-room'])[0]
    mark=replace_mark(door,'check')
    require('glyph_x' not in mark and 'glyph_scale' not in mark and door['glyph_x']==14,'handle inherited')
    require(build(door,layer='under')==build(mark,layer='under'),'plate changed')
    for shape in ('roomdoor','applicationPocket'):
        r=examine(dict(shape=shape,glyph='clockHands'))
        require(r['metrics']['front_gap']>=6 and '偏心' not in r['issues'],shape)
        require(r['metrics']['placement']['fits']==0 and r['candidate']['change']=='换图案对照',shape)
    for name in ('account','assetCustody','platformApplication','study-blue','meeting-room'):
        p=select([name])[0]
        require(not examine(p)['issues'],name)
    cap=dict(shape='studyCap',glyph='check')
    result=examine(cap)
    require('前板局部留白不足' in result['issues'],'diagonal clearance')
    c=result['candidate']
    require(c['change']=='换图案对照' and c['params']['glyph']=='line','replace unsuitable mark')
    translated=examine(dict(cap,glyph_y=2,palette='mint'))
    require(translated['candidate']['change']=='换图案对照' and translated['candidate']['params']['palette']=='mint','still cramped')
    custom=dict(shape='studyCap',label='学业达标',glyph_path='M3 10 L8 15 L20 3',glyph_box=[3,3,17,12])
    need=examine(custom)
    require('建议另选图案' in need['issues'] and 'candidate' not in need,'do not erase a new meaning')
    offset=examine(dict(shape='studyCap',glyph='plus',glyph_x=5))
    require(offset['candidate']['change']=='平移' and offset['candidate']['params']['glyph_x']==0,'movable control')
    require(build(c['params'],layer='under')==build(cap,layer='under'),'different front')
    stats=Counter()
    for shape in SPECIAL:
        for key in [*GLYPHS,'dot']:
            p=dict(shape=shape,glyph=key)
            before=build(p)
            r=examine(p)
            m=r['metrics']
            require(build(p)==before and not m['cut'] and not m['outside'],str(p))
            if m['front_gap']<6:
                require({'贴边','前板局部留白不足'}.intersection(r['issues']),str(p))
            stats['checked']+=1
            if '建议另选图案' in r['issues']:
                require(r.get('candidate',{}).get('change') in (None,'换图案对照'),'do not nudge')
                stats['reselect']+=1
            stats['under6']+=int(m['front_gap']<6)
            stats['with_hints']+=bool(r['issues'])
    print(dict(stats))

if __name__=='__main__':run()
