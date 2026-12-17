# 配色

每套三色：light / dark（玻璃渐变罩两端）+ back（后层）。默认冰蓝。

| 预设 | light | dark | back |
|---|---|---|---|
| 冰蓝 blue | #DFEEFF | #7ACDF5 | #2674EF |
| 薄荷 mint | #E0FFF8 | #6DDDC7 | #16A896 |
| 浅紫 violet | #F0E9FF | #B7A1F5 | #7555DB |
| 暖橙 peach | #FFF1DD | #FFC68A | #EE9646 |
| 樱粉 pink | #FFE8F3 | #F3A5CE | #D9599B |
| 雾灰 gray | #F0F4FA | #B5C5D8 | #5F7899 |
| 鎏金 gold | #FFF0D8 | #DBA869 | #CF8B42 |
| 亮青 cyan | #DDF9FC | #24D3EF | #06B6D5 |
| 深蓝 deepblue | #E4EBFF | #4267D8 | #4267D8 |
| 珊瑚红 coral | #FFE5E2 | #FF7067 | #F93838 |

## 摄影机专色

flat 模式的 wide + play 在未指定色板时使用 cameraBlue，按参考图拟合。玻璃左侧约 #E5F2FF，向镜头一侧逐渐过渡至 #AFD3FF 一带。镜头由 #3B98FF 渐变至 #44ACFF。透明叠加后显示色随背景而变。其余用途的默认色仍为 blue。需要统一使用原工具色板时显式指定任一表内键名，机身和镜头轮廓保持不变。

## 使用

flat 直接采用表内原始三色，来自 [原工具](https://github.com/qzhang8365-lgtm/Glassmorphismicon_tool/blob/main/index.html) 的 palettes。预设只按原始渐变和高光合成，不另加深颜色。frost 以三色为起点，加入亮边和暗部，暖橙会进一步加深，避免白线消失。成套默认共用一套配色，用户要求功能分色时保留同样的光向和高光处理。给品牌色时用 palette 填 #RRGGBB，作为后层基色，浅色和中间色分别向白色混合 85% 和 36%。实际显示经过渐变和半透明合成，不能保证每一处与品牌色值相同。flat 保留轻浅风格，若关键笔画难辨，优先试同风格的 deepblue，保留指定的品牌颜色。交付前看深浅底和白色标记的局部对比度。
