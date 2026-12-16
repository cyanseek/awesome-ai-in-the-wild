# One model, two ways to operate a robot

[Watch three recordings together](https://cyanseek.github.io/awesome-ai-in-the-wild/case/bottle-cap/?watch=trio) · [Compare control software](https://cyanseek.github.io/awesome-ai-in-the-wild/case/robot-tools/) · [Scores and links](../../docs/robocurve.json) · [中文](README.zh-CN.md)

Robocurve ran the robots. This project recounts [the public runs](https://robocurve.org/all-runs/) and links back to the original recordings. We keep the two suites separate.

## Six Easy Tasks

GPT-6.3 Astra with Codex passed **2 of 120** trials. Both came from Bottle. The other five tasks each scored 0/20. The agents had six minutes per attempt. The [task](https://robocurve.org/blog/six-easy-tasks/#bottle) asks for a tight cap. The published grader checks a bottle on its side with its cap covering the opening. Neither torque nor a leak test enters that rule.

| Trial | Official score | Watch the last movement | Open the record |
| --- | --- | --- | --- |
| 10 | 1, automatic | [5m15s](https://runs.robocurve.org/six-easy-tasks-codex-gpt-6-3-astra-2026-12-11/02da171d/video.mp4#t=315) | [Log and judge](https://runs.robocurve.org/six-easy-tasks-codex-gpt-6-3-astra-2026-12-11/02da171d/index.html) |
| 17 | 1, automatic | [4m40s](https://runs.robocurve.org/six-easy-tasks-codex-gpt-6-3-astra-2026-12-11/7bad775e/video.mp4#t=280) | [Log and judge](https://runs.robocurve.org/six-easy-tasks-codex-gpt-6-3-astra-2026-12-11/7bad775e/index.html) |
| 1 | 0, human label | [5m33s](https://runs.robocurve.org/six-easy-tasks-codex-gpt-6-3-astra-2026-12-11/a4655d86/video.mp4#t=333) | [Log and review](https://runs.robocurve.org/six-easy-tasks-codex-gpt-6-3-astra-2026-12-11/a4655d86/index.html) |

The recordings include an overhead camera and two wrist cameras. The judge saw initial and final overhead images. GPT-6.2 Astra judged both passes. The first trial also has a human review. We pair both passes with the first miss by trial number. We chose the offsets by watching the arms put down the bottle. The recordings run independently and playback alignment is approximate.

GPT-6.2 Astra in Codex and Claude Fable 5.2 in Claude Code both scored 0/36 in earlier batches. The 6.2 run used Ultrafast. Fable and 6.3 used Fast. The different speed tiers and counts preclude a controlled model comparison.

## RoboDojo-RC

Each setup has 20 records for each of the same six tasks. A full pass earns 100 points on our scale. A partial pass earns its published score times 100. Each mean below uses all 120 scores.

| Model | Software | Mean | Full passes |
| --- | --- | ---: | ---: |
| GPT-6.2 Astra | Inspect Robots | 65.71% | 31/120 |
| GPT-6.2 Astra | Codex | 97.32% | 111/120 |
| Claude Fable 5.2 | Inspect Robots | 57.51% | 30/120 |
| Claude Fable 5.2 | Claude Code | 89.02% | 86/120 |
| Gemini 4 Neon | Antigravity with robotics plugin | 89.72% | 88/120 |

The Inspect Robots rows use end-effector commands. The coding agents use direct control. Tools, limits and dates differ. The GPT-6.2 change from 4/20 to 20/20 on Stand Up Bottles compares these whole setups. Robocurve's [separate tool experiment](https://robocurve.org/blog/codex-vs-inspect-robots/) reported 5/10 and 10/10 at a common limit of 200 calls. Those 20 additional attempts are outside this snapshot.

**Does a higher mean also win more often?** For each task we compare the two Inspect Robots rows and the three pairs of coding agents. Across 24 comparisons, the two metrics favor the same setup 16 times, at least one metric ties five times and the winner changes three times. A reversal requires strict opposite signs. On Cap Pen, Claude Code with Fable averaged 69.5% and completed 3/20. Antigravity with Neon averaged 66.75% and completed 6/20. The other two reversals involve the Inspect Robots entries on Cap Pen and Sort Objects.

This descriptive comparison extends the [CurrentDojo analysis](../currentdojo/REAL_PAIRS.md) to a second source. Repeated trials share tasks, rigs and operating conditions. Pairs reuse scores. Counts describe these batches.

## Reproduce

From the repository root, Python 3.10+ with the standard library is sufficient. The first three commands run offline. To check the projection against the source, save the HTML response from [All runs](https://robocurve.org/all-runs/) locally and run the last command. Use the original HTML containing the published `runs-data` table. No scripts from that file are executed.

~~~sh
python -B benchmarks/robocurve/recount.py
python -B -m unittest discover -s benchmarks/robocurve
python -B -m unittest discover -s tools -p "test_*.py"
python -B benchmarks/robocurve/recount.py --source PATH_TO_SAVED_HTML
~~~

The eight named batches were read on 16 December 2026. The script checks identifiers, trial numbers, score precision, published outcomes, grading provenance, links and a fingerprint of the 792 selected records. New batches outside the selection do not affect that fingerprint. A changed or missing selected record stops the check. The archived projection contains 48 task histograms, 751 automatic and 41 human labels counted by group, and 86 linked examples. It retains the first full and first lower score by trial number when present, plus all 20 Bottle trials for GPT-6.3. Offline checks recount the summaries and verify the projection fingerprint. The `--source` path is required to independently reconstruct the projection from trial records.

Video, transcripts and task materials remain with [Robocurve](https://robocurve.org/). See [media credits](../../VIDEO-CREDITS.md).
