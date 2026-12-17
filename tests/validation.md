# 安装与验证

把 ZIP 解压得到的 glass-icon 文件夹整体放入宿主能发现技能的目录，确保 SKILL.md 位于这一层并保留 assets、scripts、references。避免让宿主同时加载多个同名版本。脚本相对自身定位资源，不依赖作者目录、浏览器、网络服务或聊天记录。需支持 Python 命令行。纯 SVG 使用 Python 3.9+。PNG、校样与测试需要 Python 3.10+ 和 requirements.txt 中的两个库。先按 [环境说明](../workflows/environment.md) 运行 doctor.py。

## 快速自检

在本技能目录运行 `python3 scripts/verify.py`。只用标准库，核对输入覆盖、中文名与英文 ID 映射、SVG XML，以及 75 个配方和 26 种 AI 轮廓的 SHA-256。另将 28 个 [SVG 参考](../references/gallery.md) 与对应配方逐字节比对。失败时按报错定位更改，先看图确认，勿直接用新输出覆盖基准。基准约束 SVG 字节，PNG 的抗锯齿可能受平台和渲染器影响。

## 维护者入口

执行 `python3 tests/run.py` 运行所有专项检查，或按下方名称只运行一项。普通创作无需运行全部测试。自 v0.12.0 起，原 scripts/check_*.py 移到 tests/，统一从 run.py 调用。

## 完整回归

在虚拟环境安装 requirements.txt 后执行 `python3 scripts/verify.py --full /path/to/check --jobs 2`。26 种通用轮廓各遍历 30 个原图案加 dot 单点，每组分别套用 10 个原工具色板，按 28 和 112px 独立栅格化。matrix.json 记录尺寸、数量、异常、各行轮廓和各列图案。matrix.png 是 28px 冰蓝组合总览。全量检查含 XML、画布边缘、空白、尺寸、调色结果差异与 112px 的前板内缩 4px 检查。cameraBlue 的摄影机专色由固定配方另验。

用 `python3 scripts/make.py --all --review-only --out /path/to/review` 生成 75 个用途的深浅底实图，打开 proof-*.png。低对比提示需人工判断。组合遍历不代表所有搭配都有合适的语义，复杂图案塞入小三角和星形等空间时尤其需看实际大小。非默认缩放、偏移、自绘图案和新用户需求应单独复核。

## 视觉回归

安装 PNG 依赖后运行 `python3 tests/run.py visual`。包含等面积不同间距的自绘路径、故意偏移、过密笔画、时钟有意偏移、越界和面积偏重，再对 806 组底板与图案做视觉筛查。输出统计是待复核数量，不能代替感知测试。颜色和格式的全量检查仍使用 verify.py --full。

运行 `python3 tests/run.py placement` 检查八个专用前板上的 248 种组合、三种应换图案的反例，以及应保留图案只平移的对照。留白提示和结构提示供看图复核。

运行 `python3 tests/run.py rear` 检查基础组合、三个组件、换字标时的后层稳定性、12 个故意异常的对照和 5 个独立结构。相同前后轮廓共用测量缓存。完整色板矩阵仅覆盖 26 × 31 基础组合，三个组件、八个专用轮廓和摄影机专色另按配方检查。

运行 `python3 tests/run.py outline` 验证 75 个已有轮廓、锁扣开口、人物单弧和两种反例。新主题先按 [简化规则](../rules/simplify.md) 比较语义，再检查剪影和空隙。

运行 `python3 tests/run.py fit` 复测四个旧稿、改名和换色的对照、独立尖角样例以及九个业务定稿。用 [适配规则](../rules/mark-fit.md) 解释提示。

完整英文名称另执行 `python3 tests/run.py wordmark`，详见 [字标校样](../workflows/wordmark.md)。

运行 `python3 tests/run.py contour` 验证[前板和图案的几何关系](../rules/contour.md)，包括两种圆形旧稿、矩形选用稿、独立弧线、斜边间距和重复轮廓。

运行 `python3 tests/run.py delivery` 验证固定图标、完整字标、新主题提示、按 ID 选稿、候选复测和素材包。检查定稿参数复现、总览内嵌图标与定稿逐字节一致、无内部检测数据、校样与素材分离、目录与 ZIP 互斥、64px SVG 画布、透明通道、三档尺寸和逐张矢量渲染一致性。28px 矩阵仅用于内部极限测试。示例只在临时目录运行。

## 自绘轮廓

运行 `python3 tests/run.py custom` 测试自绘路径边界、叠层方向、部件保护、内孔、白色图案与前板间距、同组重复提示、无依赖 SVG 草稿及交付参数复现。示例和临时测试图形不会注册到默认配方库。几何测试无法确认业务含义，仍需在 64 px 下遮住名称对比。
