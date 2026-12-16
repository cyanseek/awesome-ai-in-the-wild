# 真机装配，两组都成功五次，谁更快？

[English](README.md) · [同看抓环](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/case/agent-as-policy/?watch=grip) · [全部 40 次](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/case/agent-as-policy/#trials) · [数据](../../docs/agent-policy.json)

看一段人类示范，用一只 YAM 机械臂把六角环套上短柱，把圆套筒套上阶梯圆柱。夹爪张开、手臂撤离后，两对零件都要保持装好，由人验收。

| 高推理强度配置 | 成功 | 成功试次平均用时 | 最快 | 最慢 |
| --- | ---: | ---: | ---: | ---: |
| GPT-6 Astra 搭配 Codex CLI | 5/5 | 9.2 分钟 | 7.9 分钟 | 10.6 分钟 |
| Claude Opus 5 搭配 Claude Code | 5/5 | 22.2 分钟 | 14.4 分钟 | 31.9 分钟 |

数据来自原作者[表 2](https://agent-as-policy-2026.github.io/results.html#models-table2)。这是同一道真机题，每种配置只跑 5 次，两组的工具、复位摆放和使用的左右臂都有差异。无法判断各因素的独立影响。平均值沿用原表，逐条用时只保留一位小数，直接平均会有小差异。

## 录像是哪一次？

- [最慢对最快](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/case/agent-as-policy/?watch=closest)看两组用时最接近的两次。Astra 第 2 次用右臂，Opus 第 3 次用左臂。腕部原片都含准备过程。
- [八个动作节点](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/case/agent-as-policy/?watch=grip)取各自最快的一次，Astra 第 5 次和 Opus 第 3 次，均为左臂。日志中第一次发出合爪指令分别在第 97.79 和 356.27 秒。Opus 原文件已经加速两倍，因此播放器定位到第 178.135 秒。播放器分别按两倍和一倍速播放。网络加载有时差，实际接触也可能稍晚于指令。
- [Terra 失手、Sol 成功](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/case/agent-as-policy/?watch=miss)看两段独立的 8 倍速剪辑，按配置和题注中唯一匹配的用时关联试次。
- [同一次试验的两个机位](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/case/agent-as-policy/?watch=w-astra_low-3.t-astra_low-3)是 Astra 低推理强度第 3 次。点「自选原片」可换任意一边，复制链接会保留试次和机位。相机开录时间可能不同。

## 复算

以试次时间编号关联[作者记录](https://agent-as-policy-2026.github.io/trials.html#t-t2-astra_high-t02)和[论文清单](https://huggingface.co/datasets/Agent-as-Policy/agent-as-policy/blob/bc7cd0c957528eae309e724970c758906ba54d5e/docs/paper_trials.json)，再按完整会话编号关联[两种机位](https://huggingface.co/datasets/Agent-as-Policy/agent-as-policy/blob/bc7cd0c957528eae309e724970c758906ba54d5e/videos/metadata.csv)。逐项核对模型、推理强度和成败。8 种配置共 **40 次，成功 29 次**。Fable 第 5 次和 Luna 第 3、4 次缺录像，这三次失败仍计入分母。

在仓库根目录用 Python 3.10 以上运行，无需安装依赖。第一条离线核对。第二条读取六份元数据，核对[校验值](sources.json)，其中两份为动作日志。第三条另读 80 个 MP4 文件各自的前 768 字节，核对文件头。发现不一致即退出，保留快照。

```sh
python -B -m unittest discover -s tools -p test_assembly.py
python -B benchmarks/agent-as-policy/recount.py
python -B benchmarks/agent-as-policy/recount.py --media
```

## 来源

Mengzhao Jia, Yang Lin, Xixin Zhang, Zhihan Zhang, Meng Jiang. [Agent as Policy for Robotic Manipulation](https://arxiv.org/abs/2609.12541v4), 2026. 本站节选表 2，关联录像和试次，翻译标签并换算播放时刻。[原始数据](https://huggingface.co/datasets/Agent-as-Policy/agent-as-policy/tree/bc7cd0c957528eae309e724970c758906ba54d5e)和整理后的索引使用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。录像由作者网站和 Hugging Face 提供。[视频来源](../../VIDEO-CREDITS.md#agent-as-policy)
