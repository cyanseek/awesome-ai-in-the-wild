# Awesome AI in the Wild

**只问哪只杯子最高。GPT-6.3 Astra 选了三只，GPT-6 Astra 只选了高脚杯。**

[**看 7 秒原片**](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/case/cup-video/) · [全部实测](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/) · [同题对比](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/compare/) · [真机榜](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/robots/) · [English](README.md)

<a href="https://cyanseek.github.io/awesome-ai-in-the-wild/zh/case/cup-video/"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/clips/glasses-zh.jpg"><img src="docs/clips/glasses-zh.webp" alt="只问哪只杯子最高。GPT-6.3 Astra 选了三只，GPT-6 Astra 只选了高脚杯。" width="850"></picture></a>

[Agnify 实测](https://blog.agnify.ai/gpt-6-3-astra-grounded-video-qa/#where-it-loses-a-choice-it-leaves-open) · [Perception Test #5988](VIDEO-CREDITS.md) · © 2022 DeepMind Technologies Limited · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 静音节选，另加结果说明。

[猜中骰子](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/?clip=dice) · [换人再掷，猜错了](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/?clip=miss) · [白纸猜电影](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/?clip=movie) · [听键盘声猜诗](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/?clip=typing) · [听笔猜字](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/?clip=letters)

GPT-6.3 Astra、Claude 和 Gemini 的真实世界多模态测评。碎纸复原、听键盘声、白纸反光猜电影、照片定位与机器人，附原视频、输入条件和失败案例。

**[再听一组键盘声](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/?clip=poets)** · 作者称提示词不变，Astra 猜中，Claude 猜错。[作者原帖与失手截图](https://linux.do/t/topic/3362295/2)

**[Astra、Claude、Gemini 同题对比](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/compare/)**

| 任务 | GPT-6.3 Astra | Claude Opus 5.5 | Claude Fable 5.2 | Gemini 4 Neon |
| --- | ---: | ---: | ---: | ---: |
| [搬苹果](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/recordings/mobile-bimanual/apple-transfer/CD-4240725bf780.mp4) | 2/5 | 5/5 | 2/5 | 2/5 |
| [把面包放进烤面包机](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/recordings/gpt-6.3-astra/fixed-base-bimanual/toaster-loading/CD-b76e82510bc1.mp4) | 4/5 | 0/10 | 0/10 | 2/10 |
| [按描述选中视频里的物体](https://blog.agnify.ai/gpt-6-3-astra-grounded-video-qa/#results) | 97.3% | 92.7% | — | 96.0% |
| [精确读出数值](https://playground.roboflow.com/evals/ocr) | 79.6% | 69.6% | 77.4% | 83.5% |
| [在照片中检测物体](https://playground.roboflow.com/evals/object-detection) | 75.7% | 60.1% | 68.2% | 71.2% |

苹果按目标计，允许多次尝试。面包按试次计。横线表示未列成绩。仅在同一行对比。

**[对照 9 款模型的真机表现](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/robots/)** · 18 项任务、860 条计分记录、188 条录像链接。GPT-6.3 Astra 捡纸团 5 次全成，跨障碍只成功 2 次。

**[Claude 的进度更高，Gemini 立起瓶子的次数更多。](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/robots/pairs/)** Claude Fable 5.2 平均进度 70%，成功 2/5。Gemini 4 Neon 平均进度 60%，成功 3/5。344 组对比中，有 13 组按两种指标选出了不同的赢家。

[![两项任务的完整成功次数](docs/share/zh/robots.png)](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/robots/)

没人告诉 GPT-6.3 Astra 碎了几份文件。[作者说，20 分钟后，四份都拼了回来。](https://x.com/thijs/status/2132926162313920640)

[JSON](data/cases.json) · [Raw JSON](https://raw.githubusercontent.com/cyanseek/awesome-ai-in-the-wild/main/data/cases.json) · [Agent skill](skills/ai-in-the-wild/SKILL.md) · [补充实测](https://github.com/cyanseek/awesome-ai-in-the-wild/issues/new/choose)

按内容查看  [GPT](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/?filter=gpt)  ·  [Claude](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/?filter=claude)  ·  [Gemini](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/?filter=gemini)  ·  [有反例](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/?filter=mixed)  ·  [机器人](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/?filter=robot)

| 给模型什么 | 结果 | 看现场 |
| --- | --- | --- |
| **[四份文件，被碎纸机打成了碎片。](https://x.com/thijs/status/2132926162313920640)**<br>GPT-6.3 Astra | 作者没说碎了几份。他称 **20 分钟拼回四份**，演示可见纸片正反面。另一人换了纸，复原的字对不上，未注明型号。 | [@thijs](https://x.com/thijs/status/2132926162313920640) · [报道](https://runtimewire.com/article/gpt-6-3-astra-shredded-documents) · [中文报道](https://www.ithome.com/1/042/665.htm) · [画面分析](https://fstoppers.com/artificial-intelligence/stanford-student-says-ai-model-rebuilt-shredded-photo-and-three-documents-20-906019) · [碎纸机型号](https://x.com/thijs/status/2132945718017232942) · [他人失误](https://x.com/hardiksd/status/2132934369367269654) · [补近照](https://x.com/hardiksd/status/2132939367463457262) |
| **[只拍白纸上 36 秒的光，放的是哪部电影？](https://www.bilibili.com/video/BV1tcUuz5Emt/?t=30)**<br>GPT-6.3 Astra Ultra | 视频里给出的答案是**《大话西游之月光宝盒》**。输入已静音，片单限定豆瓣 Top 250，允许写代码和联网。 | [子时以后](https://www.bilibili.com/video/BV1tcUuz5Emt/?t=30) · [作者置顶](https://www.bilibili.com/video/BV1tcUuz5Emt/#reply323284060945) · [揭晓](https://www.bilibili.com/video/BV1tcUuz5Emt/?t=39) |
| **[摇完骰盅，里面是几点？](https://x.com/weiyux2021/status/2132494564850282712)**<br>GPT-6.3 Astra | 蓝杯猜 **3**，开出 **3**。TVBS 另拍了一次，猜 5，开出 1。两段视频都有声音。知乎评论者翼枫另测一回，首猜 1，实际是 5。 | [@weiyux2021](https://x.com/weiyux2021/status/2132494564850282712) · [TVBS](https://news.tvbs.com.tw/life/4065744) · [YouTube](https://www.youtube.com/watch?v=3e472gERkqY) · [揭晓](https://www.bilibili.com/video/BV1WVUFz5Ey7/?t=45) · [再看一次失误](https://www.bilibili.com/video/BV1eEUAzqEMJ/?t=22) · [知乎评论中的失误](https://www.zhihu.com/question/2115698343007593278/answer/2116109643785180154#comment-11636807334) |
| **[只听键盘声，能猜出输入的中文吗？](https://x.com/op7418/status/2132000510773432730)**<br>GPT-6.3 Astra, Claude Fable | 作者称第一次猜中了。**两位朋友用同一录音都没复现**。改提示后，Fable 和 Astra 都只答对部分文字。Fable 版本未披露，首次测试未排除其他线索。 | [@op7418](https://x.com/op7418/status/2132000510773432730) · [作者更正](https://x.com/op7418/status/2132026916198871121) · [后续](https://x.com/op7418/status/2132057296339616066) · [排查记录](https://x.com/op7418/status/2132044620922278186) · [知乎讨论](https://www.zhihu.com/question/2115855807636160853) |
| **[听键盘声猜古诗，换成 Claude 呢？](https://linux.do/t/topic/3362295)**<br>GPT-6.3 Astra, Claude | 作者称 Astra 猜中了，**Claude 猜错了一首**，提示词没换。帖子附原片、录音与 Claude 失手截图。Claude 的具体版本和完整试次未披露。 | [AndsomeR](https://linux.do/t/topic/3362295) · [视频](https://www.bilibili.com/video/BV1w5UFzCE8x/?t=0) · [Claude 失手截图](https://linux.do/t/topic/3362295/2) · [作者录音帖](https://linux.do/t/topic/3362295/16) · [提示说明](https://linux.do/t/topic/3362295/18) |
| **[同一段 23 秒的键盘声，换个模型还能猜中吗？](https://www.zhihu.com/question/2115855807636160853/answer/2116114462168069257)**<br>GPT-6.3 Astra, GLM 5.4 Max | 知乎答主称，**Astra 猜出了古诗**。同一段录音换台电脑交给 GLM 5.4 Max，47 分钟没猜中。后来 DeepSeek 引用了网上的分析，这一轮不能算盲测。 | [知乎用户](https://www.zhihu.com/question/2115855807636160853/answer/2116114462168069257) · [作者公开录音](https://github.com/menzi11/my-keyboard-snitched) · [另一段录音](https://www.zhihu.com/question/2115855807636160853/answer/2116341137623495608) · [日常文字](https://www.zhihu.com/question/2115855807636160853/answer/2116229479559328902) |
| **[换段内容，还能听出来吗？](https://www.zhihu.com/question/2115855807636160853/answer/2116341137623495608)**<br>GPT-6.3 Astra Ultra | 另一位知乎答主用了**自己的录音**，内容与《静夜思》无关。开到 Ultra，连字数都没猜对。依据公开摘录，两人用的录音不同。 | [知乎答主](https://www.zhihu.com/question/2115855807636160853/answer/2116341137623495608) · [回答摘录](https://isaidumber.today/zh/model/gpt/version/gpt6-3astra#:~:text=字数都猜错了) · [猜中古诗的回答](https://www.zhihu.com/question/2115855807636160853/answer/2116114462168069257) |
| **[拿四张没发过的照片，能猜到哪儿？](https://www.bilibili.com/video/BV1GTUKzkE3R/?t=775)**<br>GPT-6.3 Astra | 作者展示的结果是**四张全中**，分别在英国、俄蒙边境、斯里兰卡和贵州。照片是否曾公开、完整工具使用情况均未独立核实。 | [matiksのあい](https://www.bilibili.com/video/BV1GTUKzkE3R/?t=775) · [完整视频](https://www.bilibili.com/video/BV1GTUKzkE3R/) · [第 4 张](https://www.bilibili.com/video/BV1GTUKzkE3R/?t=763) |
| **[只给一张街景，能认出意大利莱科吗？](https://ccmdi.com/writing/geobench)**<br>Claude 3.7 Sonnet Thinking, Gemini 2.0 Flash | Claude 拿到 **4,999/5,000**，Gemini 也接近满分。不能移动或缩放。作者提醒，知名景点可能出现在训练资料里。 | [ccmdi](https://ccmdi.com/writing/geobench) · [代码](https://github.com/ccmdi/geobench) |
| **[眼睛里的倒影，能读出多少字？](https://x.com/DoctorYev/status/2132540568379220366)**<br>GPT-6.3 Astra | 原片里脸和电脑都在镜头中。作者称，演示中整词**置信度为 0–20%**。后来另发了小字号照片，未公布正确率。 | [@DoctorYev](https://x.com/DoctorYev/status/2132540568379220366) · [拍摄条件](https://x.com/DoctorYev/status/2132564544778305811) · [中文转载](https://www.bilibili.com/video/BV1hYUuzHE8C/) · [后续](https://x.com/DoctorYev/status/2132884162206220649) |
| **[知乎网友把打字、录音和推理分给三台设备](https://www.zhihu.com/question/2115855807636160853)**<br>GPT-6.3 Astra Ultra | 热榜存档中的提问者称，**约 10 分钟**猜中了输入内容，常见古诗更容易猜中。未核到原始录音、完整作答与试次。 | [知乎提问者](https://www.zhihu.com/question/2115855807636160853) · [题目存档](https://52tool.net/zhihu/detail/447) · [猜中古诗的回答](https://www.zhihu.com/question/2115855807636160853/answer/2116114462168069257) · [另一段录音](https://www.zhihu.com/question/2115855807636160853/answer/2116341137623495608) |
| **[笔尖没入镜，写的是 A、B、C 还是 D？](https://www.bilibili.com/video/BV1ScCyzaEKE/?t=31)**<br>GPT-6.3 Astra | NFS360 公布的同一组十题中，只听声、静音看笔、看笔听声各 **10/10**。一人一轮，每次新开会话取首答。另有一次录音读取失败，重开后再测。 | [NFS360](https://www.bilibili.com/video/BV1ScCyzaEKE/?t=31) · [完整视频](https://www.bilibili.com/video/BV1ScCyzaEKE/) · [揭晓](https://www.bilibili.com/video/BV1ScCyzaEKE/?t=46) |
| **[挡住笔尖拍了 34 秒，没给选项和字数，整句能读对吗？](https://zhuanlan.zhihu.com/p/2116216345616504767)**<br>GPT-6.3 Astra | 毛三说写的是「你能给人拍宣传片吗」，Astra 猜成「你能给人物写传记吗」。按位置核对，**九字对六字**，整句意思变了。 | [毛三说](https://zhuanlan.zhihu.com/p/2116216345616504767) |
| **[两只机械臂抢五块积木，各自都要三块。](https://lucyjcai.github.io/robot-arms-compete/)**<br>Claude Fable 5.2, GPT-6.2 Astra | 18 局里 Claude 赢 **13** 局，Astra 赢 **2** 局，另 **3** 局碰撞中止。四组实验的规则和记忆条件不同。 | [Lucy Cai & Kelly Lu](https://lucyjcai.github.io/robot-arms-compete/) · [视频](https://x.com/lucyjcai/status/2131125814045651171) |
| **[哪只杯子最高？](https://blog.agnify.ai/gpt-6-3-astra-grounded-video-qa/#where-it-loses-a-choice-it-leaves-open)**<br>GPT-6.3 Astra, GPT-6 Astra | GPT-6.3 Astra 把**三个杯子都框了**，前一代 GPT-6 Astra 只框出高脚杯。这一题的跟踪得分分别为 0.56 和 0.98。 | [Agnify](https://blog.agnify.ai/gpt-6-3-astra-grounded-video-qa/#where-it-loses-a-choice-it-leaves-open) · [整套得分](https://blog.agnify.ai/gpt-6-3-astra-grounded-video-qa/#results) |
| **[搬苹果到指定地点，谁做完了？](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/recordings/mobile-bimanual/apple-transfer/CD-4240725bf780.mp4)**<br>Claude Opus 5.5, GPT-6.3 Astra, Claude Fable 5.2, Gemini 4 Neon | Claude Opus 5.5 完成 **5/5 个目标**，Astra、Fable 和 Neon 都是 2/5。移动任务的一个目标可能包括多次尝试。 | [Current Robotics](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/recordings/mobile-bimanual/apple-transfer/CD-4240725bf780.mp4) · [Astra 未完成](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/recordings/gpt-6.3-astra/mobile-bimanual/apple-transfer/CD-da3c5dda0c1d.mp4) · [逐项对照](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/robots/?models=0,1,2,4#apple-transfer) · [计分清单](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/manifest.csv) |
| **[只拍半截笔杆，纸上写了什么？](https://x.com/hqmank/status/2131982229488492833)**<br>GPT-6.3 Astra | Kai 称，连 Hello World 的大小写都猜对了。TVBS 写下 We are TVBS，模型却答**「I LOVE YOU」**。 | [@hqmank](https://x.com/hqmank/status/2131982229488492833) · [TVBS](https://news.tvbs.com.tw/life/4065744) · [另一则中文实测](https://x.com/_wangbooth/status/2131750398017012027) |
| **[笔尖和写下的字，全在画面外。](https://www.zhihu.com/question/2115698343007593278/answer/2115961480625628257)**<br>GPT-6.3 Astra | 卜寒兮说，Codex 里的 Astra 猜对了 **“Do not study hard”**。视频有声，只露出部分笔杆，笔尖和写下的字始终没入镜。 | [卜寒兮](https://www.zhihu.com/question/2115698343007593278/answer/2115961480625628257) · [回答摘录](https://isaidumber.today/zh/model/gpt/version/gpt6-3astra#:~:text=笔尖和写字的位置都在画面下沿之外) · [另一则中文实测](https://x.com/hqmank/status/2131982229488492833) · [他人失误](https://www.bilibili.com/video/BV1mcCyzaEy8/) |
| **[听两次倒水声，量杯里分别有多少水？](https://www.bilibili.com/video/BV1cWUwzLEv5/?t=68)**<br>GPT-6.3 Astra | 视频给出的估计是 **200 和 240 毫升**。作者按实拍刻度读出约 200 和 250 毫升，第二次少估了约 10 毫升。完整提示词未核实。 | [北斗导航Compass](https://www.bilibili.com/video/BV1cWUwzLEv5/?t=68) · [揭晓](https://www.bilibili.com/video/BV1cWUwzLEv5/?t=84) · [完整视频](https://www.bilibili.com/video/BV1cWUwzLEv5/) |
| **[先给出整副牌的顺序，再看切牌视频，哪张到了最上面？](https://www.zhihu.com/question/2079054472190469850/answer/2116322388166165958)**<br>GPT-6.3 Astra | 字母榜公布了答案。Astra 猜原来第 16 张**红桃 8**，实际是第 11 张**黑桃 10**。 | [字母榜](https://www.zhihu.com/question/2079054472190469850/answer/2116322388166165958) · [36Kr](https://eu.36kr.com/zh/p/4113471639799298) |
| **[四片拼对了，六片还能读出来吗？](https://www.youtube.com/watch?v=yyZWQ8q6l4M)**<br>Gemini 3 | 据演示报道，Gemini 读对了**四片**纸上的句子。另一句话被撕成六片，两次都没读对。句子和碎片数都变了。 | [Space Kangaroo](https://www.youtube.com/watch?v=yyZWQ8q6l4M) · [结果报道](https://tech.supercarblondie.com/man-tests-if-gemini-3-ai-can-successfully-repair-torn-piece-of-paper-as-image-puzzle/) |
| **[敲下的是苏轼的哪一首诗？](https://www.bilibili.com/video/BV1FnC2ztE2V/?t=185)**<br>GPT-6.3 Astra | 答案是**《赠刘景文》**。观众一开始就知道题材是古诗。视频展示了键声分析和答案，未公开完整的原始交互。 | [破壁人5th](https://www.bilibili.com/video/BV1FnC2ztE2V/?t=185) · [完整视频](https://www.bilibili.com/video/BV1FnC2ztE2V/) · [开场](https://www.bilibili.com/video/BV1FnC2ztE2V/?t=2) |
| **[听键声猜古诗，换一首还行吗？](https://linux.do/t/topic/3365373)**<br>GPT-6.3 Astra | 楼主说录音被正确认成了**《静夜思》**。一位读者说《定风波》被错认成《水调歌头》，该回复未指明型号。 | [马娟](https://linux.do/t/topic/3365373) · [读者反例](https://linux.do/t/topic/3365373/9) · [另一首诗](https://www.bilibili.com/video/BV1FnC2ztE2V/) |
| **[看老电表上的五根指针，读数是多少？](https://playground.roboflow.com/evals/ocr)**<br>Gemini 4 Neon, GPT-6.3 Astra, Claude Fable 5.2, Claude Opus 5.5 | 示例 02 的标准答案是 **99009**。12 月 14 日整组单值读取题中，high 档 Neon 83.5%、Astra 79.6%、Fable 77.4%、Opus 69.6%。该题未列各模型单独答案。 | [Roboflow](https://playground.roboflow.com/evals/ocr) |
| **[白纸盖住摄像头，还能认出视频吗？](https://x.com/trackoor/status/2132669826766414203)**<br>GPT-6.3 Astra | 作者称，Astra 从纸面的明暗变化还原出 2 × 2 画面，78 秒认出了正在播放的 YouTube 视频。 | [@trackoor](https://x.com/trackoor/status/2132669826766414203) · [报道](https://runtimewire.com/article/researcher-says-gpt-6-3-astra-read-his-screen-through-a-paper-covered-webcam-in) |
| **[看 50 个实景取景点，能猜得多近？](https://atlas.village.dev/benchmarks/geobench-photos)**<br>Claude Fable 5.2, Claude Opus 5.5, Gemini 3.8 Flash | GeoBench Photos 按距离计分。11 月 23 日快照中，Claude Fable 5.2 是 **4,424** 分，Opus 5.5 是 **4,371** 分。 | [GeoBench](https://atlas.village.dev/benchmarks/geobench-photos) · [GeoBench](https://geobench.org/) · [更多照片](https://www.geoguessbench.com/) |
| **[键盘没入镜，打了什么字？](https://www.reddit.com/r/OpenAI/comments/1yj4jm9/)**<br>GPT-6.3 Astra | 原作者称识别出了单词。视频同时有手部动作和键声。另据 What the Fact 报道，换成随机字符后几乎没能识别。 | [TheReal4982](https://www.reddit.com/r/OpenAI/comments/1yj4jm9/) · [视频](https://x.com/TrungTPhan/status/2131925071069663676) · [后续](https://whatthefact.app/fact-checks/2026-12-13-gpt-6-3-astra-reads-keystrokes-from-phone-video-of-hands) · [中文报道](https://x.com/zhang_baoqing/status/2132043418088206589) |
| **[只听 56 秒，现场是什么样？](https://x.com/lawery_rolin/status/2131565952256930149)**<br>GPT-6.3 Astra | 作者称只给了 **56 秒的声音**。上方是现场实拍，下方是 Astra 听完后写代码重建的画面。 | [@lawery_rolin](https://x.com/lawery_rolin/status/2131565952256930149) |
| **[放杯子能满分，换成穿扎带呢？](https://labs.scale.com/blog/agentic-robotics-can-frontier-models-drive-a-real-robot)**<br>Gemini 4 Neon, GPT-6.2 Astra, Claude Fable 5.2 | Gemini 4 Neon 和 GPT-6.2 Astra 把杯子放上架子都拿到 **10/10**。穿扎带时，六款模型合计 **0/60**。 | [Scale Labs](https://labs.scale.com/blog/agentic-robotics-can-frontier-models-drive-a-real-robot) |
| **[对电脑说一句话，真机械臂能动手吗？](https://x.com/joshgruenstein/status/2132690652102037679)**<br>OpenAI Skydive | Tutor Intelligence 的 Josh Gruenstein 称，通过电脑控制界面**第一次就成功**。作者标注视频未剪辑，未说明底层模型和重复测试次数。 | [Josh Gruenstein](https://x.com/joshgruenstein/status/2132690652102037679) · [产品介绍](https://openai.com/index/meet-skydive/) |
| **[用陌生的控制台装礼盒，错了会改吗？](https://x.com/nikhilabm/status/2132725993974743377)**<br>OpenAI Skydive | 作者称 Skydive 操作机器人装礼盒，途中**发现错误并纠正**。原帖展示了一次操作，未说明底层模型。 | [Nikhil Abraham](https://x.com/nikhilabm/status/2132725993974743377) |
| **[真机做八项桌面任务，96 分要花多久？](https://x.com/ArtificialAnlys/status/2131542968603668871)**<br>GPT-6.3 Astra, GPT-6.2 Astra | AA-Robotics 报告 GPT-6.3 Astra 得 **96 分**，平均每题约 **22 分钟**。6.2 得 79 分。量表允许部分得分。 | [Artificial Analysis](https://x.com/ArtificialAnlys/status/2131542968603668871) · [方法](https://artificialanalysis.ai/articles/aa-robotics/) |
| **[机器狗视角下的办公室](https://www.anthropic.com/research/claude-plays-robotics)**<br>Claude Opus 4.6 | Claude 看着准星修正了机器狗的朝向。另一次它误判垃圾桶的位置，撞上后拖着走了**约两米**，研究人员叫停。 | [Anthropic](https://www.anthropic.com/research/claude-plays-robotics) |
| **[下一辆车要装哪种支架？](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/)**<br>Gemini Robotics ER, Gemini Robotics 2.5 | Google 称，工厂试点拣放汽车零件的成功率为 **96%**，未公布试次。ER 跟踪工序，Robotics 2.5 控制机械臂。按序放支架是其中的示例。 | [Google DeepMind](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/) |
| **[允许走动观察，模型能找到哪里？](https://huanzhimao.com/GeoGuessr-Bench/)**<br>Claude Opus 4.8, Gemini 3.1 Pro | Claude Opus 4.8 在竞赛定位子集平均得 **4,352.4** 分。每题最多操作 40 步，和单张静态图的条件不同。 | [Mao et al.](https://huanzhimao.com/GeoGuessr-Bench/) |
| **[选对了物体，能一直跟住吗？](https://blog.agnify.ai/gpt-6-3-astra-grounded-video-qa/#results)**<br>GPT-6.3 Astra, Gemini 4 Neon, Claude Opus 5.5 | 同一批 **300 题**，Astra、Neon、Opus 选对物体的比例为 97.3%、96.0%、92.7%。检测与跟踪联合得分为 0.6229、0.6216、0.5944，前两者差异落在误差范围内。 | [Agnify](https://blog.agnify.ai/gpt-6-3-astra-grounded-video-qa/#results) |
| **[一桌露在外面的骰子，能圈出多少？](https://playground.roboflow.com/evals/object-detection)**<br>GPT-6.3 Astra, Gemini 4 Neon, Claude Fable 5.2, Claude Opus 5.5 | 这次骰子全都看得见。12 月 14 日 **600 张图**的 high 档检测得分 mAP@50 为 Astra 75.7%、Neon 71.2%、Fable 68.2%、Opus 60.1%。骰子只是其中一张。 | [Roboflow](https://playground.roboflow.com/evals/object-detection) · [骰子演示](https://x.com/skalskip92/status/2132908982918385708) · [方法](https://x.com/skalskip92/status/2132908965663261163) |
| **[把面包放进烤面包机](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/recordings/gpt-6.3-astra/fixed-base-bimanual/toaster-loading/CD-b76e82510bc1.mp4)**<br>GPT-6.3 Astra, Gemini 4 Neon, Claude Fable 5.2, Claude Opus 5.5 | 固定双臂完整完成任务，Astra 是 **4/5**，Neon 是 **2/10**，Fable 和 Opus 都是 0/10。各模型试次不同。 | [Current Robotics](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/recordings/gpt-6.3-astra/fixed-base-bimanual/toaster-loading/CD-b76e82510bc1.mp4) · [Astra 未完成](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/recordings/gpt-6.3-astra/fixed-base-bimanual/toaster-loading/CD-e0992bb1e7b7.mp4) · [逐项对照](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/robots/?models=0,1,2,4#toaster-loading) · [计分清单](https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/1e334f65838229c17a60f77f70b83b1a4345b259/manifest.csv) |

输入、工具和用时各异，单条视频无法给出成功率。每条都附有出处，[片源与许可](VIDEO-CREDITS.md)。

## 离线查询

克隆仓库后用 Python 3.10+ 运行，无需安装其他依赖或提供密钥。

~~~sh
python tools/search.py --model Claude
python tools/search.py --kind mixed --json
python tools/search.py 键盘
~~~

## 自己跑仿真

[RoboShift](https://cyanseek.github.io/RoboShift/zh/) 可在本地给电脑操作助手派送货任务，查看收货相机，核对是否真的送达。仿真结果与上面的 CurrentDojo 真机成绩分开。

## 参与整理

欢迎附上原片链接、模型、输入和结果，尤其是失败样本和独立复测。请勿提交私人资料。[收录规则](CONTRIBUTING.md) · [Atom](https://cyanseek.github.io/awesome-ai-in-the-wild/zh/feed.xml) · [llms.txt](https://cyanseek.github.io/awesome-ai-in-the-wild/llms.txt)
