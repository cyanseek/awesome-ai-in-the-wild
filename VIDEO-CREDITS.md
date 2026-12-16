# Video credits · 片源与许可

## The three glasses

The [7-second clip](docs/clips/glasses.mp4) shows the **input** to a visual question. [Agnify’s experiment](https://blog.agnify.ai/gpt-6-3-astra-grounded-video-qa/#where-it-loses-a-choice-it-leaves-open) reports the models’ answers and HOTA tracking scores. We did not run the models. The screenshots and prediction boxes from the article are not included.

- **Perception Test**, videos/video_5988.mp4, © 2022 DeepMind Technologies Limited. [Dataset, authors and license](https://github.com/google-deepmind/perception_test#license-and-disclaimer) · [Paper](https://arxiv.org/abs/2305.13786) · [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/).
- The source comes from the grounded question answering training videos. [Original archive](https://storage.googleapis.com/dm-perception-test/zip_data/grounded_question_train_videos.zip) (7.87 GB). SHA-256 of the single uncompressed MP4 file is `c02da0cc188b5c1e345cd44ff3488016cf3e52826f4a5ffe0d433a32c9f144e5`.
- We took seconds 16.1 to 23.1, removed sound, resized the video and converted it to MP4, WebP previews and JPEG stills. For the README, a separate text panel summarizes the reported results in English or Chinese. All files in [docs/clips](docs/clips) retain CC BY 4.0. The repository's software license does not replace this media license.

视频节选自 Perception Test 第 5988 条实拍素材，展示题目输入。原片截取 16.1 至 23.1 秒，静音、缩放并转码。README 动图和封面另加模型结果说明。测试结果由 Agnify 报告，标注框请看原文。片段与预览适用上列 CC BY 4.0 许可。

## Original players

Selecting a Bilibili test opens the platform's [embedded player](https://player.bilibili.com/) at the relevant point. The player connects to Bilibili, which receives a browser request. No third-party recording from that player is mirrored. Source links remain available if embedding or autoplay is unavailable.

- [Dice cup · 李莫游](https://www.bilibili.com/video/BV1WVUFz5Ey7/?t=39) and [another roll · 北荒孤鳩](https://www.bilibili.com/video/BV1eEUAzqEMJ/?t=18). These are separate reports.
- [Light on paper · 子时以后](https://www.bilibili.com/video/BV1tcUuz5Emt/?t=26)
- [Typing and a poem · 破壁人5th](https://www.bilibili.com/video/BV1FnC2ztE2V/?t=180)
- [Another typing test · AndsomeR](https://www.bilibili.com/video/BV1w5UFzCE8x/) · [original thread and Claude follow-up](https://linux.do/t/topic/3362295)
- [Four handwriting choices · NFS360](https://www.bilibili.com/video/BV1ScCyzaEKE/?t=31)

选择 B 站视频时，浏览器将连接哔哩哔哩的官方播放器。原视频由各自的发布者托管，未转载到本仓库。若当地网络无法播放，可直接读结果、条件和来源。

## Robocurve

[Six Easy Tasks](https://robocurve.org/blog/six-easy-tasks/) · [RoboDojo-RC](https://robocurve.org/blog/codex-vs-inspect-robots/) · [All runs](https://robocurve.org/all-runs/) · [How we selected the recordings](benchmarks/robocurve/)

Robocurve hosts the recordings, human teleoperation demonstration and trial logs. This project distributes links, derived figures and summaries. Its software license does not apply to the original videos. Choosing a recording or opening a playback link with `?watch=` sends media requests to Robocurve. The three-view player starts at 315, 280 and 333 seconds in Bottle trials 10, 17 and 1. The 15-second view manually lines up the last movement in three separate recordings. It leaves each score unchanged. The operator demonstration is a 10-second time-compressed excerpt provided by Robocurve.

真机录像、人工遥操作示范和逐次日志均来自 Robocurve。选择录像或打开带 `?watch=` 的播放链接会直接请求原站。三条上盖录像按放瓶动作选择起点，分别从第 10、17、1 次的 315、280、333 秒开始，同看 15 秒。人工遥操作片段由原作者加速至 10 秒。仓库只附链接和分析，软件许可不涵盖原片。

## Agent as Policy

[Authors’ table](https://agent-as-policy-2026.github.io/results.html#models-table2) · [Videos and trial metadata](https://huggingface.co/datasets/Agent-as-Policy/agent-as-policy/tree/bc7cd0c957528eae309e724970c758906ba54d5e) · [Attribution and method](benchmarks/agent-as-policy/)

The authors host two chapter recordings, four edits and 37 pairs of original camera files. Selecting playback or following a `?watch=` link requests the files from the project site or Hugging Face. We link the videos and publish a derived index under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The code license covers none of the recordings.

作者网站提供两段带章节的录像和四段剪辑，Hugging Face 提供 37 次双机位原片。点击播放或打开带 `?watch=` 的链接时，浏览器直接连接对应来源。仓库收录链接及按 CC BY 4.0 共享的整理数据，录像权利归原作者。
