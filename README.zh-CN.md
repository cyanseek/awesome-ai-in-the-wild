# Awesome AI in the Wild

**四份文件过了碎纸机。只给一张俯扫图，[看 GPT-6.3 Astra 怎么把它们拼回来。](https://x.com/thijs/status/2132926162313920640)**

[English](README.md) · [数据](data/cases.json) · [补充实测](https://github.com/cyanseek/awesome-ai-in-the-wild/issues/new)

收集发生在现实世界的 AI 实测。原视频、结果、翻车现场放在一起。

| 给模型什么 | 结果 | 看现场 |
| --- | --- | --- |
| **[四份碎纸，一张俯扫图](https://x.com/thijs/status/2132926162313920640)**<br>GPT-6.3 Astra | 没告诉模型有几份文件。原作者称，Astra 用 20 分钟把四份都拼回来了。 | [@thijs](https://x.com/thijs/status/2132926162313920640) · [Context](https://runtimewire.com/article/gpt-6-3-astra-shredded-documents) · [中文](https://www.ithome.com/1/042/665.htm) |
| **[白纸盖住摄像头，还能认出视频吗？](https://x.com/trackoor/status/2132669826766414203)**<br>GPT-6.3 Astra | 作者称，Astra 从纸面的明暗变化还原出 2 × 2 画面，78 秒认出了正在播放的 YouTube 视频。 | [@trackoor](https://x.com/trackoor/status/2132669826766414203) · [Context](https://runtimewire.com/article/researcher-says-gpt-6-3-astra-read-his-screen-through-a-paper-covered-webcam-in) |
| **[摇完骰盅，里面是几点？](https://x.com/weiyux2021/status/2132494564850282712)**<br>GPT-6.3 Astra | 网传片段猜中。TVBS 另拍一次，Astra 猜 **5**，开盅是 **1**。两次给的都是带声音的视频。 | [@weiyux2021](https://x.com/weiyux2021/status/2132494564850282712) · [TVBS](https://news.tvbs.com.tw/life/4065744) · [YouTube](https://www.youtube.com/watch?v=3e472gERkqY) |
| **[键盘没入镜，打了什么字？](https://www.reddit.com/r/OpenAI/comments/1yj4jm9/)**<br>GPT-6.3 Astra | Astra 猜出了一些词，换成随机字符后效果明显变差。手机视频同时有手部动作和键声，没有单独测纯音频。 | [TheReal4982](https://www.reddit.com/r/OpenAI/comments/1yj4jm9/) · [Video](https://x.com/TrungTPhan/status/2131925071069663676) · [Follow-up](https://whatthefact.app/fact-checks/2026-12-13-gpt-6-3-astra-reads-keystrokes-from-phone-video-of-hands) · [中文](https://x.com/zhang_baoqing/status/2132043418088206589) |
| **[能从眼睛里的反光读出字吗？](https://x.com/DoctorYev/status/2132540568379220366)**<br>GPT-6.3 Astra | 线索来自角膜反光。大字演示引发关注，换小字后，作者给出的整词置信度只有 0–20%。 | [@DoctorYev](https://x.com/DoctorYev/status/2132540568379220366) · [Smaller text](https://x.com/DoctorYev/status/2132884162206220649) |
| **[这张照片是在哪儿拍的？](https://geobench.org/)**<br>Claude Opus 5.5, Claude Fable 5.2, Gemini | GeoBench Photos 用 50 个真实全景取景点比较不同模型。猜测位置离实际地点越近，分数越高。 | [GeoBench](https://geobench.org/) · [Scores](https://atlas.village.dev/benchmarks/geobench-photos) · [More photos](https://www.geoguessbench.com/) |
| **[只拍半截笔杆，纸上写了什么？](https://x.com/hqmank/status/2131982229488492833)**<br>GPT-6.3 Astra | 一位作者连 Hello World 的大小写都猜对了。TVBS 写下 We are TVBS，模型答 I LOVE YOU。 | [@hqmank](https://x.com/hqmank/status/2131982229488492833) · [TVBS](https://news.tvbs.com.tw/life/4065744) · [中文](https://x.com/_wangbooth/status/2131750398017012027) |
| **[只听 56 秒，现场是什么样？](https://x.com/lawery_rolin/status/2131565952256930149)**<br>GPT-6.3 Astra | 作者将现场实拍与 Astra 听声音后写代码重建的画面并排放出，可以直接看它猜中了什么。 | [@lawery_rolin](https://x.com/lawery_rolin/status/2131565952256930149) |
| **[机器狗视角下的办公室](https://www.anthropic.com/research/claude-plays-robotics)**<br>Claude Opus 4.6 | Anthropic 在实体 Go2 上观察到，Claude 会借画面中央的准星判断是否对齐。原文还记录了深度图实验。 | [Anthropic](https://www.anthropic.com/research/claude-plays-robotics) |

各项结果来自原作者或报道方。输入、工具和用时不同，单条视频无法给出成功率。原片归各自作者所有。

## 参与整理

欢迎附上原片链接、模型、输入和结果。尤其欢迎失败样本和独立复测。请勿提交私人资料。
