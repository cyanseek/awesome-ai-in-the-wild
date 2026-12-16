# StationeryBench

[Robocurve 报告](https://openai.robocurve.org/stationerybench/) · [拔笔帽](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/case/stationerybench-marker/) · [倒回形针](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/case/stationerybench-paperclips/) · [CSV](../../docs/stationerybench.csv) · [English](stationery.md)

我们重数了 Robocurve 发布的 200 次双臂操作记录。GPT-6 Astra 有 **15 次**终止标签为 `done`，其中 **6 次**获人工满分。另一次满分来自[标为 give_up 的拔笔帽试验](https://openai.robocurve.org/stationerybench/runs/transcripts/rig-4_51f90935.html)。仅凭标签无法确定终止原因。

在仓库根目录使用 Python 3.10 或更新版本。第一条命令只读汇总表。第二条可选，需要本地保存的[发布方网页原始 HTML](https://openai.robocurve.org/stationerybench/)，会核对文件摘要、试次编号和每一格计数。

```sh
python -B tools/stationery.py
python -B tools/stationery.py --source stationery.html
```

CSV 按任务、模型、终止标签和人工进度分数（0 到 100）汇总[逐次记录](https://openai.robocurve.org/stationerybench/#all-runs)。每套系统每题 20 次。T1 至 T5 依次为拔笔帽、倒回形针、双臂传尺、抽便签和取橡皮再合盖。

两套系统的控制接口和终止条件有差别。评分者知道使用了哪套系统。部分提示没有列出全部评分要求，例如倒回形针要一枚不洒、放开两个物件才能拿满分。发布方视频剪掉了思考停顿。录像和记录均由 Robocurve 托管。本站将这份报告与[另外两套 Robocurve 任务](README.zh-CN.md)分开统计。
