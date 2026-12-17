# 选稿与交付

所有命令在 glass-icon 目录运行，示例路径替换为真实项目路径。用独立的新目录保存每次导出。**以最后一次核对过的图稿为准。** 校样阶段给 make.py 或 proof.py 加 `--review-only`，输出路径指向独立的临时工作区，只写校样、参数和候选。正式导出时去掉该选项，指定全新的交付路径。已有内容时请另选目录，保留旧文件。

默认只交付一个目录，顶层仅有 `svg/`、`png/`、`params.json` 和 `review.html`。仅当用户要求压缩包时加 `--zip`，交付目录中将只有 `icons.zip`，压缩包根目录保留相同四项。**不要再解压到交付目录或复制到 icons/。** 检查 ZIP 时直接读取清单或在临时目录解压。

## 1　选择正确的输入

| 最终采用的版本 | 给 proof.py 的输入 |
|---|---|
| 本轮所有原稿 | 本轮 params.json |
| 只选部分原稿 | 本轮 params.json，追加 `--only 英文ID1 英文ID2`，ID 来自 name |
| 采用某个候选 | 本轮 candidates/ 里对应的 JSON，包含后层候选 |
| 一批中既有原稿又有候选 | 将选定的参数对象按顺序组成一个 JSON 数组，逐项核对 name 唯一。也可用下面的协作导出 |

### 只选原稿中的两枚

```sh
python3 scripts/proof.py ../glass-job/review/params.json ../glass-job/final --only account accounts
```

`--only` 只筛选传入的参数，不会自动采用候选。省略它会输出传入的全部条目。仅在用户指定其他尺寸时用 `--sizes` 覆盖默认清单，例如 `--sizes 64 256`。

### 改用候选

下例复现学位帽加对勾的反例。若标题仅为“学习”，对照后决定保留帽面斜线，可以在看过候选后运行第二条。若必须表达“完成”，按 [新主题示例](new-topic.md) 保留动作再换底板。

```sh
python3 scripts/gallery.py study-blue --glyph check --out ../glass-job/compare
python3 scripts/proof.py ../glass-job/compare/candidates/study-blue-check.json ../glass-job/selected
```

### 协作导出

需要多人确认时在 review.html 逐项选择并保存 decisions.json。只选网页按钮不会改写原稿。未选择、待看图和退回项会跳过。核对导出的数量与项目清单一致。

```sh
python3 scripts/proof.py ../glass-job/decisions.json ../glass-job/selected --decisions
```

## 2　验收最后一轮

- 打开脚本打印的临时校样路径，查看 review.html 或 proof-*.png，确认业务含义、名称、版本和深浅底。默认先看 64px，再看 128px 和 512px。额外尺寸需另看成品。发现问题返回 [主流程](../SKILL.md) 第 9 步。
- 每枚默认只有 `svg/<name>.svg` 和 `png/{64,128,512}/<name>.png` 共四个文件。按名称逐一核对数量、尺寸和透明度。SVG 根节点宽高均为 64，保留原始 viewBox 和几何坐标。各档 PNG 直接按目标尺寸渲染 SVG，禁止拉大低分辨率位图。
- 只交定稿。单一格式时只交用户指定的目录或文件。每批只保留一份 params.json 和一份 review.html。用交付的 params.json 可直接重跑 proof.py，或搭配 --only 选一部分复用。
- 打开交付的 review.html 确认所有图标和标题与定稿一致。页面内嵌选中的 SVG，可离线切换背景和放大。工作区同名页面用于内部检查，包含检测数据和候选。不要用它替换交付总览。proof.json、proof-*.png、candidates/ 和 decisions.json 均不交付。
- 单个对象的 SVG 草稿可用 `python3 scripts/render.py ../glass-job/one.json ../glass-job/one.svg`，追加 `--png ../glass-job/one.png --size 64` 可渲染单张 PNG。无法查看实图时标为未验收。
