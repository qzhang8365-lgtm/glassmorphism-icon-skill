#!/usr/bin/env python3
"""Render the approved recipes by id or Chinese label, independent of the calling directory."""
import argparse
import json
from pathlib import Path
from render import build, PALETTES

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
RECIPES = json.loads((ASSETS/'examples.json').read_text(encoding='utf-8'))
BUSINESS = json.loads((ASSETS/'business.json').read_text(encoding='utf-8'))
EFFICIENCY = json.loads((ASSETS/'efficiency.json').read_text(encoding='utf-8'))
EXTENDED = [json.loads((ASSETS/'service-smile.json').read_text(encoding='utf-8'))] + json.loads((ASSETS/'extended.json').read_text(encoding='utf-8'))
ALIASES = {'account.svg':'account','study-blue.svg':'study-blue','assetCustody.svg':'assetCustody','platformApplication.svg':'platformApplication','编组':'account','编组.svg':'account','资产托管箱':'assetCustody','托管':'assetCustody','学位帽':'study-blue','学习中心':'study-blue','study':'study-blue','客服':'service-smile','会议室':'meeting-room','会议室管理':'meeting-room','权限管理':'permission','权限管理系统':'permission','资产总览':'accounts','研报':'research-report','AI':'assistant','ai':'assistant','AI助手':'assistant','视频':'video','摄像机':'video','视频会议':'video','录像':'video',
           '电脑':'dashboard','显示器':'dashboard','文件夹':'research',
           '数据':'dashboard','气泡':'messages','放大镜':'analysis','锁':'permission'}
INDEX = {key:p for p in RECIPES+BUSINESS+[EFFICIENCY]+EXTENDED for key in (p['name'],p['label'])}
INDEX.update({alias:INDEX[key] for alias,key in ALIASES.items()})
CLOUD_AI = dict(name='ai-cloud', label='AI云朵', shape='assetCloud', glyph='ai', style='flat')
INDEX.update({key:CLOUD_AI for key in ('AI云朵','AI 云朵','云朵AI','ai-cloud','ai-assetCloud')})

COMPOSITES=[
    dict(name='layers',label='图层',shape='assetDiamond',glyph='line',layout='layers'),
    dict(name='wallet',label='钱包',shape='wide',glyph='line',layout='wallet'),
    dict(name='settings',label='设置',shape='hex',glyph='dot',layout='settings')]
INDEX.update({k:p for p in COMPOSITES for k in (p['name'],p['label'])})
INDEX['菱形']=INDEX['layers']
INDEX['六边形设置']=INDEX['settings']

CATALOG=RECIPES+COMPOSITES+BUSINESS+[EFFICIENCY]+EXTENDED

def word_item(key,i):
    from wordmark import validate
    import re
    text=re.sub(r' *(?:平台|系统|应用|工具)$','',key)
    if re.search(r'[\u3400-\u9fff]',text):
        raise ValueError(f'「{key}」需要先确定图标含义。请查 make.py --list。未命中的中文主题按 workflows/new-topic.md 选轮廓。现有素材不合适时按 workflows/custom.md 补画，再运行 proof.py。要显示缩写时用 label 保留原题，wordmark 写完整英文，见 workflows/wordmark.md。')
    validate(text)
    stem=re.sub('[^A-Za-z0-9_-]+','-',text).strip('-')[:44]
    return dict(shape='computer',wordmark=text,name=f'word-{i+1:02d}-{stem or "mark"}',label=key,style='flat',palette='blue')

def select(keys,palette=None,wordmarks=False):
    selected = []
    seen = set()
    for i,key in enumerate(keys):
        if wordmarks or key not in INDEX:
            item=word_item(key,i)
        else:
            item=INDEX[key].copy()
        if item['name'] in seen: continue
        seen.add(item['name'])
        if palette: item['palette']=palette
        selected.append(item)
    return selected

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names',nargs='*')
    parser.add_argument('--wordmark',action='store_true',help='电脑屏幕完整显示英文名称，保留大小写，优先于同名预设')
    parser.add_argument('--list',action='store_true')
    parser.add_argument('--all',action='store_true')
    parser.add_argument('--out',type=Path)
    parser.add_argument('--palette',choices=tuple(PALETTES))
    from delivery import options, export
    options(parser,drafts=True)
    args=parser.parse_args()
    if args.wordmark and (args.all or args.list): parser.error('--wordmark 需要具体的名称')
    if args.list:
        print('英文系统名  --wordmark DevOps平台 FineBI ITSM  computer')
        for p in RECIPES: print(p['name'],p['label'],p['shape'],p['glyph'])
        print('ai-cloud AI云朵 assetCloud ai （单独调用）')
        for p in COMPOSITES: print(p['name'],p['label'],p['shape'],p['glyph'],p['layout'])
        for p in BUSINESS+[EFFICIENCY]+EXTENDED: print(p['name'],p['label'],p['shape'],p.get('glyph','自绘路径'))
        print('别名',json.dumps(ALIASES,ensure_ascii=False))
        return
    if not args.out or bool(args.names)==args.all: parser.error('指定 --out 和名称列表，或 --all --out 路径')
    try: selected=select([p['name'] for p in CATALOG] if args.all else args.names,args.palette,args.wordmark)
    except ValueError as e: parser.error(str(e))
    try:
        if args.svg_only:
            export(args.out,[p['name'] for p in selected],[build(p) for p in selected],sizes=())
        else:
            from doctor import require_png
            require_png()
            from proof import generate
            generate(selected,args.out,args.sizes,archive=args.zip,review_only=args.review_only)
    except ValueError as e: parser.error(str(e))
if __name__=='__main__': main()
