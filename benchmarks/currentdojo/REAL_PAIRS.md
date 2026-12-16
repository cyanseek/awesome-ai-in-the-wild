# Does more progress mean more finished jobs?

[Compare 344 pairs](https://cyanseek.github.io/awesome-ai-in-the-wild/robots/pairs/) · [中文](REAL_PAIRS.zh-CN.md)

On **Upright bottle**, Claude Fable 5.2 averaged 70% progress and finished 2 of 5 trials. Gemini 4 Neon averaged 60% and finished 3 of 5. This is one of **13 strict reversals** in 344 model pairs on the same platform and task.

Would choosing by past completions help on another record? In the row holdout below, choosing by completion scored **48.07%** on held-out completion, choosing by progress scored **48.80%**, and choosing uniformly scored **36.60%**. The difference between the two scoring rules varied across tasks. When we held out whole tasks and restricted the candidates to the four models with full coverage, both rules made exactly the same choices.

[Derived results](real_pairs.json) · [Offline program](real_pairs.py) · [Independent checks](test_real_pairs.py) · [Pinned manifest](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/manifest.csv)

## What the published rows say

Current Robotics supplied the experiments and labels. We used all 860 rows in 116 reported model–task groups. Of 162 possible groups, 46 were unreported and received no score. One mobile row represents a goal that can combine attempts. Other rows represent trials. Each group has five or ten rows.

For every unordered model pair within a platform and task, compare mean `progress_pct` and the fraction of rows with `full_success=1`. Of the 261 pairs with strict preferences under both metrics, 13 (4.98%) disagree. The counts below give every pair one vote. The last column first computes a proportion within each task and averages those 18 proportions.

| Full-group comparison | Pairs | Task-weighted share |
|---|---:|---:|
| Same strict winner | 248 | 74.47% |
| Opposite strict winners | 13 | 3.37% |
| Only progress tied | 4 | 0.86% |
| Only completion tied | 65 | 16.53% |
| Both tied | 14 | 4.76% |

## Select on the remaining rows, score the two held-out rows

For models A and B, set aside one row from each. Choose the higher remaining mean progress, or separately the higher remaining completion rate. Split ties equally. A third rule always assigns half the weight to each model. With weight *w* on A, a rule earns *w yA + (1 − w) yB* for the two held-out completion flags. We also report the same weighted average of held-out progress in the JSON.

Enumerate all *nA × nB* combinations. Average within a pair, then equally over pairs within a task, then equally over tasks. Thus a 10-by-10 comparison and a 5-by-5 comparison carry equal weight within the same task. The 22,600 combinations reuse 860 rows. They are neither independent trials nor matched runs under identical conditions.

All result columns below measure **held-out full completion**. The column headings identify the selection rule. Δ is completion-based selection minus progress-based selection in percentage points (pp), computed before rounding.

| Platform | Tasks | Pairs | Combinations | By progress | By completion | Uniform | Δ (pp) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dexterous | 3 | 18 | 450 | 66.22% | 67.00% | 51.67% | +0.778 |
| Fixed | 8 | 224 | 19,600 | 35.04% | 34.55% | 26.72% | −0.496 |
| Humanoid | 3 | 18 | 450 | 51.00% | 49.44% | 36.67% | −1.556 |
| Mobile | 4 | 84 | 2,100 | 61.60% | 59.88% | 45.00% | −1.714 |
| **All tasks** | **18** | **344** | **22,600** | **48.80%** | **48.07%** | **36.60%** | **−0.731** |

Compared with uniform selection, the differences are +12.20 pp for progress and +11.47 pp for completion. Across the 344 pair averages, Δ was positive for 27, zero for 261 and negative for 56. Across tasks the counts were 3, 3 and 12 respectively.

<details>
<summary>All 18 tasks, including zero and opposite differences</summary>

| Task | Pairs | Full-group reversals | By progress (%) | By completion (%) | Uniform (%) | Δ (pp) |
|---|---:|---:|---:|---:|---:|---:|
| Pen insertion | 6 | 0 | 66.33 | 65.67 | 45.00 | −0.667 |
| Screw in bulb | 6 | 0 | 60.00 | 56.00 | 40.00 | −4.000 |
| Upright bottle | 6 | 1 | 72.33 | 79.33 | 70.00 | +7.000 |
| Bowl stacking | 28 | 1 | 70.75 | 70.61 | 57.50 | −0.143 |
| Button pressing | 28 | 0 | 57.38 | 56.39 | 52.50 | −0.982 |
| Color memory | 28 | 1 | 41.29 | 42.00 | 26.25 | +0.714 |
| Draw a triangle | 28 | 0 | 24.50 | 24.57 | 17.50 | +0.071 |
| Pack and pour | 28 | 2 | 1.25 | 1.25 | 1.25 | 0.000 |
| Play xylophone | 28 | 2 | 13.82 | 11.82 | 10.00 | −2.000 |
| Toaster loading | 28 | 4 | 26.07 | 25.11 | 15.00 | −0.964 |
| Towel folding | 28 | 1 | 45.30 | 44.64 | 33.75 | −0.661 |
| Obstacle crossing | 6 | 0 | 29.33 | 29.33 | 20.00 | 0.000 |
| Paper to bin | 6 | 0 | 75.00 | 75.00 | 45.00 | 0.000 |
| Towel to washer | 6 | 0 | 48.67 | 44.00 | 45.00 | −4.667 |
| Apple transfer | 21 | 1 | 61.43 | 59.05 | 45.71 | −2.381 |
| Cabinet wiping | 21 | 0 | 61.24 | 60.86 | 42.86 | −0.381 |
| Panda search | 21 | 0 | 92.29 | 91.90 | 71.43 | −0.381 |
| Shark delivery | 21 | 0 | 31.43 | 27.71 | 20.00 | −3.714 |

</details>

## Why the rules differ

The remaining rows produce a progress tie 7.31% of the time and a completion tie 22.09% of the time, counting joint ties in both rates. Selection probabilities change on 20.50% of the weighted combinations. Opposite winners move all the probability from one model to the other. A tie under just one metric moves half. The average amount moved is 11.82%.

| Comparison after removing the rows | Weighted share | Contribution to Δ (pp) |
|---|---:|---:|
| Same strict winner | 73.476% | 0 |
| Opposite strict winners | 3.144% | −0.470 |
| Only progress tied | 1.288% | +0.196 |
| Only completion tied | 16.066% | −0.457 |
| Both tied | 6.025% | 0 |

Each contribution averages the score difference over **all** combinations, assigning zero outside that category. Among combinations where probabilities change, 77.04% yield the same held-out score because both labels match. The full-group ordering alone cannot show this. For example, Pack and pour has two strict full-group reversals and a task-level Δ of zero.

### Three opposite choices you can trace

These are the first eligible cases for each sign of Δ in alphabetical platform, task, model and ID order. We exclude substitute footage when choosing examples only. The links point to published recording pages. The JSON preserves the publisher’s `view` notes and the training and held-out labels for all 11 observed category and sign combinations.

- **Color memory, +1.** Claude Fable 5.2 had 11.11% progress and 1/9 completions left, versus GPT-6.2 Sol at 16.67% and 0/9. The completion choice succeeded ([CD-42c32284aa82](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/recordings/fixed-base-bimanual/color-memory/CD-42c32284aa82.mp4)). The progress choice did not ([CD-3115fc31d8df](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/recordings/fixed-base-bimanual/color-memory/CD-3115fc31d8df.mp4)).
- **Upright bottle, 0.** Claude Fable 5.2 led on progress (62.5% versus 50%). Gemini 4 Neon led on completion (2/4 versus 1/4). Both held-out rows succeeded ([CD-15ebf1a431be](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/recordings/dexterous-hands/upright-bottle/CD-15ebf1a431be.mp4) and [CD-755554dab7d1](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/recordings/dexterous-hands/upright-bottle/CD-755554dab7d1.mp4)).
- **Screw in bulb, −1.** GPT-6.2 Astra led on progress (68.75% versus 62.5%) and succeeded ([CD-5dc80e47f3ba](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/recordings/dexterous-hands/screw-in-bulb/CD-5dc80e47f3ba.mp4)). Gemini 4 Neon led on completion (2/4 versus 1/4) and fell short ([CD-14ceb128b881](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/recordings/dexterous-hands/screw-in-bulb/CD-14ceb128b881.mp4)).

## Hold out an entire task

Four models covered all 18 tasks. For each held-out task we averaged each candidate’s group means equally over the other 17 tasks for each metric. We split weight evenly across any tied leaders and scored the resulting choices on the held-out task’s entire group means. The baseline gives each of the four candidates a quarter of the weight. A second comparison repeats that procedure for each of their six unordered pairs, averaging pairs within task.

| Candidates | Fixed (8) | Mobile (4) | Dexterous (3) | Humanoid (3) |
|---|---:|---:|---:|---:|
| Claude Fable 5.2, GPT-6.2 Astra, GPT-6.3 Astra, Gemini 4 Neon | 8 | 4 | 3 | 3 |
| Claude Opus 5.5, GPT-6.2 Sol | 8 | 4 | 0 | 0 |
| Gemini 4 Carbon, Gemini 4 Hydrogen | 8 | 0 | 0 | 0 |
| Gemini 4 Argon | 0 | 4 | 0 | 0 |

Zeros in this table denote missing coverage. In **18 of 18** folds both metrics picked GPT-6.3 Astra outright. Mean held-out completion was **67.78% under either rule**, versus **43.75%** uniformly. Both metrics also picked the same winner without ties in all 108 pair comparisons, scoring **54.81%** versus **43.75%** uniformly. The rule difference is zero in every platform. This comparison offers no separation between the rules. The candidate set and selection problem differ from the row holdout.

| Held-out platform group | Choose among four, either rule | Choose within pairs, either rule | Uniform |
|---|---:|---:|---:|
| Dexterous | 86.67% | 71.11% | 51.67% |
| Fixed | 57.50% | 43.33% | 36.56% |
| Humanoid | 66.67% | 55.56% | 36.67% |
| Mobile | 75.00% | 65.00% | 57.50% |

Each fold leaves other tasks on the same platform in the selection data. These results concern a fixed published set with small groups, unequal coverage and overlapping folds. They cannot establish independent predictive accuracy, generalization to new platforms, or a causal benefit from changing metrics. The edited recordings do not establish model latency. We did not run robots or rescore footage.

## Reproduce offline

Use Python 3.10+ with the standard library. Run from this directory. Cache the pinned manifest with the [setup instructions](README.md) first. The source parser checks its length, SHA-256, schema, identifiers and values. No command below downloads anything.

```sh
python -B real_pairs.py
python -B real_pairs.py --check
python -B test_real_pairs.py
```

Both programs accept `--manifest PATH` and `--output PATH`. The first command writes the derived file. The second recomputes it and checks the serialization, allowing newline differences. The test reads the CSV independently, rebuilds each training set by removing the held-out row, verifies all pairs, summaries, example references and whole-task choices, and exercises the CLI’s failure paths. No random draws or model training are involved. The [source dataset](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings) hosts the manifest and videos under its own terms.

## Read the JSON

- Join tasks by `platform` and `task_id`. Each `tasks[]` entry includes the original task name, unit, model denominators and full-group means. `coverage` counts tasks per model and platform.
- In `overall`, `platforms` and task `summary`, `orders` counts full-group comparisons and `order_share` uses equal task weights. `strict` is the sum of `agree` and `reverse`. `folds` counts row combinations.
- `completion` holds rates by selection rule, while `progress_pct` holds mean held-out progress on a 0–100 scale. `delta` is a rate difference. Multiply by 100 for percentage points. Under `reasons`, each category’s positive, zero and negative shares use the full denominator and sum to its share.
- Zip `pair_columns` with each `tasks[].pairs[]` array. `order` uses all rows. The five category columns describe the remaining rows. `progress`, `completion` and `uniform` are held-out completion rates by rule. `delta_*` columns give the three potentially nonzero contributions.
- `leave_task_out` has its own `pair_columns`. In each fold, `train` gives [mean progress in percent, completion rate] per candidate. Pick arrays list all tied winners. `scores` describes choosing among all four and `pair_mean` averages the six pair results. The `_pct` suffix marks held-out progress here.
- The program compares and aggregates exact fractions, then rounds derived values to 12 decimal places in JSON. Displayed totals can differ slightly from sums of rounded entries.
