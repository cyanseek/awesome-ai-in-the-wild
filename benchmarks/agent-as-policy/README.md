# How long did assembly take?

[中文](README.zh-CN.md) · [Watch both grips](https://cyanseek.github.io/awesome-ai-in-the-wild/case/agent-as-policy/?watch=grip) · [All 40 trials](https://cyanseek.github.io/awesome-ai-in-the-wild/case/agent-as-policy/#trials) · [JSON](../../docs/agent-policy.json)

Each system watched a demonstration, then used one YAM arm to fit a hexagonal ring onto a short post and a circular sleeve onto a stepped cylinder. Human judges checked that both pairs stayed assembled after the gripper released and withdrew.

| High reasoning effort | Successes | Mean on successes | Fastest | Slowest |
| --- | ---: | ---: | ---: | ---: |
| GPT-6 Astra in Codex CLI | 5/5 | 9.2 min | 7.9 min | 10.6 min |
| Claude Opus 5 in Claude Code | 5/5 | 22.2 min | 14.4 min | 31.9 min |

These are the authors’ results on one real robot task in [Table 2](https://agent-as-policy-2026.github.io/results.html#models-table2). Five attempts per configuration, different tools, manual resets and changes of arm side limit what we can infer about the models themselves. The published means can differ slightly from the averages of the rounded entries.

## Which runs are playing?

- [Closest task times](https://cyanseek.github.io/awesome-ai-in-the-wild/case/agent-as-policy/?watch=closest) opens Astra #2 (right arm) and Opus #3 (left arm). The wrist files include setup.
- [Eight chapters](https://cyanseek.github.io/awesome-ai-in-the-wild/case/agent-as-policy/?watch=grip) use Astra #5 and Opus #3, the fastest runs in those groups. Both used the left arm. The first close commands were at 97.79 and 356.27 seconds in the logs. The Opus file already runs at 2×, so its player seeks to 178.135 seconds. We play the files at 2× and 1×. Loading times can differ. A log entry can precede contact.
- [Terra misses, Sol succeeds](https://cyanseek.github.io/awesome-ai-in-the-wild/case/agent-as-policy/?watch=miss) links two 8× edits. We match each highlight by configuration and unique reported time.
- [Two cameras on Astra #3 at low effort](https://cyanseek.github.io/awesome-ai-in-the-wild/case/agent-as-policy/?watch=w-astra_low-3.t-astra_low-3) shows one attempt. Select **Pick trials** to change either side. The shared link preserves both choices. A camera can start earlier than its partner.

## Check the data

We joined the authors’ [trial cards](https://agent-as-policy-2026.github.io/trials.html#t-t2-astra_high-t02) to their [released manifest](https://huggingface.co/datasets/Agent-as-Policy/agent-as-policy/blob/bc7cd0c957528eae309e724970c758906ba54d5e/docs/paper_trials.json) by session stamp, then joined [camera metadata](https://huggingface.co/datasets/Agent-as-Policy/agent-as-policy/blob/bc7cd0c957528eae309e724970c758906ba54d5e/videos/metadata.csv) by full session ID. Model, effort and outcome must match. Eight configurations yielded **29 successes in 40 attempts**. Fable #5 and Luna #3 and #4 have no released camera files. All three failed and remain in the denominator.

From the repository root, use Python 3.10+ with the standard library. The first command works offline. The second fetches six sources and checks their [hashes](sources.json), including both event logs. The third also requests the first 768 bytes of each of 80 MP4 files to verify their headers. The script exits on a mismatch and leaves the snapshot intact.

```sh
python -B -m unittest discover -s tools -p test_assembly.py
python -B benchmarks/agent-as-policy/recount.py
python -B benchmarks/agent-as-policy/recount.py --media
```

## Credit

Mengzhao Jia, Yang Lin, Xixin Zhang, Zhihan Zhang, Meng Jiang. [Agent as Policy for Robotic Manipulation](https://arxiv.org/abs/2609.12541v4), 2026. We selected Table 2, linked trial IDs to videos, translated labels and calculated playback offsets. The [source data](https://huggingface.co/datasets/Agent-as-Policy/agent-as-policy/tree/bc7cd0c957528eae309e724970c758906ba54d5e) and derived index are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). All videos stream directly from the authors’ site or Hugging Face. [Media credits](../../VIDEO-CREDITS.md#agent-as-policy)
