"""Regression checks for silhouette exposures and intentional semantic offsets."""
from make import CATALOG, COMPOSITES, select
from rear import check_rear
from render import build, SHAPES, GLYPHS, OFFSETS, PARTS

def require(ok,reason):
    if not ok:raise AssertionError(reason)

def run():
    for p in CATALOG:
        r=check_rear(p)
        require(not r['issues'],(p,r))
    masks=set()
    for shape in SHAPES:
        for glyph in [*GLYPHS,'dot']:
            p=dict(shape=shape,glyph=glyph)
            m=check_rear(p)
            require(not m['issues'],(p,m))
            masks.add((build(p,layer='front'),build(p,layer='rear')))
    controls={
        'assetHome':'狭长露边','assetStar':'后层碎片','assetPentagon':'狭长露边',
        'assetDiamond':'叠层偏轴','diamond':'叠层偏轴','assetUser':'左上漏边',
        'assetCloud':'后层碎片','hex':'检查右下小面','gem':'后层碎片',
        'assetLocation':'狭长露边'}
    for shape,issue in controls.items():
        old=PARTS[shape][-1] if shape in PARTS else OFFSETS.get(shape,(9,-9))
        p=dict(shape=shape,glyph='ai',offset=old,back_scale=100)
        svg=build(p)
        r=check_rear(p)
        require(issue in r['issues'],(shape,r))
        require(svg==build(p),'changed original')
        require(any(not a['metrics']['issues'] for a in r['alternatives']),shape)
    for p in COMPOSITES:
        q=dict(p,glyph='ai')
        require(build(q,layer='rear')==build(p,layer='rear'),'role must survive replacing mark')
        require(not check_rear(q)['issues'],'unexpected rear issue')
    wallet=select(['钱包'])[0]
    require('检查插卡方向' in check_rear(dict(wallet,back_angle=0))['issues'],'card angle')
    require('后层不清' in check_rear(dict(shape='square',offset=[0,0]))['issues'],'hidden back')
    for name in ['电脑','摄影机','文件夹','锁','放大镜']:
        require(not check_rear(select([name])[0],True)['alternatives'],name)
    print(len(masks),'distinct front/rear pairs,',len(controls)+2,'negative controls, 5 protected parts')

if __name__=='__main__':run()
