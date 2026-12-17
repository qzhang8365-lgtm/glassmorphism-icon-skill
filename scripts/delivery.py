"""Deliver one set of icons with batch parameters and an offline overview."""
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from tempfile import TemporaryDirectory
from render import component_svg, raster

DEFAULT_SIZES = (64, 128, 512)

def options(parser, drafts=False):
    parser.add_argument('--sizes',type=int,nargs='+',default=DEFAULT_SIZES,
                        help='透明 PNG 像素尺寸，默认 64 128 512')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--zip',action='store_true',help='只交付 icons.zip，内含 svg/、png/、params.json 和 review.html')
    mode.add_argument('--review-only',action='store_true',help='仅在指定的工作目录生成校样、参数和候选')
    if drafts:
        mode.add_argument('--svg-only',action='store_true',help='仅生成 SVG 草稿，跳过视觉校样。交付前另做实图复核。')

def check_dest(dest):
    if dest.exists() and (not dest.is_dir() or any(f.name!='.DS_Store' for f in dest.iterdir())):
        raise ValueError(f'输出位置已有内容，请另选新的空目录，避免混入旧稿或重复文件。原文件保留在 {dest}')

def export(dest, names, svgs, sizes=DEFAULT_SIZES, archive=False, entries=None):
    check_dest(dest)
    svgs=[component_svg(svg) for svg in svgs]
    def files():
        for name,svg in zip(names,svgs):
            yield 'svg/'+name+'.svg',svg.encode('utf-8')
            for n in dict.fromkeys(sizes):
                yield f'png/{n}/{name}.png',raster(svg,n)
        if entries is not None:
            from overview import overview
            yield 'params.json',json.dumps(entries,ensure_ascii=False,indent=2).encode('utf-8')
            yield 'review.html',overview(entries,svgs).encode('utf-8')
    dest.parent.mkdir(parents=True,exist_ok=True)
    # Stage beside the destination so a failed render leaves no partial delivery.
    with TemporaryDirectory(dir=dest.parent,prefix='.glass-icon-') as tmp:
        stage=Path(tmp)
        if archive:
            with ZipFile(stage/'icons.zip','w',compression=ZIP_DEFLATED) as z:
                for rel,data in files():
                    z.writestr(rel,data)
        else:
            for rel,data in files():
                path=stage/rel
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(data)
        check_dest(dest)
        dest.mkdir(exist_ok=True)
        for item in list(stage.iterdir()):
            item.rename(dest/item.name)
    print('输出',dest.resolve())
