# 参数与图层

JSON 使用下划线键名。使用 112×112 内部坐标系，四周透明。交付 SVG 默认宽高为 64×64，viewBox 维持 0 0 112 112。PNG 直接渲染为 64、128、512 px。下文几何量均沿用内部坐标。

|键|含义|
|---|---|
|name / label|英文文件名（字母数字、连字符、下划线，最多 64 字符，同批唯一）和可选中文说明|
|style|flat 默认使用扁平材质和校正构图。frost 保留早期立体材质和较大圆角。classic 复现 v0.2 原始构图、配色和图案|
|shape|从 assets/shapes.json 选，默认 square。另有 [八个 flat 专用轮廓](../assets/special-shapes.json)，roomdoor 门、officeChair 办公椅、chatFolder 会话文件夹、ball 带底座的球体、accountCover 账户盖板、custodyBox 托管箱、applicationPocket 应用袋、studyCap 学位帽。flat 和 frost 优先使用 scripts/render.py 的 PARTS 覆盖|
|custom|flat 自绘外轮廓用 [路径和锚点参数](../workflows/custom.md)，支持独立部件与错位叠放|
|glyph|从 assets/glyphs.json 选，或 flat 和 frost 的 dot。省略时只画板|
|palette|原工具预设名或 #RRGGBB。flat 摄影机缺省为 cameraBlue，显式指定 blue 则使用原工具冰蓝|
|offset|可选 [dx,dy]，flat 各在 ±32 内，历史风格各在 ±16 内，向右或向下为正。覆盖当前后层位移，零偏移仍可能有异形背板。classic 的 gem 还会叠加素材内置偏移|
|layout|flat 的组件构图。wallet 配 wide，layers 配 assetDiamond，settings 配 hex。可保留构图并替换字标|
|back_scale / back_angle|flat 后层缩放百分比 55–110 和顺时针旋转度数 ±35。省略沿用形状默认值。绕后层包围盒中心变换，再平移，详见 [后层选择](../rules/rear.md)|
|glyph_x / glyph_y|相对玻璃板的光学中心再平移，各 ±16，建议以 0.5 为步长|
|glyph_scale|50–140，默认 100。线宽不变，dots 调整点距|
|glyph_path / glyph_box|单条 SVG path 数据和 [x,y,宽,高]，与 glyph 二选一。flat 和 frost 可加 glyph_solid 布尔值|

## 先定轮廓

folder 前板平直，后板出标签。bubble 仅前板有尾巴。computer 沿用工具原图的三角底座，lock 使用锁扣。普通 wide + play 自动切成带镜头的摄像机，普通播放按钮可用 circle + play。file 背页右上露出。assetLocation + dot 可作定位。表示时刻用 circle + clockHands。圆、盾牌等共用轮廓时检查尖角附近有无细小露边。

### 来自组件库的四个轮廓

accountCover、custodyBox、applicationPocket、studyCap 的 line 调用原图白色细节，沿用原始路径、倾角和位置。换成其他图案时按可用区域重新布局。默认使用原始后层渐变与 40% 前板色，显式传入 palette（含 blue）时换用 Skill 统一材质。归一到 112 画布的过程中对前后层与标记一起等比缩放，去掉多余边距。将依赖背景的 Figma 模糊改为前板内对后层做 SVG 高斯模糊，透明底在不同宿主的效果可能与 Figma 略有不同。

## 外轮廓圆角

flat 以 112px 为基准，方板、横板、竖板、视频机身、文件夹前后板和文档背页默认 7px。锁身 6px，屏幕 6.5px，气泡前后板 8.4px。文档前页保留原始折角路径。圆形、盾牌、锁扣及白色图案的圆端点保留各自的几何特征。只调圆角时保持外框、偏移、视觉中心和图案尺寸不变。缩放导出时圆角等比变化。

## 再定材质

flat 直接复用 Muse 的材质代码。后板纯色，模糊副本标准差 11，斜向渐变罩透明度 0.78，左上轻高光从 0.2 衰减至零，白边宽 1px、透明度 0.35。无内外投影和图案投影。文件夹保留独立翻盖和前板。屏幕下方露出原工具的三角底座。摄影机 wide + play 参照 129×129 样图。112px 基准中机身为 79×73.5，圆角 7，右侧露出约 20px 的圆角镜头。接合处宽约机身高度的六成。播放键按机身高的 45.2% 定标并向右校正，避免再次叠加偏移。cameraBlue 用浅色径向渐变和蓝色镜头渐变模拟参考图，无额外投影。旧试稿参数若未存 style，显式指定 frost 即可重现。

frost 在后层挖掉玻璃板，裁切高斯模糊副本（局部坐标标准差 7）并叠加透色、角落反光和渐变边缘。后层露边清晰，透过玻璃的同一条边柔和。图案保持白色圆端点，细微投影用于分离。滤镜写在 SVG 里，不取页面背景图像。classic 保留原始标准差 11、透明度 0.78 的罩层和白描边。保留旧资源以便复现，避免修改 assets 使对照失效。
