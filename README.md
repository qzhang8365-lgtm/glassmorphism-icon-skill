# glass-icon · 扁平毛玻璃图标 v1.1.0

给 Agent 一个入口名称、用途和显示尺寸。它会先查已有图标，必要时设计新组合，查看小尺寸校样后交付 **SVG 和透明 PNG**。组件库基准为 64 × 64。每枚交付 1 份 SVG 和 64、128、512 px 各 1 份透明 PNG。每批共用一个参数文件和一个离线图标总览。

> **Agent 从 [SKILL.md](SKILL.md) 第 0 步开始。** 遇到新业务，照着 [培训签到示例](workflows/new-topic.md) 完成一次选型、返工和导出。每次只读当前步骤需要的文件。

## 可以直接这样提需求

> 做一枚「培训签到」入口图标，用在员工端列表，旁边有标题。要能看出签到动作，交付 SVG 和 64、128、512 px 透明 PNG。

已有入口只需说「用 glass-icon 生成账户和账户总览」。缩写可以说「用电脑屏幕完整展示 DevOps、FineBI、ITSM」。有指定配色、必须出现的符号或参考图时一起提供。

新业务需要独特轮廓时，可以在 [一份 JSON 中画前板、后板和图案](workflows/custom.md)。参数可跨机器复用，不修改内置形状库。

## 从需求到交付

1. **明确含义**　记下对象、动作、必留信息、实际尺寸和输出格式。
2. **选择路径**　查同款。命中就复用配方。英文名称用完整字标。有指定素材先核对素材。新主题从相近图形开始。
3. **确定构图**　选外形，再决定后层的作用，最后选白色图案。若怎么移动都贴边，改选图案。必须保留的符号挤不下时换前板。
4. **看图验收**　遮住标题看 64px 和实际使用尺寸，对照深浅底。检查脚本给出提示，由能看图的 Agent 判断是否合适。
5. **选稿交付**　将选定参数单独输出到新目录。核对名称、数量、透明底和尺寸后，交付定稿、参数和图标总览。没有看过实图的稿件标为未验收。

## 首次使用先检查环境

把解压得到的 glass-icon 文件夹整体放入宿主技能目录，只保留一个同名版本。以下命令均在此文件夹下运行。需要能执行 Python 的宿主。安装 Skill 只会复制文件，Python 库由运行它的解释器提供。

| 需要的能力 | 依赖 |
|---|---|
| 列出配方、生成 SVG 草稿、核对 SVG 基准 | Python 3.9+ 标准库 |
| 单独运行 render.py 导出 PNG | Python 3.10+ 和 resvg-py ≥ 0.5.0 |
| 导出 SVG 和透明 PNG，生成内部校样并做视觉检测 | Python 3.10+、Pillow ≥ 9.2、resvg-py ≥ 0.5.0 |

推荐 Python 3.11。Pillow 的导入名为 PIL，resvg-py 的导入名为 resvg_py。完整流程只声明这两个第三方运行库。安装时使用 pip 和 venv，运行时无需联网。库的可用版本取决于操作系统、CPU 和 Python 版本。

```sh
python3 scripts/doctor.py
```

看到“64px 透明 PNG 渲染通过”就跳到试跑。若提示缺库，先找项目已有的 Python 环境。仍缺少时，在允许安装依赖的环境里执行下面的命令。把 ../.glass-icon-env 换成可写的专用环境路径。不要写入 Skill 本身。

```sh
python3 scripts/doctor.py --install ../.glass-icon-env
```

该命令创建或复用虚拟环境，按 requirements.txt 安装缺失的二进制包并复测。**从此用它输出的 Python 路径代替所有命令开头的 python3**。macOS 或 Linux 通常是 `../.glass-icon-env/bin/python`，Windows 通常是 `..\.glass-icon-env\Scripts\python.exe`。同一环境只需安装一次。不同 Agent 若使用独立沙盒，需要在各自环境中检查。

遇到网络限制或没有安装权限时，见 [环境排查与离线安装](workflows/environment.md)。不能安装时仍可生成 SVG 草稿，明确说明未完成 PNG 和视觉验收。

## 试跑

```sh
python3 scripts/verify.py
python3 scripts/make.py 账户 账户总览 --review-only --out ../glass-job/review
```

示例中的 `../glass-job` 代表可写的独立工作目录。实际创作请换成项目内的新目录，避免与其他任务混用。打开 `review/review.html` 或 `review/proof-01.png`。账户是梯形盖板，账户总览是人物胸前三柱。确认两枚都选用后运行下方命令。

```sh
python3 scripts/proof.py ../glass-job/review/params.json ../glass-job/final --only account accounts
```

**只交付 final 内的四项。** 本例包含 2 份 SVG、6 份 PNG 和 2 个整批共用的文件。

```text
final/
├── params.json
├── review.html
├── svg/        account.svg, accounts.svg
└── png/
    ├── 64/     account.png, accounts.png
    ├── 128/    account.png, accounts.png
    └── 512/    account.png, accounts.png
```

打开 final/review.html 即可离线查看整批图标和名称，支持深浅背景和点击放大。final/params.json 保存定稿参数。检测数据、proof 文件和候选只留在临时工作区。

需要压缩包时，在最后一条命令中指定新的空目录并加 `--zip`，只输出 `icons.zip`。两种交付方式选一种。想选改稿、只交 SVG 或追加尺寸，见 [交付说明](workflows/export.md)。

## 文件放在哪里

| 入口 | 什么时候看 |
|---|---|
| [SKILL.md](SKILL.md) | Agent 每次执行的顺序、跳转条件和返工表 |
| [workflows](workflows/new-topic.md) | 新业务、英文名称、选稿交付的操作示例 |
| [rules](rules/visual-check.md) | 简化轮廓、前后层、白色图案、视觉验收的判断标准 |
| [references](references/gallery.md) | 28 份 SVG 构图参考、配色、图层及图案索引 |
| assets | 配方、矢量路径和复现基准，普通生成无需修改 |
| scripts | 生成、校样、筛查和导出脚本 |
| [tests](tests/validation.md) | 维护者验证版本时使用，日常制图无需跑完整回归 |

v1.1.0 · 75 个固定配方、28 份 SVG 参考。以 64 px 为组件基准，区分内部验收和交付总览。

## 来源

本项目基于 [Glassmorphismicon_tool](https://github.com/qzhang8365-lgtm/Glassmorphismicon_tool) 的图形与配色，工作流思路借鉴 [Jaksenc/icon-design](https://github.com/Jaksenc/icon-design)（MIT）。
