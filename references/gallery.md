# SVG 构图参考

从下表选与当前难点最接近的一至两项。先看轮廓和动作，再对照白色图案。点击链接可读原始路径。需要实图时，在技能目录运行 `python3 scripts/gallery.py meeting-room desk-management --out /path/to/samples`，ID 是文件名去掉 .svg，区分大小写。省略 ID 可看整套。

打开输出的 references.png 对照 128px 浅底和 64px 深浅底。references.json 是同一批的可编辑配方。复制所需项，改名并调整表达业务区别的部分，保持标记等比，按 [视觉验收](../rules/visual-check.md) 重新生成校样。不要把参考图直接当成新主题交付。完全相同的需求走 make.py。参考图只在查看或自检时读取。

| 参考 SVG | 适用情形与保留细节 |
|---|---|
| [客户服务](svg/service-smile.svg) | 人物服务类先试一条胸前笑弧，保留头肩分界。 |
| [会议室管理](svg/meeting-room.svg) | 空间入口用门扇斜边与直立门框表达开合。短把手靠右，别移回中心。 |
| [工位管理](svg/desk-management.svg) | 办公设施用椅背、扶手和支脚识别。省去轮子，靠背只留一条短线。 |
| [会话存档](svg/chat-archive.svg) | 对话加归档时共用一块前板，气泡尾和后层标签各承担一个含义。 |
| [投研资料](svg/research.svg) | 文档集合靠后层翻盖识别，主题变化先换前板标记。 |
| [摄影机](svg/video.svg) | 摄录类保留占主导的机身和宽接面镜头。只表示播放时改用 play。 |
| [诊股水晶球](svg/stock-oracle.svg) | 预测类用球体和下方底座区分普通圆形。两根 K 线表达股票。 |
| [两融全接触](svg/margin-connect.svg) | 金融交流用气泡承载 K 线。与水晶球对照，按前板高度重新量空隙。 |
| [图层](svg/layers.svg) | 叠放沿中轴下移，用一条斜线贴合菱形上边，避免多分区。 |
| [钱包](svg/wallet.svg) | 斜插卡片保留角度，搭扣在右。换成币种标记时回到前板中心。 |
| [设置](svg/settings.svg) | 多边形后层缩小后露右下，检查上缘没有细线。 |
| [工会园地](svg/union-home.svg) | 归属感由房屋和心形共同表达，检查左屋脊与心形凹角。 |
| [效能管理](svg/efficiency.svg) | 仪表弧线置于横向矩形，避免两圆心错位，缩小检查指针净距。 |
| [账户总览](svg/accounts.svg) | 人物胸前的三柱逐根量到肩线的最短距离。无排序语义时可把高柱放中间。 |
| [出行](svg/travel.svg) | 定位针内的方向标保留圆角及内凹弧线，确认朝向。 |
| [理财](svg/wealth.svg) | 人民币符号在 64px 仍须辨认上叉、双横和竖脚。 |
| [动态口令](svg/dynamic-code.svg) | 用锁扣表达安全，单个星号代表隐藏的口令，避免一串小点。 |
| [测试保障](svg/test-assurance.svg) | 用盾表达保障，清单表达核验，保留两行之间的空隙。 |
| [远程接入](svg/remote-access.svg) | 终端与双向箭头组合时保留三角底座，检查箭头方向和间距。 |
| [AI 助手](svg/assistant.svg) | 普通 AI 标记按局部宽度留白，保持两字母分开。 |
| [AI 云朵](svg/ai-cloud.svg) | 云朵沿用确认的大字特例，64px 检查 A 的内孔。勿套用到其他底板。 |
| [DevOps](svg/DevOps.svg) | 混合大小写且含下伸部时校正基线，保留全名。64px 建议配标题。 |
| [FineBI](svg/FineBI.svg) | 连续窄笔画先调字距，确认小写 i 和大写 I 可区分。 |
| [ITSM](svg/ITSM.svg) | 全大写按统一比例和线宽适配屏幕，两侧保留安全距离。 |
| [账户](svg/account.svg) | 编组.svg，梯形盖板覆盖下方底座，短线偏下。账户总览另用人物三柱。 |
| [资产托管](svg/assetCustody.svg) | 后层斜肩与前层箱体等宽衔接，上沿平直，下角圆润。 |
| [平台应用](svg/platformApplication.svg) | 方卡插入 V 形袋口，白线落在凹口下方。按实体居中，避免照搬源画布的右侧留白。 |
| [学习](svg/study-blue.svg) | 学位帽用菱形顶面和六边形帽体。右上短线顺斜边走，与图层的双菱形区分。 |

查看本批用 `python3 scripts/gallery.py account assetCustody platformApplication study-blue --out /path/to/samples`。生成同款用 `python3 scripts/make.py 账户 资产托管 平台应用 学习 --review-only --out /path/to/review`。见 [原图配色与换色](layers.md)。

新增参考须先验证来源文件可独立渲染。移除无关编辑器信息，检查内嵌位图、字体、外部资源与脚本。只作视觉参考和支持改色、换标记是两种用途。本表的每一项都有配方，新增项要同步维护 gallery.py 的 KEYS、相应配方及本表，并运行 verify.py。外部 SVG 仅作设计输入，不能直接作为脚本执行。
