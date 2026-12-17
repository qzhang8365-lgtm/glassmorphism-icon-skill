"""Smoke-test route guidance and a delivery with a standalone overview across two review passes."""
import json
import os
from xml.etree import ElementTree
from render import build, component_svg, raster
from base64 import b64decode
import re
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
from zipfile import ZipFile
from PIL import Image
from io import BytesIO

ROOT=Path(__file__).resolve().parents[1]

def require(ok,case):
    if not ok: raise AssertionError(case)

def run():
    with TemporaryDirectory() as temp:
        dest=Path(temp)
        def command(script,*args,success=True):
            p=subprocess.run([sys.executable,ROOT/'scripts'/(script+'.py'),*args],
                             cwd=dest,env=dict(os.environ,TMPDIR=temp,TMP=temp,TEMP=temp),capture_output=True,text=True)
            require((p.returncode==0)==success,p.stderr)
            return p
        command('doctor')
        for script,args in [('doctor',[]),('make',['账户','--out','missing'])]:
            missing=subprocess.run([sys.executable,'-S',ROOT/'scripts'/(script+'.py'),*args],
                                   cwd=dest,env=dict(os.environ,TMPDIR=temp,TMP=temp,TEMP=temp),capture_output=True,text=True)
            require(missing.returncode==2 and all(term in missing.stderr for term in ('Pillow','resvg-py','--install')),'missing dependency guidance')
        subprocess.run([sys.executable,'-S',ROOT/'scripts/make.py','账户','--svg-only','--out','draft'],cwd=dest,check=True)
        require((dest/'draft/svg/account.svg').is_file() and list((dest/'draft').iterdir())==[dest/'draft/svg'],'SVG fallback')
        for title in ('培训签到','发票报销','APM监控'):
            problem=command('make',title,'--out','no-match',success=False)
            require('workflows/new-topic.md' in problem.stderr,title)
        command('make','账户','账户总览','--out','fixed')
        command('make','--wordmark','DevOps平台','FineBI','ITSM','--out','words')
        command('make','理财','视频','--out','first','--review-only')
        require(not any((dest/'first'/f).exists() for f in ['svg','png','icons.zip']),'review produced assets')
        page=(dest/'first/review.html').read_text(encoding='utf-8')
        require('width="64" height="64"' in page and 'width="128" height="128"' in page,'actual size')
        command('proof','first/params.json','pair')
        command('make','理财','视频','--out','archive','--zip')
        command('proof','pair/params.json','reused','--only','wealth')
        require((dest/'pair/svg/wealth.svg').read_bytes()==(dest/'reused/svg/wealth.svg').read_bytes(),'replay from delivered params')
        require('视频' not in (dest/'reused/review.html').read_text(encoding='utf-8'),'filtered overview')
        (dest/'anon.json').write_text(json.dumps({'shape':'circle','glyph':'check','label':'<A&B>'}))
        command('proof','anon.json','anon')
        require('&lt;A&amp;B&gt;' in (dest/'anon/review.html').read_text(encoding='utf-8'),'escape title')
        require(json.loads((dest/'anon/params.json').read_bytes())[0]['name']=='icon','generated ID')
        command('make','理财','--out','custom','--sizes','256','256','--zip')
        command('make','视频','--out','pair','--zip',success=False)
        command('make','账户','--out','both','--zip','--review-only',success=False)
        command('proof',ROOT/'workflows/training.json','review','--review-only')
        report=json.loads((dest/'review/proof.json').read_text(encoding='utf-8'))
        require('建议另选图案' in report['training-cap']['visual']['issues'],'training example')
        command('proof','review/params.json','final','--only','training-sheet','--zip')
        command('proof','review/params.json','none','--only','unknown','--zip',success=False)
        require(not (dest/'none/icons.zip').exists(),'unknown selection')
        command('gallery','study-blue','--glyph','check','--out','trial')
        command('proof','trial/candidates/study-blue-check.json','chosen')
        expected=component_svg((ROOT/'references/svg/study-blue.svg').read_text(encoding='utf-8'))
        require((dest/'chosen/svg/study-blue-check.svg').read_text(encoding='utf-8')==expected,'candidate not selected')
        def check(files,count,sizes):
            ids=[Path(f).stem for f in files if f.startswith('svg/')]
            expected={f'svg/{i}.svg' for i in ids}|{f'png/{n}/{i}.png' for n in sizes for i in ids}
            expected.update({'params.json','review.html'})
            params=json.loads(files['params.json'])
            page=files['review.html'].decode('utf-8')
            require(len(params)==count and {p['name'] for p in params}==set(ids),'params do not match exported icons')
            require(not any(x in page for x in ['proof.json','proof-','候选','需复核','检测','<article','data-state','<pre>','http://','https://']),'internal data in overview')
            embedded=re.findall(r'src="data:image/svg\+xml;base64,([^"]+)"',page)
            require(len(embedded)==page.count('class="tile"')==count,'one embedded image per selected icon')
            for row,encoded in zip(params,embedded):
                actual=files['svg/'+row['name']+'.svg']
                require(actual==b64decode(encoded)==component_svg(build(row)).encode('utf-8'),'overview or parameters differ from final SVG')
            require(len(ids)==count and set(files)==expected,'unexpected delivery tree')
            for i in ids:
                svg=files[f'svg/{i}.svg'].decode('utf-8')
                root=ElementTree.fromstring(svg)
                require(root.get('width')==root.get('height')=='64' and root.get('viewBox')=='0 0 112 112',i)
                for n in sizes:
                    raw=files[f'png/{n}/{i}.png']
                    require(raw==raster(svg,n),'direct vector render')
                    with Image.open(BytesIO(raw)) as im:
                        require(im.size==(n,n) and im.mode=='RGBA' and im.getchannel('A').getextrema()==(0,255),i)
        for folder,count in [('fixed',2),('words',3),('chosen',1),('pair',2)]:
            path=dest/folder
            require({f.name for f in path.iterdir()}=={'svg','png','params.json','review.html'},folder)
            require({f.name for f in (path/'png').iterdir()}=={'64','128','512'},folder)
            check({f.relative_to(path).as_posix():f.read_bytes() for f in path.rglob('*') if f.is_file()},count,(64,128,512))
        for folder,count in [('archive',2),('final',1),('custom',1)]:
            path=dest/folder
            require(list(path.iterdir())==[path/'icons.zip'],folder)
            with ZipFile(path/'icons.zip') as z:
                names=z.namelist()
                require(len(names)==len(set(names)) and z.testzip() is None,folder)
                if folder=='final':require(all('training-sheet.' in f or f in ('params.json','review.html') for f in names),'unselected icon')
                check({f:z.read(f) for f in names},count,(256,) if folder=='custom' else (64,128,512))
                if folder=='archive':
                    require(all(z.read(f)==(dest/'pair'/f).read_bytes() for f in names),'ZIP differs from folder')
    print('Delivery checks passed')
