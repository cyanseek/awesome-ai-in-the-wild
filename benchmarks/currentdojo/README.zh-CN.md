# CurrentDojo 真机实验逐项复算

[谁立起瓶子的次数更多？查看 344 组真机对比与选法](REAL_PAIRS.zh-CN.md)

[查看汇总 JSON](currentdojo.json) · [复算脚本](currentdojo.py) · [离线测试](test_currentdojo.py) · [原始清单](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/manifest.csv)

Current Robotics 的 [CurrentDojo 报告](https://current-robotics.com/blog/currentdojo)和[官方榜单](https://current-robotics.com/currentdojo/results/?lang=en)描述了这些外部真机实验。下面的计算只使用公开录像集的 `manifest.csv`，按原作者给出的完成标志计数。没有重做机器人实验或重判录像。

[English](README.md) · [查看所有成绩](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/robots/)

## 读数

- 9 款模型，18 项任务，4 种平台，860 条记录。只输出有记录的 116 个模型和任务组合。另 46 个组合没有报告，不能填 0。
- 每组 `success_rate = full_success / n`，取值 0 到 1。`full_success` 是该组完整成功次数。`mean_progress_pct` 是平均进度，取值 0 到 100。例如 GPT-6.3 Astra 跨障碍的平均进度为 75%，完整通过仅 2/5。
- 固定双臂、灵巧手和人形机器人按试次计，移动双臂按目标计。一个目标的录像可能合并多次尝试，每行仍只计一次。下表给出各模型在同一任务中的分母，横线表示清单未收录。

| 模型 | 固定双臂 8 项 | 移动双臂 4 项 | 灵巧手 3 项 | 人形机器人 3 项 |
| --- | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 5 | 5 | 5 | 5 |
| Claude Fable 5.2、GPT-6.2 Astra、Gemini 4 Neon | 10 | 5 | 5 | 5 |
| Claude Opus 5.5、GPT-6.2 Sol | 10 | 5 | — | — |
| Gemini 4 Carbon、Gemini 4 Hydrogen | 10 | — | — | — |
| Gemini 4 Argon | — | 5 | — | — |

共 60 组每组 5 条，56 组每组 10 条。模型覆盖的任务不同，各项分母也不同。直接相加会混入不同的题目和权重，因而不列综合排名。官方榜单另有任务等权指标。

## 只需 Python 标准库

在本目录使用 Python 3.9 及以上版本。已有原始 CSV 时可全程离线，第二条命令用独立 SQLite 查询核对每组分子、分母、比率和进度，并验证示例及校验失败行为。

```sh
python currentdojo.py --offline --check
python -B -m unittest -v test_currentdojo
```

首次使用时若没有 CSV，可执行下列命令。仅请求固定版本的清单，校验成功后将其保存为新文件，输出 JSON。第二条命令可随时在线对照预生成 JSON，且不写文件。

```sh
python currentdojo.py --fetch --cache manifest.csv
python currentdojo.py --fetch --check
```

已有其他目录的原始清单时，可明确指定路径。这样也完全离线。

```sh
python currentdojo.py --manifest manifest.csv --output currentdojo.json
```

默认命令 `python currentdojo.py` 读取脚本同目录的 `manifest.csv`，仅缺少时在线取该版本清单。SHA-256 不符时会停止，不覆盖已有的汇总。`--check` 使用脚本生成的排版逐字核对，只忽略换行符差异。CSV 按原始字节校验，请勿重存为其他编码或改换行符。

## 网站引用

- 数组 `groups` 中每项由 `platform`、`task_id`、`model` 唯一确定。`task` 是清单里的英文题名。推荐先展示 `full_success/n`，并显示 `unit` 的 trial 或 goal。
- `examples.success.url` 和 `examples.failure.url` 指向固定版本的 Hugging Face 录像页面。72 组两种结果都有，34 组没有成功，10 组没有失败。缺少相应结果时整个示例对象为 `null`。共 188 个示例，其中 82 个完整成功、106 个未完整成功。
- 同一结果有多个示例时，依次优先使用原试次、无部分归档标记、无拼接标记、无压缩剪辑标记、剪辑时长较短、编号字典序在前的记录。选择只影响链接，不改变分数。部分组仅有不完整录像，请保留 `view` 原文。已确认入选示例均未使用替代录像。
- 858 条带 20 倍速标记，31 条有部分存档标记，51 条标明剪辑压缩，13 条拼接多次尝试，2 条用同分替代录像。标记可重叠。视频时长为 `seconds`，原过程用 `full_seconds`。后者缺失的 44 条保留空值。以 GPT-6.3 Astra 的[木琴成功例](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/recordings/gpt-6.3-astra/fixed-base-bimanual/play-xylophone/CD-0a5063bd7f33.mp4)为例，剪辑为 114.62 秒，原过程为 927.38 秒。

## 来源与校验记录

2026-12-16 核对 [Hugging Face 版本元数据](https://huggingface.co/api/datasets/JeffChen2001/currentdojo-recordings/revision/1e334f65838229c17a60f77f70b83b1a4345b259)。快照时间 2026-12-13 04:56:30 UTC，版本 `1e334f65838229c17a60f77f70b83b1a4345b259`。清单 162,611 字节，SHA-256 为 `e9652ddc8b71b47d9f754f76c4dfa32b3d0753d5838110f9f459729f284eaf18`。

[数据卡](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/README.md)的许可标签为 `other`。这里提供脚本、衍生统计和原始记录链接。原始 CSV 和视频存放在原站。已将全部 860 个录像路径及 188 个示例链接同固定版本的文件目录比对，缺失 0。未请求、下载、重发或逐条播放 MP4。
