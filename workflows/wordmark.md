# 英文名称与缩写

选择电脑是为了使用 90 × 65 的矩形屏幕。文字排在屏幕内，底座不计入垂直居中的范围。不要为了抽象语义把 DevOps 变为循环，把 FineBI 简写为 BI，或把 ITSM 换成工单。用户给出其他明确要求时按要求处理。

## 复现

在技能目录执行 `python3 scripts/make.py --wordmark DevOps平台 FineBI ITSM --review-only --out /path/to/preview`。可追加 `--palette mint`。验收后按 [选稿与交付](export.md) 导出。支持新的英文名称，如 CRM、ERP、SaaS、H5 和 B2B。多词名称作为同一参数加引号。--all 仍指固定的 75 个配方，开放名称单独生成。

自定义标题和完整字标可以分别给出。只用 wordmark，不混用 glyph、glyph_scale、glyph_path 或平移参数。

```json
{"name":"devops","label":"DevOps平台","shape":"computer","wordmark":"DevOps","style":"flat","palette":"blue"}
```

按用户给出的大小写逐字符核对。命令行会分离末尾的“平台”“系统”“工具”“应用”。如标题含其他中文，只取明确给出的英文系统名作为 wordmark，完整标题另存 label。名称含不支持的文字时明确提示并按原文字形补画，不得漏字或替换。内置路径覆盖 A–Z、a–z、0–9、内部空格及 + - . / _ &，无需系统字体。

## 排版和验收

1. 按字形宽度、字距和端点计算行宽。112px 画布内屏幕两侧各留至少 7px。整行只允许等比例缩放，所有字母使用同一缩放值和统一描边。不得单独拉宽、压窄或拔高字形，也不要将矢量转轮廓后再做非等比变形。长名称用字距和统一线宽调整，短名称限制字号。DevOps 和 FineBI 有独立字距校样。
2. 文字与普通图案分开检查。核对 64、128 和 512px 的深浅底。关注小写 e 的开口、B 的两个孔、i 的点、I 与相邻笔画、p 的下伸部分。缩小后有细节损失时给出提示，不自动把文字改短，不按普通图案的面积上限缩小。
3. 28px 仅用于内部极小尺寸测试，此时不保证较长名称的每一个内孔都能显示。保留完整拼写，配入口标题，或在允许时增大实际展示尺寸。校样目录中的 proof.json 记录留白和阈值检查，阅读校样后再交付。

运行 `python3 tests/run.py wordmark` 检查名称还原、电脑的前后层、安全距离、缩小后的变化和不支持字符的报错。

## 中英文混合标题

例如“APM监控”需要完整展示缩写时，在工作目录保存下面的 apm.json，保留全称作标题。若用户要的是监控波形图案，改走 [新主题流程](new-topic.md)。

```json
{"name":"apm","label":"APM监控","shape":"computer","wordmark":"APM","style":"flat","palette":"blue"}
```

运行 `python3 scripts/proof.py ../glass-job/apm.json ../glass-job/apm-review --review-only`，然后回到 [第 8 步](../SKILL.md)。已有 AI 图案按配方生成。英文产品名与配方 ID 冲突时显式用 --wordmark。
