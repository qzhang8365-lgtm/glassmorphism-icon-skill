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

## 规则

- 一套图标一个预设，不混搭；语义色（成功绿、警示红）只在用户要求时单独换 back，light/dark 保持同系。
- 自定义色：用户给品牌色作 back，light = back 向白混约 85%，dark = back 向白混约 45%，渲染后过 visual-check 对比度一项再定。
- 白色图案在 light 端的对比度是已知坑：light 越淡越要看图确认图案不消失。
- 深色背景使用时后层露边与背景的对比单独检查。
