# 新主题怎么做

用「培训签到」演示 [主流程](../SKILL.md) 第 3 到 10 步。以下假设入口旁有标题，用户必须认出“签到”。如果业务强调课程学习，结论可能不同。命令从 glass-icon 目录执行，换成自己的工作目录。

## 第 3 步　找可复用的组合

```sh
python3 scripts/make.py --list
python3 scripts/gallery.py study-blue test-assurance --out ../glass-job/samples
```

没有同名配方时，先看 samples/references.png。若现有组合不准确、不易识别、同组重复、适配失败或有更直接的物件意象，先读 [新画决策与示例](custom.md)，别把库内搭配当作唯一选项。学位帽能表达培训，勾选动作能表达核验。对照清单里的 receipt 配方，已有纸张与对勾的组合可表达签到单。优先复用，避免画出学位帽、时钟、人物和签到单四个对象。

## 第 4 到 7 步　只改变一个因素

固定对勾，对比两种前板。方案 A 用学位帽，沿用六边形帽体。方案 B 用签到单，沿用背页。两套参数见 [training.json](training.json)，只作教学示例，不注册为固定配方。

```sh
python3 scripts/proof.py workflows/training.json ../glass-job/training --review-only
```

自己做新主题时，在项目内另建 params.json。每项用唯一的英文 name 和完整的 label。先查 [图层](../references/layers.md) 与 [白色图案库](../references/glyph-library.md)。复制参考参数后去掉旧标记的路径、偏移和缩放，再换图案。自绘参考 [路径规范](../rules/glyph-spec.md)。不要把任意中文标题当成 make.py 的固定名称，也不要把 JSON 数组交给只读单个对象的 render.py。

## 第 8 到 9 步　看图决定退回哪一步

1. 看 training/proof-01.png，在深浅底对照 64px 实图，查看 review.html 的提示。候选的含义与用户要求不同就不能采用。
2. 学位帽前板是狭窄菱形，对勾容易靠近斜边。若提示“建议另选图案”，停止挪动。帽面原有的短线可表达学习，但不能说明签到。这里必须保留对勾，因此退回第 4 步，选用签到单。
3. 再看签到单。若与同一界面上的凭证、审批等入口难以区分，退回第 1 步提炼区别。不能只因为诊断项较少就直接采用。

## 第 10 步　只导出选中的签到单

```sh
python3 scripts/proof.py ../glass-job/training/params.json ../glass-job/training-final --only training-sheet
```

打开最终校样，核对图标与选中稿一致。training-final 的 svg/ 和 png/ 应只有 training-sheet 的一份 SVG 和三份 PNG。若选择的是程序生成的候选，用 [候选导出方法](export.md)。
