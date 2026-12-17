"""Offline proof sheet with explicit human disposition and per-item export."""
from base64 import b64encode
from html import escape
import json
from collections import Counter
from render import build,raster,component_svg

def uri(mime,content):
    return 'data:'+mime+';base64,'+b64encode(content).decode('ascii')

def sample(p,title,name):
    svg=component_svg(build(p))
    items=[]
    for n in [128,64]:
        items.append(f'<img width="{n}" height="{n}" alt="{title} {n}px" src="{uri("image/png",raster(svg,n))}">')
    pair=''.join(items)
    return (f'<div class="strip"><b>{title}</b><div class="board">{pair}</div><div class="board dark">{pair}</div>'
            f'<div><a download="{name}.json" href="{uri("application/json",json.dumps(p,ensure_ascii=False,indent=2).encode())}">参数</a>　'
            f'<a download="{name}.svg" href="{uri("image/svg+xml",svg.encode())}">SVG</a></div></div>')

def reading(m):
    if not m:return ''
    groups,holes=m['structure_112']
    small=m['structure_64'][1]
    gaps=' / '.join(map(str,m['gaps_lrtb']))
    local=f'<span>距前板最近边缘约 <b>{m["front_gap"]} px</b></span>' if 'front_gap' in m else ''
    dx,dy=m['balance_error']
    return (f'<div class="stats"><span>白色占比 <b>{m["ink_pct"]}%</b></span>'
            f'<span>重心偏差 <b>{dx:+.1f}，{dy:+.1f} px</b></span>'
            f'<span>白色图案复杂度 <b>{m["complexity"]:.1f}</b></span>'
            f'<span>独立块（112 → 64px）<b>{groups} → {small[0]}</b></span><span>内孔 <b>{holes} → {small[1]}</b></span>'
            f'<span>留白 <b>{gaps} px</b></span>{local}</div>')

def fit_reading(m):
    f=(m or {}).get('fit',{})
    notes=[]
    placement=(m or {}).get('placement')
    if placement:
        a=placement
        notes.append(f'白色图案适配　试排 {a["probes"]} 个位置，{a["fits"]} 个达到参考留白 {a["gap_target"]} px 和重心偏差上限 {a["balance_limit"]} px。请看小图复核。')
    if 'arc' in f:
        a=f['arc']
        notes.append(f'弧线圆心相对前板　横向 {a["dx"]:+.1f}、纵向 {a["dy"]:+.1f} px　偏距约 {a["distance"]} px')
    if 'edge' in f:
        e=f['edge']
        notes.append(f'相近边线　夹角 {e["angle"]}°　两端间距约 {e["nearest"]} / {e["farthest"]} px')
    if 'similarity' in f:
        notes.append(f'归一化剪影重合度　{f["similarity"]:.1%}')
    if 'wordmark' in f:
        notes.append(f'完整字标 {escape(f["wordmark"])} · 112px 宽 {f["width"]}px · 64px 约 {f["cap64"]}px 高')
    if 'cny_bars' in f:
        a,b=f['cny_bars']
        notes.append(f'人民币横线数 112 → 28px　{a} → {b}')
    if 'cap_gaps' in f:
        pairs='　'.join(f'{a:g}/{b:g}' for a,b in f['cap_gaps'])
        notes.append(f'各笔端留白（{f["axis"]}，px）　{pairs}')
    if f.get('limited_plate'):notes.append('窄面优先用简单标记')
    if 'sharp_sites' in f:notes.append(f'疑似尖角 {f["sharp_sites"]} 处')
    return '<small>'+' · '.join(notes)+'</small>' if notes else ''

def rear_reading(m):
    return (f'<div class="stats"><span>后层 <b>{m["role"]}</b></span><span>位移 {m["offset"]}</span>'
            f'<span>缩放 {m["back_scale"]}%</span><span>旋转 {m["back_angle"]}°</span>'
            f'<span>露出 / 前板 {m["exposure_pct"]}%</span><span>可见块 {len(m["regions"])}</span>'
            f'<span>细边跨度 {m["thin_span"]} px</span></div>')

def silhouette(p,m):
    from visual import bitmap
    from io import BytesIO
    row=[]
    for layer,size in [('front',56),('under',56),('under',28)]:
        alpha=bitmap(build(p,layer=layer),size).getchannel('A')
        buf=BytesIO()
        alpha.point(lambda a:255-a).save(buf,format='PNG')
        row.append(f'<img alt="剪影 {size}px" width="{size}" height="{size}" src="{uri("image/png",buf.getvalue())}">')
    large=m['structure_112']
    small=m['structure_28'][1]
    return ('<div class="stats"><span>前板 → 合并轮廓 → 28px</span>'+''.join(row)
           +f'<span>外轮廓复杂度 <b>{m["complexity"]:.2f}</b></span>'
           +f'<span>独立块 {large[0]} → {small[0]}</span><span>封闭空隙 {large[1]} → {small[1]}</span></div>')

def report_page(entries,report):
    blocks=[]
    counts=Counter()
    for p,(name,data) in zip(entries,report.items()):
        d=data['visual']
        status=d['status']
        counts[status]+=1
        title=escape(str(p.get('label') or name))
        issues=' · '.join(d['issues'])
        comp=d.get('comparison')
        candidate=d.get('candidate')
        body=(f'<article data-state="{status}"><header><h2>{title} <small>{name}</small></h2>'
              f'<strong>{status}　{issues}</strong></header><p>{escape(d["action"])}</p>'
              +sample(p,'原稿',name)+reading(d.get('metrics'))+fit_reading(d.get('metrics')))
        rear=data.get('rear')
        if data.get('outline'):body+=silhouette(p,data['outline'])
        if rear:body+=rear_reading(rear)
        if candidate:
            tag=candidate['change']
            left=' · '.join(candidate['issues']) or '未再触发原问题，请看图确认'
            body+=sample(candidate['params'],tag,name+'-candidate')+reading(candidate['metrics'])+fit_reading(candidate['metrics'])+f'<p>候选复测　{left}</p>'
            if any(v.startswith('pale') for v in candidate['inspection']['flags']):
                body+='<small>候选仍含浅色区域，须确认白色笔画的可见度。</small>'
        if comp:
            a,b=comp['ink_band']
            body+=f'<small>对照样例　{"、".join(comp["examples"])}　参考面积范围 {a:.1f}%–{b:.1f}%</small>'
        if '#ffffff' in data:
            body+=f'<small>白底与深底的局部对比度 P10　{data["#ffffff"]["contrast_p10"]} / {data["#101B32"]["contrast_p10"]}。'
            if any(v.startswith('pale') for v in data['flags']):body+='浅色区域需看实图。'
            body+='</small>'
        opts=['待看图','采用原稿']+(['采用候选'] if candidate else [])+['退回修改']
        trials=(rear or {}).get('alternatives',[])
        if trials:
            body+=f'<details><summary>比较 {len(trials)} 种后层处理</summary>'
            for i,alt in enumerate(trials,1):
                tag=f'后层 {i}'
                flags=alt['metrics']['issues']+alt['visual']['issues']+alt.get('outline',{}).get('issues',[])
                for flag in ('canvas_edge','edge_clearance'):
                    if flag in alt['inspection']['flags']:flags.append(flag)
                body+=sample(alt['params'],tag,name+f'-rear-{i}')+rear_reading(alt['metrics'])+fit_reading(alt['visual'].get('metrics'))
                body+='<small>'+(' · '.join(flags) or '请在实图确认轮廓和语义')+'</small>'
                if 'canvas_edge' not in flags and alt['visual']['status']!='需返工':opts.insert(-1,'采用'+tag)
            body+='</details>'
        if status=='需返工':opts=['待看图','退回修改']
        body+='<label>人工结论　<select>'+''.join('<option>'+x+'</option>' for x in opts)+'</select></label></article>'
        blocks.append(body)
    summary='　'.join(f'{k} {counts[k]}' for k in ('需返工','需复核','待看图','未测量') if counts[k])
    return '''<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>图标视觉校样</title>
<style>
body{font:15px/1.7 system-ui,sans-serif;color:#183150;max-width:1000px;margin:30px auto;padding:0 20px}p{margin:6px 0 16px}small{display:block;color:#526783;font-weight:400;font-size:14px}
h1,h2{margin:0;letter-spacing:-.025em}h2{font-size:21px}h2 small{display:inline;margin-left:8px}
header,.stats,.strip,nav{display:flex;align-items:center;gap:12px;flex-wrap:wrap;justify-content:space-between}
nav{padding:12px 0}article{border-top:1px solid #dce4f0;padding:26px 0}strong,a{color:#1956ab}
[data-state="需返工"] strong{color:#a62b28}[data-state="需复核"] strong{color:#975117}
.strip{justify-content:flex-start;gap:0;background:#f2f6fb}
.strip>b,.strip>div:last-child{padding:0 16px;min-width:72px;text-align:center}
.board{display:flex;align-items:center;justify-content:space-evenly;flex:1;min-width:216px;background:white;padding:6px 0}
.dark{background:#101b32}.stats{font-size:13px;margin:10px 0 16px;justify-content:flex-start;gap:5px 20px}
label{display:inline-block;margin-top:16px}button,select{font:inherit;border:1px solid #cfdae6;background:white;border-radius:6px;padding:5px 9px;color:inherit}button{cursor:pointer;color:white;background:#183150}details{margin-bottom:16px}summary{cursor:pointer}
@media(max-width:680px){.strip>b,.strip>div:last-child{width:100%;padding:6px}.board{min-width:210px}.stats{gap:4px 10px}body{padding:0 10px}}
</style><h1>图标视觉校样</h1>
<p>每组按 128px 和 64px 并排展示。先看 64px 的辨识度、留白和重心。512px 细节见 proof 图片。28px 仅用于内部极小尺寸检查。候选保留在报告中，未覆盖原稿。</p>
<nav><b>'''+summary+'''</b><select id="filter" aria-label="筛选"><option>全部</option><option>需返工</option><option>需复核</option><option>待看图</option><option>未测量</option></select>
<button id="export">保存人工结论</button></nav>
<details><summary>如何解读数据</summary><p>剪影依次为前板、合并前后层及其小图。外轮廓复杂度计入透明孔的边界，只在含义相近的方案间比较。封闭空隙的变化可能意味着小图有粘连。后层露出比例以玻璃前板为分母。细边跨度估算远离厚实色块的细长部分，曲线自然收尖也可能触发提醒。留白按左、右、上、下列出沿水平和垂直方向的最短距离。重心偏差向右、向下为正。白色占比以前板实际面积为分母。复杂度为栅格周长除以面积平方根，适合同类比较。箭头显示中间阈值下从大图到小图的变化，提示综合了三个阈值。对照范围只作筛查。人工结论只在当前页面中保留，关闭前请保存。</p></details>
'''+''.join(blocks)+'''<script>
const all=[...document.querySelectorAll('article')];
document.getElementById('filter').onchange=e=>all.forEach(a=>a.hidden=e.target.value!=='全部'&&a.dataset.state!==e.target.value);
document.getElementById('export').onclick=()=>{
const records=all.map(a=>{const decision=a.querySelector('select').value,links=a.querySelectorAll('a[download$=".json"]');
const link=decision==='采用原稿'?links[0]:decision==='采用候选'?links[1]:decision.startsWith('采用后层 ')?a.querySelectorAll('details a[download$=".json"]')[Number(decision.split(' ')[1])-1]:null;
return {name:a.querySelector('small').textContent,decision,params:link?JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(link.href.split(',')[1]),c=>c.charCodeAt(0)))):null}});
const d=document.createElement('a');d.href='data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify(records,null,2));d.download='decisions.json';d.click()};
</script></html>'''
