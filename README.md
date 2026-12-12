# 磨砂玻璃 Icon Skill

把 [Glassmorphismicon_tool](https://github.com/qzhang8365-lgtm/Glassmorphismicon_tool) 的手动拼装流程改造成 Agent Skill：用户描述需求，模型选形状、配色、后层偏移和白色图案，渲染后看图判断视觉重心，迭代调参到通过，导出 SVG / PNG（112px 基准）。

## 三层结构

1. **后层**：彩色形状，偏移方向 up / down / ne / se，距离 0–16px，默认 se / 8px
2. **中层**：毛玻璃板——后层形状的模糊副本（stdDeviation=11）clip 进玻璃板形状，叠渐变罩与高光
3. **前层**：白色线性图案，圆端点/圆连接，描边定死 6.4px（112 基准），24×24 网格

核心难点在视觉检查：白色图案有时放形状视觉中心即可，有时要根据后层偏移和玻璃板形状做视觉偏移。没法用公式算，必须由有图像识别能力的模型看渲染图判断，输出具体参数修正，循环到通过。

## 状态

- [x] 结构草案（见 `docs/结构草案.md`）：三层参数表、文件结构、视觉检查清单、修正循环
- [x] 已定：描边定死 6.4px、新图案 24 网格、复杂度上限由现有 30 个图案反推
- [x] references：glyph-spec 独立规范、layers 三层参数、visual-check 视觉检查（decide/palettes/export 待补）
- [x] render + audit 脚本（resvg 渲染；审计按 glyph-spec 数值拦截线）
- [ ] 宿主确定（Muse / Codex / 通用）

## 说明

工作流思路借鉴 Jaksenc/icon-design（MIT），文字、代码、示例全部原创。内嵌形状/图案数据来自原工具，公开范围待权利人确认，故本仓库先设为私有。
