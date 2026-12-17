"""Check original silhouettes, the one-stroke example, and two failure cases."""
import json
from make import CATALOG, ASSETS, select
from outline import check_outline, inspect_outline, outline_hint
from render import build
from visual import examine

def require(ok,reason):
    if not ok:raise ValueError(reason)

def run():
    for p in CATALOG:
        require(not outline_hint(check_outline(p)),p['name'])
    lock=check_outline(select(['锁'])[0])
    require(lock['structure_112']==[1,1] and lock['structure_28']==[[1,1]]*3,'lock opening')
    smile=json.loads((ASSETS/'service-smile.json').read_text(encoding='utf-8'))
    require(build(smile,layer='under')==build(select(['invite'])[0],layer='under'),'person silhouette')
    require(examine(smile)['metrics']['structure_28']==[[1,0]]*3,'smile connectivity')
    def sample(paths):
        return inspect_outline('<svg width="112" height="112" xmlns="http://www.w3.org/2000/svg">'
                               '<path fill-rule="evenodd" d="M10 10H102V102H10Z '+paths+'"/></svg>')
    slit=sample('M55 24H57V88H55Z')
    require(slit['structure_112']==[1,1] and slit['structure_28'][1]!=[1,1] and slit['issues'],'narrow gap')
    slots=sample(' '.join(f'M{x} 24h8V88H{x}Z' for x in (22,42,62,82)))
    require(slots['structure_112']==[1,4] and '外轮廓繁复' in outline_hint(slots),'extra cutouts')
    print(len(CATALOG),'default silhouettes, lock opening, person smile and two negative controls verified')

if __name__=='__main__':run()
