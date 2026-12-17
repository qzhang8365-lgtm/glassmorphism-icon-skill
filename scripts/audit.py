#!/usr/bin/env python3
"""图案审计：按 rules/glyph-spec.md 的数值拦截线检查一个新画/上传图案。

用法: audit.py glyph.json
glyph.json: {"name":"trend","grid":24,
  "strokes":[{"d":"M3 17L9 10L14 14L21 6"}],          # 描边笔画，语义计数
  "fills":[{"d":"M12 4L20 19L4 19Z"}]}                # 实心元素（可选）
输出每项 PASS / FLAG（需说明理由+小尺寸辨识）/ FAIL（打回），退出码 0/1/2。
"""
import json, re, sys

TOKEN = re.compile(r'[MLHVCQAZ]|[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?')
COUNT = dict(M=2,L=2,H=1,V=1,C=6,Q=4,A=7,Z=0)

def parse(d):
    """Absolute commands only. Never join disjoint subpaths or curve controls as lines."""
    if TOKEN.sub('',d).strip(' ,\t\r\n'):
        raise ValueError('请先把路径转换成绝对命令 M L H V C Q A Z')
    tokens=TOKEN.findall(d)
    if not tokens or tokens[0]!='M':
        raise ValueError('路径须以 M 开始')
    points, lines = [], []
    i = segments = turns = moves = 0
    cmd = prev = None
    curved = False
    while i<len(tokens):
        if tokens[i] in COUNT:
            cmd=tokens[i]
            i+=1
        if cmd is None: raise ValueError('缺少命令')
        count=COUNT[cmd]
        args=list(map(float,tokens[i:i+count]))
        if len(args)!=count: raise ValueError('坐标数量不完整')
        i+=count
        if cmd=='M':
            origin=cur=tuple(args)
            points.append(cur)
            moves+=1
            prev=None
            cmd='L'
            continue
        if cmd in 'CQA':
            # Arc extrema and Bezier extrema require checking the rendered mask.
            curved=True
            prev=None
            cur=tuple(args[-2:])
        else:
            if cmd=='H': end=(args[0],cur[1])
            elif cmd=='V': end=(cur[0],args[0])
            elif cmd=='Z': end=origin; cmd=None
            else: end=tuple(args)
            dx,dy=end[0]-cur[0],end[1]-cur[1]
            if dx or dy:
                lines.append((cur,end))
                if prev and (abs(prev[0]*dy-prev[1]*dx)>1e-7 or prev[0]*dx+prev[1]*dy<0): turns+=1
                prev=(dx,dy)
            cur=end
        points.append(cur)
        segments+=1
    if not lines and not curved: raise ValueError('没有有效线段')
    return points,segments,turns,curved,moves,lines

def audit(g):
    grid = g.get("grid", 24)
    if grid!=24: return [("FAIL","先归一化到 24 网格")]
    live = (2, grid - 2)
    strokes, fills = g.get("strokes", []), g.get("fills", [])
    results = []
    def add(level, msg): results.append((level, msg))

    n = len(strokes) + len(fills)
    if n == 0: add("FAIL", "没有图案元素")
    elif n <= 3: add("PASS", f"语义笔画 {n} ≤3")
    elif n <= 5: add("FLAG", f"语义笔画 {n} 在 4–5：须说明理由并过 28px 辨识")
    else: add("FAIL", f"语义笔画 {n} >5 硬上限")

    all_pts, straight = [], []
    for kind, items in (("描边", strokes), ("实心", fills)):
        for it in items:
            try:
                pts, segs, turns, curve, subs, lines = parse(it["d"])
            except (KeyError,TypeError,ValueError) as error:
                add("FAIL",f"路径不能审计：{error}")
                continue
            if kind=="描边": straight.extend(lines)
            all_pts += pts
            if subs > 1: add("FLAG", f"{kind}元素含 {subs} 个子路径，确认语义笔画计数无误")
            if curve:
                add("FLAG","曲线仅核对端点，请看渲染图确认曲线极值与边距")
                if segs > 5: add("FLAG", f"曲线元素 {segs} 段：曲线以单条连续为主，从严检查")
            elif segs > 9:
                add("FAIL", f"折线 {segs} 段 >9 上限")
            elif turns > 5:
                add("FLAG", f"折线转折 {turns} 次 >5：正交折线可放宽，斜线从严")

    if all_pts:
        xs, ys = [p[0] for p in all_pts], [p[1] for p in all_pts]
        if min(xs) < live[0] or max(xs) > live[1] or min(ys) < live[0] or max(ys) > live[1]:
            add("FAIL", f"包围盒 x[{min(xs)},{max(xs)}] y[{min(ys)},{max(ys)}] 越出活区 [{live[0]},{live[1]}]（含描边另留半线宽）")
        else:
            add("PASS", f"路径端点在活区内 x[{min(xs)},{max(xs)}] y[{min(ys)},{max(ys)}]")

    # 平行线间距：只查同层并列线（长度相近、投影重叠过半），框线与框内短线不算
    for axis, label in ((1, "水平线"), (0, "垂直线")):
        segs = []
        for a, b in straight:
                if a[axis] == b[axis] and a[1 - axis] != b[1 - axis]:
                    lo, hi = sorted((a[1 - axis], b[1 - axis]))
                    segs.append((a[axis], lo, hi))
        gaps = []
        for i in range(len(segs)):
            for j in range(i + 1, len(segs)):
                c1, lo1, hi1 = segs[i]; c2, lo2, hi2 = segs[j]
                if c1 == c2: continue
                len1, len2 = hi1 - lo1, hi2 - lo2
                overlap = min(hi1, hi2) - max(lo1, lo2)
                if overlap > 0.5 * min(len1, len2) and max(len1, len2) < 1.5 * min(len1, len2):
                    gaps.append(round(abs(c2 - c1), 2))
        if gaps and min(gaps) < 8.4:
            add("FLAG", f"{label}中心距最小 {min(gaps)} <8.4 单位：小尺寸可能糊，须过 28px 辨识")
        elif gaps:
            add("PASS", f"{label}中心距最小 {min(gaps)} ≥8.4")

    if fills:
        add("FLAG", "含实心元素，请看 proof.json 的覆盖率并与同套图标对照")
    add("INFO", "数值审计不替代视觉关：实际尺寸 + 28px + 浅/深底并排看（visual-check.md）")
    return results

if __name__ == "__main__":
    g = json.load(open(sys.argv[1], encoding="utf-8"))
    results = audit(g)
    print(f"== {g.get('name', 'glyph')} ==")
    for level, msg in results:
        print(f"[{level}] {msg}")
    sys.exit(2 if any(l == "FAIL" for l, _ in results) else 1 if any(l == "FLAG" for l, _ in results) else 0)
