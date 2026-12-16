# StationeryBench

[Robocurve report](https://openai.robocurve.org/stationerybench/) · [Marker](https://cyanseek.github.io/awesome-ai-in-the-wild/case/stationerybench-marker/) · [Paper clips](https://cyanseek.github.io/awesome-ai-in-the-wild/case/stationerybench-paperclips/) · [CSV](../../docs/stationerybench.csv) · [中文](stationery.zh-CN.md)

We counted Robocurve’s 200 published trials for five bimanual tasks. In the GPT-6 Astra runs, **15** termination labels say `done`. Human graders awarded full credit on **6** of these. The seventh full score was a [marker run labeled give_up](https://openai.robocurve.org/stationerybench/runs/transcripts/rig-4_51f90935.html). That label does not establish why the run stopped.

Use Python 3.10+ from the repository root. The first command reads only the aggregate. The optional second check requires a local copy of [the report HTML](https://openai.robocurve.org/stationerybench/). It verifies the file digest, trial numbers and all score counts.

```sh
python -B tools/stationery.py
python -B tools/stationery.py --source stationery.html
```

The CSV groups the [all-runs table](https://openai.robocurve.org/stationerybench/#all-runs) by task, model, termination label and human progress from 0 to 100. Each system has 20 attempts per task. The five tasks in order are uncapping a marker, pouring paper clips, passing a ruler, pulling a sticky note and retrieving an eraser. The CSV uses T1 to T5 in this order.

The agents had different interfaces and stopping rules. The graders knew the systems. Some prompts omit parts of the rubric. A full score on the pouring task requires releasing both objects without spilling. The published recordings omit thinking pauses. All media and logs remain with Robocurve. This report is separate from [the other two Robocurve suites](README.md).
