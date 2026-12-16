# 同一个模型，换一套控制工具

[三段原片同看](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/case/bottle-cap/?watch=trio) · [比较工具](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/case/robot-tools/) · [计分与原片链接](../../docs/robocurve.json) · [English](README.md)

真机测试由 Robocurve 完成。我们复算[公开逐条记录](https://robocurve.org/all-runs/)，挑出同题的成功与失败原片，保留两套测试各自的规则。

## 六项日常操作

GPT-6.3 Astra 经 Codex 做了 **120 次，得分 2 次**。两次都在上盖题，其余五项各 0/20。每次限时 6 分钟。[任务要求](https://robocurve.org/blog/six-easy-tasks/#bottle)是拧紧瓶盖再放倒，判分看瓶子是否侧放、盖子是否盖在瓶口。没有测扭矩或做防漏测试。

| 次数 | 官方评分 | 直接看放瓶动作 | 原始记录 |
| --- | --- | --- | --- |
| 第 10 次 | 1，自动 | [5 分 15 秒](https://runs.robocurve.org/six-easy-tasks-codex-gpt-6-3-astra-2026-12-11/02da171d/video.mp4#t=315) | [日志与裁判](https://runs.robocurve.org/six-easy-tasks-codex-gpt-6-3-astra-2026-12-11/02da171d/index.html) |
| 第 17 次 | 1，自动 | [4 分 40 秒](https://runs.robocurve.org/six-easy-tasks-codex-gpt-6-3-astra-2026-12-11/7bad775e/video.mp4#t=280) | [日志与裁判](https://runs.robocurve.org/six-easy-tasks-codex-gpt-6-3-astra-2026-12-11/7bad775e/index.html) |
| 第 1 次 | 0，人工标注 | [5 分 33 秒](https://runs.robocurve.org/six-easy-tasks-codex-gpt-6-3-astra-2026-12-11/a4655d86/video.mp4#t=333) | [日志与复核](https://runs.robocurve.org/six-easy-tasks-codex-gpt-6-3-astra-2026-12-11/a4655d86/index.html) |

原片有俯视和两路腕部相机。自动裁判只收到起止两张俯视图。两次得分都由 GPT-6.2 Astra 评分，第 1 次另有人工复核。对照取两次得分和按编号第一条未得分的记录。手工按放瓶动作选起点，三次实测分开进行，播放器只做近似对齐。

早期的 GPT-6.2 Astra 配 Codex 和 Claude Fable 5.2 配 Claude Code 都是 0/36。GPT-6.2 用 Ultrafast，另两组用 Fast。试次和速度不同，无法单独比较模型差异。

## RoboDojo-RC

每个配置做相同的六项任务，每项 20 次。完整通过得 100 分，部分得分按原分数乘 100。下表的均分都用 120 次计算。

| 模型 | 软件 | 均分 | 完整通过 |
| --- | --- | ---: | ---: |
| GPT-6.2 Astra | Inspect Robots | 65.71% | 31/120 |
| GPT-6.2 Astra | Codex | 97.32% | 111/120 |
| Claude Fable 5.2 | Inspect Robots | 57.51% | 30/120 |
| Claude Fable 5.2 | Claude Code | 89.02% | 86/120 |
| Gemini 4 Neon | Antigravity 配机器人插件 | 89.72% | 88/120 |

Inspect Robots 通过末端动作指令操作，编程助手直接控制。工具、调用上限和采集日期都有差别。扶起三只瓶子时，GPT-6.2 两组分别通过 4/20、20/20，这反映的是整套配置的差别。Robocurve [另做的工具实验](https://robocurve.org/blog/codex-vs-inspect-robots/)统一限制 200 次调用，原工具通过 5/10，增强工具通过 10/10。这 20 次补测单列。

**均分更高，完整做成的次数一定更多吗？** 每道题比较两条 Inspect Robots 记录组，再对三个编程助手两两比较，共 24 组。16 组赢家一致，5 组有指标打平，3 组两种指标选出的赢家不同。只有两个差值严格异号才算反转。盖笔帽时，Fable 配 Claude Code 均分 69.5%，完整通过 3/20。Neon 配 Antigravity 均分 66.75%，完整通过 6/20。另两组反转都来自 Inspect Robots，题目为盖笔帽和物件分类。

这是对[此前 CurrentDojo 分析](../currentdojo/REAL_PAIRS.zh-CN.md)的独立来源复查。试次共享题目、硬件和配置，多组对比复用相同分数。结果限于这些批次。

## 复算

仓库根目录运行，Python 3.10 以上，仅需标准库。前三条命令可离线执行。要从源数据核对，请在本地保存 [All runs](https://robocurve.org/all-runs/) 的原始 HTML 响应，确保含 `runs-data` 公开表，再用最后一条命令。脚本只读数据，不执行网页代码。

~~~sh
python -B benchmarks/robocurve/recount.py
python -B -m unittest discover -s benchmarks/robocurve
python -B -m unittest discover -s tools -p "test_*.py"
python -B benchmarks/robocurve/recount.py --source PATH_TO_SAVED_HTML
~~~

2026 年 12 月 16 日读取八个指定批次。脚本核对编号、完整试次、得分精度、原始结果、评分渠道、链接及所选 792 条记录的指纹。其他批次更新不会影响指纹。选定记录变动或缺失会停止校验。公开文件有 48 组分布，分组统计 751 条自动评分和 41 条人工标注，另附 86 条原片与日志链接。每组按编号取首条满分及首条未满分记录，缺哪类就省去哪类。GPT-6.3 上盖题另列全部 20 条。离线检查可重算汇总并核验文件指纹，逐条重建需要 `--source`。

视频、任务与日志归 [Robocurve](https://robocurve.org/) 原发布方所有。详见[来源](../../VIDEO-CREDITS.md)。
