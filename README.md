# AI 发展路线图 · 2026 年 12 月 16 日

从 1943 年的一颗人工神经元，到 2026 年的算术张量几何。两支竖屏影片共用一条发光的曲线，沿用 [video-claude 第二期](https://github.com/Nyarlathoteppppp/video-claude) 的画面语言。

| 下载成片 | 时长 | 内容 |
|---|---:|---|
| [AI 发展路线图](https://github.com/Cr-Chromium-24/ai-roadmap-math-2026/releases/download/v2026.12.16/AI-Roadmap-1943-2026.mp4) | 07:24 | 1943 年至今，72 个主节点及补充新闻。[时间线与资料](docs/完整版.md) |
| [AI 数学这一年](https://github.com/Cr-Chromium-24/ai-roadmap-math-2026/releases/download/v2026.12.16/AI-Mathematics-2026.mp4) | 07:27 | 2026 年，53 个数学节点与 8 个独立镜头。[逐项出处](docs/数学篇.md) |

两片均为 1080 × 1920、30 fps、H.264、AAC 双声道，带中文章节。含短暂强光与闪烁。原仓库没有歌曲音轨，本版保留节奏与停顿，采用程序合成音效，无背景歌曲和旁白。

## 一条线，83 年

![完整片的寒冬、AlexNet、倒数、张量几何与结尾](docs/AI-Roadmap-1943-2026.jpg)

第二期原始分镜止于 10 月 18 日。新版继续追踪形式化证明、科学研究、模型及应用。片尾以 2022 年 11 月 30 日 ChatGPT 上线为基准，计算到 2026 年 12 月 16 日共 1477 天。

9 月 8 日公开的带外力 NS 解答到 11 月 20 日的黎曼猜想形式化证明公告，隔了 73 天。再过 4 天，欧氏张量几何公开。12 月 12 日公开的算术张量几何把这套方法带入数论，距黎曼公告 22 天。

## 一条线，一年

![单位距离、流体、黎曼节点、零点与算术张量几何](docs/AI-Mathematics-2026.jpg)

数学篇按公布时间推进。同日的多项结果依次展开。图线高度和光点大小体现叙事权重。流体与高维几何镜头使用示意图，零点专场按实际虚部近似值作图。数学稿件的主张、机器核查记录和评奖状态分开说明。

- [752 份手稿及原文链接](docs/2026-manuscripts.csv) 按 380 组成果整理，含各组的形式化覆盖说明入口。
- [41 条 Lean 命题与检查结果入口](docs/41-statements.csv) 对应 12 月 7 日 Alpöge 等人公开的陈述。
- 10 月首次公开 722 份，次日撤回 3 份。当前索引包含后续新增手稿。手稿份数、成果组数和已通过同行评议的论文数各有不同含义。

## 从源码渲染

在 Linux 上安装 FFmpeg、Python 3.12 或更新版本、Cairo 与 Python 依赖。字体需要 Noto Serif CJK SC、Liberation Serif、DejaVu Serif。Debian 可直接使用系统包 python3-cairo、python3-numpy、python3-scipy、python3-pil、fonts-noto-cjk、fonts-liberation、fonts-dejavu 和 ffmpeg。Python 虚拟环境可使用 [requirements.txt](requirements.txt)，编译 Pycairo 需要系统开发库与 pkg-config。

```bash
python3 tools/check.py
python3 render.py full
python3 render.py math
python3 tools/check.py build/AI-Roadmap-1943-2026.mp4 build/AI-Mathematics-2026.mp4
```

成片及缓存写入 build 目录。再次运行会复用完成的片段。修改画面后加 `--redo` 重画，修改音效或章节时加 `--only mux` 重新封装。已包含所需图像，不依赖外部音频或在线服务。运行 `python3 manim/scenes/chapters.py` 可刷新两份时间线。

| 要改的内容 | 对应文件 |
|---|---|
| 1943 年起的事件与原始渲染器 | [ai_history_film.py](manim/scenes/ai_history_film.py) |
| 追加新闻、片尾、节点和强度 | [continuation.py](manim/scenes/continuation.py) |
| 数学篇逐条文案与强度 | [math_2026.psv](ai_history/math_2026.psv) |
| 数学篇曲线和特写 | [mathematics.py](manim/scenes/mathematics.py) 与 [motifs.py](manim/scenes/motifs.py) |
| 电弧、粒子、扩散波和声音 | [lightning.py](manim/scenes/lightning.py) 与 [sound.py](manim/scenes/sound.py) |

改编代码依 [MIT 许可](LICENSE) 发布。论文、目录等外部资料的来源和许可见 [素材说明](docs/素材与许可.md)。
