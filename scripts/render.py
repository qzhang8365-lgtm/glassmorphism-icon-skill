#!/usr/bin/env python3
"""参数 JSON -> 磨砂玻璃图标 SVG（工具原结构烘焙模糊），可选 resvg 渲染 PNG。

用法: render.py params.json out.svg [--png out.png]
params 示例:
{"shape":"square","palette":"blue","offset":[8,8],
 "glyph_path":"M1 16L7 10L12 14L19 5","glyph_box":[1,5,18,11],
 "glyph_x":0,"glyph_y":0,"glyph_scale":100}
glyph_path 在 20/24 网格坐标绘制；glyph_box=[x,y,w,h] 为其包围盒。
渲染 PNG 必须用 resvg（pip install resvg-py）；禁用忽略 feGaussianBlur 的渲染器。
"""
import json, sys

SHAPES = {
    # 形状视觉等大：以圆形直径 90.72 为准，方形/长方形放大到同等视觉占比
    "square": ('<rect x="10" y="10" width="84" height="84" rx="7"/>', (10, 10, 84, 84)),
    "wide":   ('<rect x="6" y="15" width="92" height="74" rx="7"/>', (6, 15, 92, 74)),
    "tall":   ('<rect x="15" y="6" width="74" height="92" rx="7"/>', (15, 6, 74, 92)),
    "circle": ('<circle cx="52" cy="52" r="45.36"/>', (10, 10, 84, 84)),
}
PALETTES = {
    "blue": ("#DFEEFF", "#7ACDF5", "#2674EF"), "mint": ("#E0FFF8", "#6DDDC7", "#16A896"),
    "violet": ("#F0E9FF", "#B7A1F5", "#7555DB"), "peach": ("#FFF1DD", "#FFC68A", "#EE9646"),
    "pink": ("#FFE8F3", "#F3A5CE", "#D9599B"), "gray": ("#F0F4FA", "#B5C5D8", "#5F7899"),
    "gold": ("#FFF0D8", "#DBA869", "#CF8B42"), "cyan": ("#DDF9FC", "#24D3EF", "#06B6D5"),
    "deepblue": ("#E4EBFF", "#4267D8", "#4267D8"), "coral": ("#FFE5E2", "#FF7067", "#F93838"),
}
STROKE = 6.4  # 定死，112 基准

def build(p):
    geo, (x, y, w, h) = SHAPES[p.get("shape", "square")]
    light, dark, back = PALETTES[p.get("palette", "blue")]
    dx, dy = p.get("offset", [8, 8])
    # 整体居中：后层与玻璃板并集中心对齐画布中心
    tx = 56 - (min(x, x + dx) + max(x + w, x + dx + w)) / 2
    ty = 56 - (min(y, y + dy) + max(y + h, y + dy + h)) / 2
    glyph = ""
    if p.get("glyph_path"):
        bx, by, bw, bh = p["glyph_box"]
        scale = min((0.6 * w - STROKE) / bw, (0.6 * h - STROKE) / bh, 2.2) * p.get("glyph_scale", 100) / 100
        cx, cy = x + w / 2 + p.get("glyph_x", 0), y + h / 2 + p.get("glyph_y", 0)
        glyph = (f'<g transform="translate({cx} {cy}) scale({scale:.4f}) '
                 f'translate({-(bx + bw / 2)} {-(by + bh / 2)})" fill="none" stroke="white" '
                 f'stroke-width="{STROKE / scale:.4f}" stroke-linecap="round" stroke-linejoin="round">'
                 f'<path d="{p["glyph_path"]}"/></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="112" height="112" viewBox="0 0 112 112"><defs>
<linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{light}"/><stop offset="1" stop-color="{dark}"/></linearGradient>
<linearGradient id="shine" x1="0" y1="0" x2="1" y2="1"><stop stop-color="white" stop-opacity=".2"/><stop offset=".55" stop-color="white" stop-opacity="0"/></linearGradient>
<clipPath id="clip">{geo}</clipPath>
<mask id="mask" maskUnits="userSpaceOnUse" x="-50" y="-50" width="212" height="212" style="mask-type:luminance"><rect x="-50" y="-50" width="212" height="212" fill="white"/><g fill="black">{geo}</g></mask>
<filter id="blur" filterUnits="userSpaceOnUse" x="-50" y="-50" width="212" height="212" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="11"/></filter></defs>
<g transform="translate({tx} {ty})"><g mask="url(#mask)"><g transform="translate({dx} {dy})" fill="{back}">{geo}</g></g>
<g clip-path="url(#clip)"><g filter="url(#blur)"><g transform="translate({dx} {dy})" fill="{back}">{geo}</g></g>
<rect width="112" height="112" fill="url(#glass)" opacity=".78"/><rect width="112" height="112" fill="url(#shine)"/></g>
<g fill="none" stroke="white" stroke-width="1" stroke-opacity=".35" stroke-linejoin="round" stroke-linecap="round">{geo}</g>{glyph}</g></svg>'''

if __name__ == "__main__":
    params = json.load(open(sys.argv[1]))
    svg = build(params)
    open(sys.argv[2], "w").write(svg)
    if "--png" in sys.argv:
        import resvg_py
        png = sys.argv[sys.argv.index("--png") + 1]
        open(png, "wb").write(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=336, height=336)))
    print("ok", sys.argv[2])
