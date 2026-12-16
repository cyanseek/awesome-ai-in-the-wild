# What does full success look like on a real robot?

[Who stood the bottle up more often? Compare 344 pairs on the same task.](REAL_PAIRS.md)

[See all 18 tasks](https://cyanseek.github.io/awesome-ai-in-the-wild/robots/) · [Results in JSON](currentdojo.json) · [中文](README.zh-CN.md) · [Current Robotics report](https://current-robotics.com/blog/currentdojo)

GPT-6.3 Astra put paper in the bin in **5/5** scored trials. Obstacle crossing averaged **75% progress** but finished only **2/5** times. The difference matters when you need a robot to complete the job.

## Read the table

We counted full completions in [the public CurrentDojo manifest](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/manifest.csv) dated 2026-12-13. The experiment, footage and labels are by Current Robotics. This project did not run those robots or rescore video.

- 860 scored rows cover 116 of the 162 possible task and model pairs. Unreported pairs have no score.
- Each group has five or ten rows. Mobile tasks are scored per goal and may combine attempts. The other tasks count trials.
- `success_rate` is the sum of the source’s `full_success` flags divided by the row count. `mean_progress_pct` is a separate percentage. The [official board](https://current-robotics.com/currentdojo/results/?lang=en) uses its own metrics.
- We link one success and one incomplete run where available. Of the 188 examples, 82 show success and 106 are incomplete. When choosing examples we prefer original footage, then complete recordings, unjoined runs and uncondensed clips, then shorter clips and the ID. Many clips speed up model calls. Check the `view` field before treating a clip as real time.
- Model coverage and denominators differ. Use each row to compare the same task. Small differences can be noisy.

## Recount from the source

Run these commands in this directory with Python 3.10 or newer. The first downloads only the 162,611-byte CSV, checks its SHA-256 against the pinned revision and caches it in a new file. The next two work offline.

~~~sh
python currentdojo.py --fetch --check --cache manifest.csv
python currentdojo.py --offline --check
python -B -m unittest -v test_currentdojo
~~~

Already have the manifest? Use `python currentdojo.py --manifest PATH --check`. Omit `--check` to write the derived JSON. The tests cross-check all groups in SQLite and verify the example links and labels. The original CSV and videos are hosted by the [source dataset](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings). See its terms before using the media.
