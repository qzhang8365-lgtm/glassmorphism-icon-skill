#!/usr/bin/env python3
"""图案审计：按 references/glyph-spec.md 的数值拦截线检查一个新画/上传图案。

用法: audit.py glyph.json
glyph.json: {"name":"trend","grid":24,
  "strokes":[{"d":"M3 17L9 10L14 14L21 6"}],          # 描边笔画，语义计数
  "fills":[{"d":"M12 4L20 19L4 19Z"}]}                # 实心元素（可选）
输出每项 PASS / FLAG（需说明理由+小尺寸辨识）/ FAIL（打回），退出码 0/1/2。
"""
import json, re, sys

CMD = re.compile(r'([MLHVCQAZ])\s*([^MLHVCQAZ]*)', re.I)
NUM = re.compile(r'-?\d*\.?\d+')

def parse(d):
    """返回 (点列表, 线段数, 转折数, 是否含曲线, 子路径数)。曲线用控制点近似包围盒。"""
    pts, segs, turns, curve, subs, cur, prev_dir = [], 0, 0, False, 0, (0, 0), None
    for cmd, args in CMD.findall(d):
        nums = [float(n) for n in NUM.findall(args)]
        c = cmd.upper()
        if c == 'M':
            subs += 1
            for i in range(0, len(nums), 2):
                cur = (nums[i], nums[i + 1]); pts.append(cur)
                if i > 0: segs += 1
        elif c == 'L':
            for i in range(0, len(nums), 2):
                nxt = (nums[i], nums[i + 1])
                direction = (round(nxt[0] - cur[0], 6), round(nxt[1] - cur[1], 6))
                if prev_dir and direction != prev_dir: turns += 1
                prev_dir, cur = direction, nxt; pts.append(cur); segs += 1
        elif c in 'HV':
            for n in nums:
                cur = (n, cur[1]) if c == 'H' else (cur[0], n)
                pts.append(cur); segs += 1
        elif c in 'CQ':
            curve = True
            step = 6 if c == 'C' else 4
            for i in range(0, len(nums) - step + 1, step):
                for j in range(0, step, 2):
                    pts.append((nums[i + j], nums[i + j + 1]))
                cur = pts[-1]; segs += 1
        elif c == 'A':
            curve = True
            for i in range(0, len(nums) - 6, 7):
                cur = (nums[i + 5], nums[i + 6]); pts.append(cur); segs += 1
        elif c == 'Z':
            segs += 1
    return pts, segs, turns, curve, subs

def audit(g):
    grid = g.get("grid", 24)
    live = (2, grid - 2) if grid == 24 else (0, grid)
    strokes, fills = g.get("strokes", []), g.get("fills", [])
    results = []
    def add(level, msg): results.append((level, msg))

    n = len(strokes) + len(fills)
    if n == 0: add("FAIL", "没有图案元素")
    elif n <= 3: add("PASS", f"语义笔画 {n} ≤3")
    elif n <= 5: add("FLAG", f"语义笔画 {n} 在 3–5：须说明理由并过 28px 辨识")
    else: add("FAIL", f"语义笔画 {n} >5 硬上限")

    all_pts = []
    for kind, items in (("描边", strokes), ("实心", fills)):
        for it in items:
            pts, segs, turns, curve, subs = parse(it["d"])
            all_pts += pts
            if subs > 1: add("FLAG", f"{kind}元素含 {subs} 个子路径，确认语义笔画计数无误")
            if curve:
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
            add("PASS", f"包围盒在活区内 x[{min(xs)},{max(xs)}] y[{min(ys)},{max(ys)}]")

    # 平行线间距：只查同层并列线（长度相近、投影重叠过半），框线与框内短线不算
    for axis, label in ((1, "水平线"), (0, "垂直线")):
        segs = []
        for it in strokes:
            pts, *_ = parse(it["d"])
            for a, b in zip(pts, pts[1:]):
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
        add("FLAG", "含实心元素：量白色像素覆盖率，与现有实心图案最大值比对，超标给人看")
    add("FLAG", "数值审计不替代视觉关：实际尺寸 + 28px + 浅/深底并排看（visual-check.md）")
    return results

if __name__ == "__main__":
    g = json.load(open(sys.argv[1]))
    results = audit(g)
    print(f"== {g.get('name', 'glyph')} ==")
    for level, msg in results:
        print(f"[{level}] {msg}")
    sys.exit(2 if any(l == "FAIL" for l, _ in results) else 1 if any(l == "FLAG" for l, _ in results) else 0)
