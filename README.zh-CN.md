# Awesome AI in the Wild

**四份文件过了碎纸机。只给一张俯拍图，[看 GPT-6.3 Astra 怎么把它们拼回来。](https://x.com/thijs/status/2132926162313920640)**

[**打开实测站**](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/) · [English](README.md) · [JSON](data/cases.json) · [Agent skill](skills/ai-in-the-wild/SKILL.md) · [补充实测](https://github.com/cyanseek/awesome-ai-in-the-wild/issues/new/choose)

GPT-6.3 Astra、Claude 和 Gemini 在真实场景的表现。直接看结果、原片和失败样本。

**[对照 9 款模型的真机表现](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/robots/)** · 18 项任务、860 条计分记录、188 条录像链接。GPT-6.3 Astra 捡纸团 5 次全成，跨障碍只成功 2 次。

按内容查看  [GPT](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/?filter=gpt)  ·  [Claude](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/?filter=claude)  ·  [Gemini](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/?filter=gemini)  ·  [有反例](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/?filter=mixed)  ·  [机器人](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/?filter=robot)

| 给模型什么 | 结果 | 看现场 |
| --- | --- | --- |
| **[四份文件过了碎纸机，只留下一张俯拍图。](https://x.com/thijs/status/2132926162313920640)**<br>GPT-6.3 Astra | 作者没说碎了几份。按他的记录，Astra 用 **20 分钟**把四份都拼了回来。 | [@thijs](https://x.com/thijs/status/2132926162313920640) · [报道](https://runtimewire.com/article/gpt-6-3-astra-shredded-documents) · [中文报道](https://www.ithome.com/1/042/665.htm) |
| **[只拍白纸上 36 秒的光，放的是哪部电影？](https://www.bilibili.com/video/BV1tcUuz5Emt/?t=30)**<br>GPT-6.3 Astra Ultra | 视频里给出的答案是**《大话西游之月光宝盒》**。输入已静音，片单限定豆瓣 Top 250，允许写代码和联网。 | [子时以后](https://www.bilibili.com/video/BV1tcUuz5Emt/?t=30) · [作者置顶](https://www.bilibili.com/video/BV1tcUuz5Emt/#reply323284060945) · [揭晓](https://www.bilibili.com/video/BV1tcUuz5Emt/?t=39) |
| **[摇完骰盅，里面是几点？](https://x.com/weiyux2021/status/2132494564850282712)**<br>GPT-6.3 Astra | 蓝杯这次猜 **3**，开出来也是 **3**。TVBS 另拍了一次，Astra 猜 **5**，实际是 **1**。两次都有画面和声音。 | [@weiyux2021](https://x.com/weiyux2021/status/2132494564850282712) · [TVBS](https://news.tvbs.com.tw/life/4065744) · [YouTube](https://www.youtube.com/watch?v=3e472gERkqY) · [揭晓](https://www.bilibili.com/video/BV1WVUFz5Ey7/?t=45) · [再看一次失误](https://www.bilibili.com/video/BV1eEUAzqEMJ/?t=22) |
| **[只听键盘声，能猜出输入的中文吗？](https://x.com/op7418/status/2132000510773432730)**<br>GPT-6.3 Astra | 作者说第一次猜中了。**两位朋友用同一段录音都没复现**，后来只猜中部分文字。首次测试没有排除其他线索。 | [@op7418](https://x.com/op7418/status/2132000510773432730) · [作者更正](https://x.com/op7418/status/2132026916198871121) · [后续](https://x.com/op7418/status/2132057296339616066) · [排查记录](https://x.com/op7418/status/2132044620922278186) |
| **[拿四张没发过的照片，能猜到哪儿？](https://www.bilibili.com/video/BV1GTUKzkE3R/?t=775)**<br>GPT-6.3 Astra | 作者展示的结果是**四张全中**，分别在英国、俄蒙边境、斯里兰卡和贵州。照片是否曾公开、完整工具使用情况均未独立核实。 | [matiksのあい](https://www.bilibili.com/video/BV1GTUKzkE3R/?t=775) · [完整视频](https://www.bilibili.com/video/BV1GTUKzkE3R/) · [第 4 张](https://www.bilibili.com/video/BV1GTUKzkE3R/?t=763) |
| **[只给一张街景，能认出意大利莱科吗？](https://ccmdi.com/writing/geobench)**<br>Claude 3.7 Sonnet Thinking, Gemini 2.0 Flash | Claude 拿到 **4,999/5,000**，Gemini 也接近满分。不能移动或缩放。作者提醒，知名景点可能出现在训练资料里。 | [ccmdi](https://ccmdi.com/writing/geobench) · [代码](https://github.com/ccmdi/geobench) |
| **[眼睛里的倒影，能读到多小的字？](https://x.com/DoctorYev/status/2132540568379220366)**<br>GPT-6.3 Astra | 原片用了大字，脸和电脑都在镜头里。换成小字后，作者报告整词**置信度为 0–20%**，没有报告正确率。 | [@DoctorYev](https://x.com/DoctorYev/status/2132540568379220366) · [换小字](https://x.com/DoctorYev/status/2132884162206220649) · [拍摄条件](https://x.com/DoctorYev/status/2132564544778305811) · [中文报道](https://www.bilibili.com/video/BV1hYUuzHE8C/) |
| **[两只机械臂抢五块积木，各自都要三块。](https://lucyjcai.github.io/robot-arms-compete/)**<br>Claude Fable 5.2, GPT-6.2 Astra | 18 局里 Claude 赢 **13** 局，Astra 赢 **2** 局，另 **3** 局碰撞中止。四组实验的规则和记忆条件不同。 | [Lucy Cai & Kelly Lu](https://lucyjcai.github.io/robot-arms-compete/) · [视频](https://x.com/lucyjcai/status/2131125814045651171) |
| **[只拍半截笔杆，纸上写了什么？](https://x.com/hqmank/status/2131982229488492833)**<br>GPT-6.3 Astra | 一位作者连 Hello World 的大小写都猜对了。TVBS 写下 We are TVBS，模型答 I LOVE YOU。 | [@hqmank](https://x.com/hqmank/status/2131982229488492833) · [TVBS](https://news.tvbs.com.tw/life/4065744) · [中文报道](https://x.com/_wangbooth/status/2131750398017012027) |
| **[敲下的是苏轼的哪一首诗？](https://www.bilibili.com/video/BV1FnC2ztE2V/?t=185)**<br>GPT-6.3 Astra | 答案是**《赠刘景文》**。观众一开始就知道题材是古诗。视频展示了键声分析和答案，未公开完整的原始交互。 | [破壁人5th](https://www.bilibili.com/video/BV1FnC2ztE2V/?t=185) · [完整视频](https://www.bilibili.com/video/BV1FnC2ztE2V/) · [开场](https://www.bilibili.com/video/BV1FnC2ztE2V/?t=2) |
| **[听键声猜古诗，换一首还行吗？](https://linux.do/t/topic/3365373)**<br>GPT-6.3 Astra | 楼主说录音被认成了正确的**《静夜思》**。一位读者反馈，《定风波》被错认成了《水调歌头》。两次都用了熟悉的诗词。 | [马娟](https://linux.do/t/topic/3365373) · [读者反例](https://linux.do/t/topic/3365373/9) · [视频](https://www.bilibili.com/video/BV1FnC2ztE2V/) |
| **[白纸盖住摄像头，还能认出视频吗？](https://x.com/trackoor/status/2132669826766414203)**<br>GPT-6.3 Astra | 作者称，Astra 从纸面的明暗变化还原出 2 × 2 画面，78 秒认出了正在播放的 YouTube 视频。 | [@trackoor](https://x.com/trackoor/status/2132669826766414203) · [报道](https://runtimewire.com/article/researcher-says-gpt-6-3-astra-read-his-screen-through-a-paper-covered-webcam-in) |
| **[看 50 个实景取景点，能猜得多近？](https://geobench.org/)**<br>Claude Fable 5.2, Claude Opus 5.5, Gemini 3.8 Flash | GeoBench Photos 按距离计分。11 月 23 日快照中，Claude Fable 5.2 是 **4,424** 分，Opus 5.5 是 **4,371** 分。 | [GeoBench](https://geobench.org/) · [成绩](https://atlas.village.dev/benchmarks/geobench-photos) · [更多照片](https://www.geoguessbench.com/) |
| **[键盘没入镜，打了什么字？](https://www.reddit.com/r/OpenAI/comments/1yj4jm9/)**<br>GPT-6.3 Astra | Astra 猜出了一些词，换成随机字符后效果明显变差。手机视频同时有手部动作和键声，没有单独测纯音频。 | [TheReal4982](https://www.reddit.com/r/OpenAI/comments/1yj4jm9/) · [视频](https://x.com/TrungTPhan/status/2131925071069663676) · [后续](https://whatthefact.app/fact-checks/2026-12-13-gpt-6-3-astra-reads-keystrokes-from-phone-video-of-hands) · [中文报道](https://x.com/zhang_baoqing/status/2132043418088206589) |
| **[只听 56 秒，现场是什么样？](https://x.com/lawery_rolin/status/2131565952256930149)**<br>GPT-6.3 Astra | 作者将现场实拍与 Astra 听声音后写代码重建的画面并排放出，可以直接看它猜中了什么。 | [@lawery_rolin](https://x.com/lawery_rolin/status/2131565952256930149) |
| **[放杯子能满分，换成穿扎带呢？](https://labs.scale.com/blog/agentic-robotics-can-frontier-models-drive-a-real-robot)**<br>Gemini 4 Neon, GPT-6.2 Astra, Claude Fable 5.2 | Gemini 4 Neon 和 GPT-6.2 Astra 把杯子放上架子都拿到 **10/10**。穿扎带时，六款模型合计 **0/60**。 | [Scale Labs](https://labs.scale.com/blog/agentic-robotics-can-frontier-models-drive-a-real-robot) |
| **[对电脑说一句话，真机械臂能动手吗？](https://x.com/joshgruenstein/status/2132690652102037679)**<br>OpenAI Skydive | Tutor Intelligence 称通过电脑控制界面**第一次就成功**了。公开了一段原速视频，未披露底层模型版本和多次测试结果。 | [Tutor Intelligence](https://x.com/joshgruenstein/status/2132690652102037679) · [产品介绍](https://openai.com/index/meet-skydive/) |
| **[用陌生的控制台装礼盒，错了会改吗？](https://x.com/nikhilabm/status/2132725993974743377)**<br>OpenAI Skydive | 作者称 Skydive 操作机器人装礼盒，途中**发现错误并纠正**。原帖展示了一次操作，未说明底层模型。 | [Nikhil Abraham](https://x.com/nikhilabm/status/2132725993974743377) |
| **[真机做八项桌面任务，96 分要花多久？](https://x.com/ArtificialAnlys/status/2131542968603668871)**<br>GPT-6.3 Astra, GPT-6.2 Astra | AA-Robotics 报告 GPT-6.3 Astra 得 **96 分**，平均每题约 **22 分钟**。6.2 得 79 分。量表允许部分得分。 | [Artificial Analysis](https://x.com/ArtificialAnlys/status/2131542968603668871) · [方法](https://artificialanalysis.ai/articles/aa-robotics/) |
| **[机器狗视角下的办公室](https://www.anthropic.com/research/claude-plays-robotics)**<br>Claude Opus 4.6 | Anthropic 在实体 Go2 上观察到，Claude 会借画面中央的准星判断是否对齐。原文还记录了深度图实验。 | [Anthropic](https://www.anthropic.com/research/claude-plays-robotics) |
| **[下一辆车要装哪种支架？](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/)**<br>Gemini Robotics 2.5 | Google 称，机器人在工厂试点里按装配顺序分拣支架，成功率为 **96%**。原文未给出该数字对应的试次。 | [Google DeepMind](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/) |
| **[允许走动观察，模型能找到哪里？](https://huanzhimao.com/GeoGuessr-Bench/)**<br>Claude Opus 4.8, Gemini 3.1 Pro | Claude Opus 4.8 在竞赛定位子集平均得 **4,352.4** 分。每题最多操作 40 步，和单张静态图的条件不同。 | [Mao et al.](https://huanzhimao.com/GeoGuessr-Bench/) |

输入、工具和用时各异，单条视频无法给出成功率。每条都附有出处，原片归各自作者所有。

## 离线查询

克隆仓库后用 Python 3.10+ 运行，无需安装其他依赖或提供密钥。

~~~sh
python tools/search.py --model Claude
python tools/search.py --kind mixed --json
python tools/search.py 键盘
~~~

## 参与整理

欢迎附上原片链接、模型、输入和结果，尤其是失败样本和独立复测。请勿提交私人资料。[收录规则](CONTRIBUTING.md) · [Atom](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/feed.xml) · [llms.txt](https://cyanseek.github.io/awesome-ai-in-the-wild/llms.txt)
