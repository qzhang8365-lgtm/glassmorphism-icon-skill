"""Verify complete, case-sensitive system names and a common screen."""
import xml.etree.ElementTree as ET
import string, re
from make import select
from render import build
from wordmark import FONT
from visual import examine, bitmap, topology

def require(ok,reason):
    if not ok: raise ValueError(reason)

def run():
    cases='DevOps平台 FineBI ITSM CRM ERP AI BI API OA HR SAP B2B IT SaaS GitLab H5 APM KPI SQL 5G SDK IaaS SSO DevSecOps C++ R&D A/B v2.0'.split()+['Power BI','dashboard','Ops-2','web_1']
    marks=select(cases,wordmarks=True)
    require(len(marks)==len(cases),'missing entry')
    require(set(string.ascii_letters+string.digits)<=set(FONT),'alphabet')
    for c in FONT:
        if c!=' ':
            p=dict(shape='computer',wordmark=c)
            require(bitmap(build(p,layer='glyph'),112).getbbox(),c)
    # Compare straight parts of the T at 8x resolution, away from joins.
    mask=bitmap(build(dict(shape='computer',wordmark='T'),layer='glyph'),896).getchannel('A')
    x,y,r,b=mask.getbbox()
    horizontal=sum(mask.crop((x+45,y,x+46,b)).tobytes())/255
    vertical=sum(mask.crop((x,b-50,r,b-49)).tobytes())/255
    require(abs(horizontal-vertical)<1,('stroke mismatch',horizontal,vertical))
    print('T strokes @112',round(horizontal/8,2),round(vertical/8,2))
    small=0
    for i,(title,p) in enumerate(zip(cases,marks)):
        text=title.replace('平台','')
        require(p['label']==title and p['wordmark']==text,title)
        require(build(p,layer='under')==build({'shape':'computer'},layer='under'),title)
        doc=ET.fromstring(build(p))
        label=doc.find('.//*[@aria-label]')
        require(label is not None and label.attrib['aria-label']==text and len(label)==len(text.replace(' ','')),title)
        require(re.fullmatch(r'translate\([^)]+\) scale\([0-9.]+\)',label.get('transform','')),title+' anisotropic scaling')
        require(all(child.get('transform','').startswith('translate(') and 'scale' not in child.get('transform','') and 'stroke-width' not in child.attrib for child in label),title+' inconsistent strokes')
        a=examine(p)
        m=a['metrics']
        require(min(m['gaps_lrtb'])>=7 and not m['outside'] and not m['cut'],title)
        if i<3:
            require(select([title])[0]['wordmark']==text,title)
            require(topology(bitmap(build(p,layer='glyph'),56).getchannel('A'),128)==m['structure_112'],(title,'56px'))
        if a['issues']:small+=1
        require('candidate' not in a,title)
    for value in ('','A中文','ABC@',' DevOps'):
        try: select([value],wordmarks=True)
        except ValueError:continue
        raise ValueError('unexpected substitution '+value)
    print(len(marks),'wordmarks verified;',small,'small-size review hints')
if __name__=='__main__':run()
