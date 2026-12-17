"""Self-contained grid of the delivered icons. Diagnostics stay in review.py."""
from base64 import b64encode
from html import escape

def overview(entries, svgs):
    tiles=[]
    for p,svg in zip(entries,svgs):
        title=escape(str(p.get('label') or p['name']))
        src=b64encode(svg.encode('utf-8')).decode('ascii')
        tiles.append(f'<button class="tile" type="button" aria-haspopup="dialog"><img alt="" width="64" height="64" src="data:image/svg+xml;base64,{src}"><span>{title}</span></button>')
    return '''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>图标总览</title>
<style>
*{box-sizing:border-box}
body{--bg:#fff;--ink:#172a46;--sub:#65748a;--wash:#f1f6fc;--line:#e5ecf5;background:var(--bg);color:var(--ink);margin:0;font:15px/1.5 system-ui,"PingFang SC","Microsoft YaHei",sans-serif}
body.dark{--bg:#101b32;--ink:#f3f7ff;--sub:#a8bcda;--wash:#1d304e;--line:#2c405f;color-scheme:dark}
main{max-width:1200px;padding:0 clamp(16px,4vw,48px) 40px;margin:auto}
header{display:flex;align-items:center;gap:14px;padding:28px 0 20px;border-bottom:1px solid var(--line)}
h1{font-size:22px;letter-spacing:.02em;margin:0}
small{font-size:14px;color:var(--sub)}
button{display:flex;align-items:center;justify-content:center;cursor:pointer;border:0;font:inherit;color:inherit;background:none}
button:focus-visible{outline:2px solid #3785fa;outline-offset:2px}
#theme,.close{margin-left:auto;background:var(--wash);border-radius:22px;padding:8px 16px;font-size:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(128px,1fr));gap:8px;padding-top:20px}
.tile{min-width:0;flex-direction:column;gap:14px;justify-content:flex-start;padding:22px 4px;border-radius:12px;cursor:zoom-in}
.tile:hover{background:var(--wash)}
.tile span,figcaption{overflow-wrap:anywhere;max-width:100%}
dialog{color:inherit;background:var(--bg);border:1px solid var(--line);border-radius:20px;padding:14px;width:min(92vw,568px)}
dialog::backdrop{background:rgba(4,14,34,.55)}
.close{padding:0;width:36px;height:36px;font-size:22px}
figure{margin:0;text-align:center;padding-bottom:18px;font-size:18px}
figure img{display:block;width:min(100%,512px,65vh);aspect-ratio:1;margin:auto}
@media(max-width:600px){.grid{grid-template-columns:repeat(auto-fill,minmax(96px,1fr));gap:4px}.tile{font-size:14px;padding:16px 2px;gap:10px}}
</style></head><body><main>
<header><h1>图标总览</h1><small>'''+str(len(tiles))+''' 枚</small><button id="theme" type="button">深色背景</button></header>
<section class="grid">'''+''.join(tiles)+'''</section></main>
<dialog aria-labelledby="title"><form method="dialog"><button class="close" aria-label="关闭">×</button></form>
<figure><img alt=""><figcaption id="title"></figcaption></figure></dialog>
<script>
const theme=document.querySelector('#theme'), modal=document.querySelector('dialog');
theme.onclick=()=>{theme.textContent=document.body.classList.toggle('dark')?'浅色背景':'深色背景'};
document.querySelectorAll('.tile').forEach(tile=>tile.onclick=()=>{
  modal.querySelector('img').src=tile.querySelector('img').src;
  modal.querySelector('figcaption').textContent=tile.textContent;
  modal.showModal();
});
modal.onclick=e=>{if(e.target===modal)modal.close()};
</script></body></html>'''
