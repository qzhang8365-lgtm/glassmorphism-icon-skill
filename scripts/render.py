#!/usr/bin/env python3
"""稳定生成磨砂玻璃图标：参数 JSON -> SVG，可选 resvg 渲染 PNG。

用法: render.py params.json out.svg [--png out.png]
params: {"shape":"folder","glyph":"trend","palette":"blue","offset":[8,8],
         "glyph_x":0,"glyph_y":0,"glyph_scale":100}
shape/glyph 用 assets/shapes.json、assets/glyphs.json 的 key；
也兼容旧 glyph_path+glyph_box。图案与玻璃层视觉居中、按板等比（52%）。
"""
import json, os, sys

ROOT = os.path.join(os.path.dirname(__file__), '..')
SHAPES = json.load(open(os.path.join(ROOT, 'assets/shapes.json')))
GLYPHS = json.load(open(os.path.join(ROOT, 'assets/glyphs.json')))
PALETTES = {
    "blue": ("#DFEEFF", "#7ACDF5", "#2674EF"), "mint": ("#E0FFF8", "#6DDDC7", "#16A896"),
    "violet": ("#F0E9FF", "#B7A1F5", "#7555DB"), "peach": ("#FFF1DD", "#FFC68A", "#EE9646"),
    "pink": ("#FFE8F3", "#F3A5CE", "#D9599B"), "gray": ("#F0F4FA", "#B5C5D8", "#5F7899"),
    "gold": ("#FFF0D8", "#DBA869", "#CF8B42"), "cyan": ("#DDF9FC", "#24D3EF", "#06B6D5"),
    "deepblue": ("#E4EBFF", "#4267D8", "#4267D8"), "coral": ("#FFE5E2", "#FF7067", "#F93838"),
}
STROKE = 6.4
# 形状视觉中心修正（玻璃板 bbox 内的 cy 比例），来自工具 defaultGlyphCenter
CENTER_Y = {'bubble': 0.433, 'bookmarkFigma': 0.44, 'gem': 0.40,
            'assetUser': 0.70, 'assetLocation': 0.43,
            'folder': 0.56, 'assetHome': 0.60, 'assetStar': 0.56}
# 特殊形状默认后层偏移距离
DEFAULT_OFFSET = {'lock': [0, 0], 'gem': [0, 0], 'computer': [0, 0]}

def build(p):
    shape = SHAPES[p.get('shape', 'square')]
    geo, (x, y, w, h) = shape['markup'], [float(v) for v in shape['bbox']]
    back_geo = shape.get('back_markup', geo)
    light, dark, back = PALETTES[p.get('palette', 'blue')]
    dx, dy = p.get('offset', DEFAULT_OFFSET.get(p.get('shape', 'square'), [8, 8]))
    bdx, bdy = shape.get('back_offset', [0, 0]); dx, dy = dx + bdx, dy + bdy
    ux, uy, uw, uh = shape.get('union_bbox', [x, y, w, h])
    tx = 56 - (min(ux, ux + dx) + max(ux + uw, ux + dx + uw)) / 2
    ty = 56 - (min(uy, uy + dy) + max(uy + uh, uy + dy + uh)) / 2 + shape.get('shape_dy', 0)
    cx, cy = shape.get('center', [x + w / 2, y + h * CENTER_Y.get(p.get('shape', ''), 0.5)])
    ss0 = shape.get('shape_scale', 1)
    cx, cy = 52 + (cx - 52) * ss0, 52 + (cy - 52) * ss0
    cx += p.get('glyph_x', 0); cy += p.get('glyph_y', 0)
    glyph = ''
    if p.get('glyph'):
        g = GLYPHS[p['glyph']]
        bx, by, bx2, by2 = g['bbox']
        bw, bh = max(bx2 - bx, 1), max(by2 - by, 1)
        ss = shape.get('shape_scale', 1)
        safe_w, safe_h = [v * ss for v in shape.get('safe_box', [0.52 * w, 0.52 * h])]
        scale = min(0.52 * w / bw, 0.52 * h / bh, (safe_w - STROKE) / bw, (safe_h - STROKE) / bh) * p.get('glyph_scale', 100) / 100
        solid = g['type'] == 'solid'
        glyph = (f'<g transform="translate({cx:.2f} {cy:.2f}) scale({scale:.4f}) '
                 f'translate({-(bx + bw / 2):.2f} {-(by + bh / 2):.2f})" '
                 f'fill="{"white" if solid else "none"}" stroke="{"none" if solid else "white"}" '
                 f'stroke-width="{STROKE / scale:.3f}" stroke-linecap="round" stroke-linejoin="round">'
                 f'{g["markup"]}</g>')
    elif p.get('glyph_path'):
        bx, by, bw, bh = p['glyph_box']
        ss = shape.get('shape_scale', 1)
        safe_w, safe_h = [v * ss for v in shape.get('safe_box', [0.52 * w, 0.52 * h])]
        scale = min(0.52 * w / bw, 0.52 * h / bh, (safe_w - STROKE) / bw, (safe_h - STROKE) / bh) * p.get('glyph_scale', 100) / 100
        glyph = (f'<g transform="translate({cx:.2f} {cy:.2f}) scale({scale:.4f}) '
                 f'translate({-(bx + bw / 2)} {-(by + bh / 2)})" fill="none" stroke="white" '
                 f'stroke-width="{STROKE / scale:.3f}" stroke-linecap="round" stroke-linejoin="round">'
                 f'<path d="{p["glyph_path"]}"/></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="112" height="112" viewBox="0 0 112 112"><defs>
<linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{light}"/><stop offset="1" stop-color="{dark}"/></linearGradient>
<linearGradient id="shine" x1="0" y1="0" x2="1" y2="1"><stop stop-color="white" stop-opacity=".2"/><stop offset=".55" stop-color="white" stop-opacity="0"/></linearGradient>
<clipPath id="clip">{geo}</clipPath>
<mask id="mask" maskUnits="userSpaceOnUse" x="-50" y="-50" width="212" height="212" style="mask-type:luminance"><rect x="-50" y="-50" width="212" height="212" fill="white"/><g fill="black">{geo}</g></mask>
<filter id="blur" filterUnits="userSpaceOnUse" x="-50" y="-50" width="212" height="212" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="11"/></filter></defs>
<g transform="translate({tx:.2f} {ty:.2f})"><g transform="translate(52 52) scale({shape.get('shape_scale', 1)}) translate(-52 -52)"><g mask="url(#mask)"><g transform="translate({dx} {dy})" fill="{back}">{back_geo}</g></g>
<g clip-path="url(#clip)"><g filter="url(#blur)"><g transform="translate({dx} {dy})" fill="{back}">{back_geo}</g></g>
<rect width="112" height="112" fill="url(#glass)" opacity=".78"/><rect width="112" height="112" fill="url(#shine)"/></g>
<g fill="none" stroke="white" stroke-width="1" stroke-opacity=".35" stroke-linejoin="round" stroke-linecap="round">{geo}</g></g>{glyph}</g></svg>'''

if __name__ == '__main__':
    params = json.load(open(sys.argv[1]))
    svg = build(params)
    open(sys.argv[2], 'w').write(svg)
    if '--png' in sys.argv:
        import resvg_py
        png = sys.argv[sys.argv.index('--png') + 1]
        open(png, 'wb').write(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=336, height=336)))
    print('ok', sys.argv[2])
