---
name: glass-icon
description: 生成磨砂玻璃风格图标（三层：彩色偏移后层 + 毛玻璃板 + 白色线性图案），渲染后看图迭代调参，导出 SVG/PNG。用户要求做磨砂玻璃/毛玻璃图标、成套图标、调整图标图案位置大小或换配色时使用。
---

# 磨砂玻璃 Icon

> v0.2：references 已补齐（decide/layers/glyph-spec/palettes/visual-check/export），scripts/render.py 生成、scripts/audit.py 审计。

## 入口决策

先定四件事再动手：用途与实际显示尺寸、单个还是成套、图案来源（内置 30 个 > 用户上传 SVG/透明 PNG > 按 glyph-spec 新画）、配色语义。成套图标先定全套基线（偏移向量 / 描边 / 缩放），后续只许图案位置个体微调。

## 路由表（按任务只读一个 reference）

| 任务 | 读 |
|---|---|
| 做单个图标 | references/decide.md + references/layers.md |
| 成套图标 | references/palettes.md + references/glyph-spec.md |
| 画/补/审白色图案 | references/glyph-spec.md（必读，不省略） |
| 调位置/大小/重心 | references/visual-check.md（每次生成后必读） |
| 只换色 | references/palettes.md |
| 导出交付 | references/export.md |

## 铁律

- 画布 112×112；描边定死 6.4px（渲染值），白色圆端点圆连接；新图案 24×24 网格。
- 图案修正量相对形状视觉中心报（glyphX/glyphY），不相对画布中心。
- 生成后必须渲染看图：112 原尺寸 + 3× 放大 + 浅/深底并排。结论落成参数修正（如 `glyphX +2.0, glyphY -1.5, 原因：…`），不许只写感觉。
- 修正循环最多 4 轮；单轮 |ΔglyphX/Y| ≤ 4px、缩放变化 ≤10%；同一参数反向修正两次取中间值锁定。
- 没定的数值不要编：停下来列清单问用户。
