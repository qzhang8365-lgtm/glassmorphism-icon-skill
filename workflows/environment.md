# 第 0 步 · 环境排查

在 glass-icon 目录运行。下文的 python3 指将要运行图标脚本的解释器。使用完整路径时，有空格就加引号。Windows 可先用 `py -3.11`。已有可用项目环境时直接复用。

## 找到问题

1. 运行 `python3 scripts/doctor.py`。它报告当前解释器，检查两个包的版本，并在内存中渲染一枚 64px 图标，读取 PNG 的尺寸和透明通道。只做检查时不安装、不联网。
2. 若报缺库，先确认 Agent 使用的是哪一个 Python。终端里装好库，另一个环境仍可能缺失。用 `python3 -m pip show Pillow resvg-py` 核对路径。若装了多个 Python，直接指定其中通过检查的解释器。
3. 若 Python 低于 3.10，先找项目中可用的 3.10+ 解释器。没有 venv、pip 或安装权限时，使用宿主提供的环境。不要用 sudo 或修改系统管理的 Python。
4. 在可联网且允许安装的项目里运行 `python3 scripts/doctor.py --install ../.glass-icon-env`。使用输出的环境路径执行后续命令。若已在专用虚拟环境内，也可直接运行 `python3 -m pip install -r requirements.txt` 后再检查。只安装到本次项目需要的环境。
5. 即使 verify.py 已通过，仍要单独确认 doctor.py 和实际校样。自检只在内存中渲染。正式导出时，校样报告与交付素材分开保存。

## 离线环境

在可联网且与目标环境的操作系统、处理器架构、Python 实现和版本一致的机器上准备二进制包。将 wheels 文件夹带到目标环境。以下示例假设它在技能目录旁。

```sh
python3 -m pip download --only-binary=:all: -r requirements.txt -d ../wheels
```

在目标环境运行以下命令。--wheels 禁用软件源索引，要求依赖已在本地。wheel 不通用，不要给 Windows 或 Intel Mac 使用 Apple Silicon 的包。

```sh
python3 scripts/doctor.py --install ../.glass-icon-env --wheels ../wheels
```

若提示没有匹配的二进制包，核对 Python 和平台，优先换已有兼容环境。不要通过删除依赖或忽略错误宣称完整交付成功。

## 只能生成 SVG 时

```sh
python3 scripts/make.py 账户 --svg-only --out ../glass-job/draft
```

自定义单个参数对象可用 `python3 scripts/render.py ../glass-job/one.json ../glass-job/draft.svg`。按原始需求保留图形、参数和尺寸信息。告诉用户哪些项目尚未完成。可以看 SVG 时仍要做目视检查，避免把它写成完成 PNG 校样。不能执行 Python 的宿主无法直接运行这些脚本。
