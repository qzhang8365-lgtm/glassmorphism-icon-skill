"""Check actual PNG rendering. Only --install creates or changes a virtual environment."""
import argparse
from functools import lru_cache
from importlib import metadata
import io
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]

@lru_cache(maxsize=1)
def problems():
    issues=[]
    if sys.version_info < (3,10):
        issues.append('PNG 和校样请使用 Python 3.10 或更高版本。')
    for spec in (ROOT/'requirements.txt').read_text(encoding='utf-8').splitlines():
        if not spec.strip():continue
        package,minimum=spec.split('>=')
        try:
            version=metadata.version(package)
            def numbers(v):return (tuple(map(int,re.findall(r'\d+',v)[:3]))+(0,0,0))[:3]
            if numbers(version)<numbers(minimum):
                issues.append(f'{spec}，当前 {version}')
        except metadata.PackageNotFoundError:
            issues.append(f'缺少 {spec}')
    if issues:return issues
    try:
        from PIL import Image, ImageDraw, ImageChops, ImageFilter
        from render import build,raster
        png=raster(build(dict(shape='circle',glyph='check')),64)
        with Image.open(io.BytesIO(png)) as im:
            im.load()
            if im.size!=(64,64) or im.mode!='RGBA' or im.getchannel('A').getextrema()!=(0,255):
                issues.append('64px 透明 PNG 自检失败')
    except Exception as e:
        issues.append(f'PNG 渲染不可用，{type(e).__name__} {e}')
    return issues

def report(issues):
    print('Python',sys.version.split()[0],sys.executable)
    if not issues:
        print('Pillow',metadata.version('Pillow'),'resvg-py',metadata.version('resvg-py'),'· 64px 透明 PNG 渲染通过')
        return
    for message in issues: print(message,file=sys.stderr)
    print('请在技能目录用 Python 3.10+ 运行 python3 scripts/doctor.py --install ../.glass-icon-env，'
          '将路径换成项目中可写的专用环境。后续用输出的 Python 路径执行脚本。'
          '无安装权限时，make.py 加 --svg-only 可生成未验收的 SVG 草稿。',file=sys.stderr)

def require_png():
    issues=problems()
    if issues:
        report(issues)
        raise SystemExit(2)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--install',type=Path,metavar='ENV',help='创建或复用独立虚拟环境，安装缺失的二进制依赖')
    parser.add_argument('--wheels',type=Path,help='从本机 wheel 目录安装，禁用索引')
    args=parser.parse_args()
    if not args.install:
        if args.wheels:parser.error('--wheels 需要配合 --install 使用')
        issues=problems()
        report(issues)
        return 2 if issues else 0
    if sys.version_info<(3,10):parser.error('请用 Python 3.10+ 运行 --install')
    target=args.install.resolve()
    if target==ROOT or ROOT in target.parents: parser.error('请把虚拟环境放在技能目录外')
    if args.wheels and not args.wheels.is_dir():parser.error('本机 wheel 目录不存在')
    cfg=target/'pyvenv.cfg'
    if not cfg.is_file():
        if target.exists() and (not target.is_dir() or any(target.iterdir())):
            parser.error('目标不是虚拟环境或空目录，请改用新目录')
        subprocess.run([sys.executable,'-m','venv',str(target)],check=True)
    py=target/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    if not py.is_file():parser.error('虚拟环境缺少解释器，请改用新目录')
    env=dict(os.environ)
    for key in ('PYTHONHOME','PYTHONPATH','__PYVENV_LAUNCHER__'):env.pop(key,None)
    check=[str(py),str(Path(__file__).resolve())]
    if subprocess.run(check,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:
        cmd=[str(py),'-m','pip','--disable-pip-version-check','--require-virtualenv','install','--only-binary=:all:']
        if args.wheels:cmd+=['--no-index','--find-links',str(args.wheels.resolve())]
        subprocess.run(cmd+['-r',str(ROOT/'requirements.txt')],check=True,env=env)
    subprocess.run(check,env=env,check=True)
    print('后续脚本请用此解释器',py)
    return 0

if __name__=='__main__':
    try:sys.exit(main())
    except (OSError,subprocess.CalledProcessError) as exc:
        print('环境准备失败，请检查解释器、venv、pip、软件源和平台兼容性。见 README.md。',exc,file=sys.stderr)
        sys.exit(2)
