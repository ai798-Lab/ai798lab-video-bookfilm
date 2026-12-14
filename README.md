<p align="center"><a href="assets/sample.mp4"><img width="100%" src="docs/brand/cover.jpg" alt="AI 讲书 · 10 分钟看懂一本书，封面概念图，列车穿过书页折成的群山，胶片在上方展开，点击打开 47 秒样片"></a></p>

<h1 align="center">AI 讲书 · 10 分钟看懂一本书</h1>

<p align="center">用 AI 提炼一本书的核心观点，做成约 10 分钟的 3D 讲解短片。</p>

<p align="center">
  <a href="INSTALL.md"><img src="https://img.shields.io/badge/Skill-Codex-12645c" alt="Codex Skill"></a>
  <a href="references/visual.md"><img src="https://img.shields.io/badge/3D-Blender-e9ae3b" alt="Blender 场景"></a>
  <a href="references/finish.md"><img src="https://img.shields.io/badge/Master-1080p30-293e44" alt="目标母版 1080p 30 帧"></a>
</p>

<p align="center"><b>简体中文</b> · <a href="README.en.md">English</a>　｜　<a href="assets/sample.mp4">看 47 秒样片</a>　·　<a href="INSTALL.md">安装</a>　·　<a href="references/example.md">看一页分镜</a>　·　<a href="SKILL.md">制作流程</a></p>

**开源免费**　[下载安装包](https://github.com/ai798-Lab/ai798lab-video-bookfilm/releases/latest) · [在 ai798 Lab 登录下载](https://ai798lab.com/skills/video-bookfilm-261213) · [MIT 许可范围](NOTICE.md)

## 给它一本书

把有权使用的书稿或 PDF 交给助手，告诉它你想讲给谁听。它会先找出全书在回答的一个问题，挑出三个左右有原文依据的观点，再用「日光书桌」上的小实验演给观众看。10 分钟指目标片长。建模、配音和渲染另需时间。

> 用 $ai798lab-video-bookfilm 把这本书做成约 10 分钟的 3D 讲书视频，讲给没读过它的人。先给我一页主线，列出最重要的观点、原文位置和容易误解的地方，再试做其中一镜。

[查看 10 分钟的时间分配](references/story.md) · [安装和准备环境](INSTALL.md)

## 先试一段

点开样片第 11 秒。先听煤块落进车斗，再看轨道什么时候开始抬。要讲清楚同一车煤怎么就更值钱了，最要紧的是让观众看清最后一块煤已经停稳。这里有[这一镜的分镜和声音表](references/example.md)。

换成自己的书时，附上一段有权使用的原文，按[安装指南](INSTALL.md)装好后，把这句话交给助手。

> 用 $ai798lab-video-bookfilm 从这段里挑一个最值得讲的问题，写成半分钟中文口播。每句话配一个看得懂的动作，写清焦点移向哪里、什么时候听见声音。标出原文依据。先只做稿子和分镜。

看完初稿，再挑最难拍的一镜试做。录音落定后再排动作和字幕。要做长片，先按论点估时间，决定在哪一句分集。

## 在样片里看什么

[打开带旁白、配乐和字幕的 MP4](assets/sample.mp4) · 约 47 秒 · 960 × 540 预览。网页若未提供播放器，可下载后播放。

| 00:10 · 高低差 | 00:17 · 碰撞 |
| --- | --- |
| [![一低一高两座房子，焦点落在台阶上方](docs/frames/10.25.jpg)](docs/frames/10.25.jpg) | [![煤块落进轨道上的红色小车](docs/frames/17.0.jpg)](docs/frames/17.0.jpg) |
| 让两座房子同框，观众有了比较的尺度。 | 留意煤块落下、落稳、车体移动的先后。 |
| **00:25 · 传动** | **00:44 · 揭晓** |
| [![青色与黄铜齿轮咬合](docs/frames/25.0.jpg)](docs/frames/25.0.jpg) | [![书页上的三扇窗同时露出不同场景](docs/frames/44.7.jpg)](docs/frames/44.7.jpg) |
| 镜头贴近齿轮，顺着啮合的方向看指针。 | 镜头拉开，前面分开讲的情境回到一张桌上。 |

## 拿到什么

| 环节 | 可以直接用的内容 | 这本书还要做什么 |
| --- | --- | --- |
| [拆书与讲述](references/story.md) | 论点卡、口播表、时长评估 | 对照原书，分清作者意见和自己的例子，录一遍听 |
| [三维镜头](references/visual.md) | [空白书桌底模](assets/daylight.blend)、[试渲图](assets/daylight-preview.png)、视听表 | 建本书的装置，调摄影机、焦点和动作，实际渲染 |
| [声音设计](references/sound.md) | 乐章表、声响表、三轨混音 | 录旁白，按主题写音乐，给接触动作配声 |
| [字幕与验收](references/finish.md) | 未来荧黑两档字重、压字幕和核对音画的工具 | 按气口切单行字幕，回看转场，听小音量下的字头 |

## 从第一张桌子开始

起稿可以直接开始。初始化工程需 Python。在本技能目录执行下面一行，会新建独立工程，遇同名目录会停下。

```sh
python3 scripts/new_book.py "../第一本书" "我的第一本书" --studio
```

完整本地流程需要 Blender、FFmpeg、ffprobe、Cairo 和 [Python 依赖](requirements.txt)。详见[安装与试用](INSTALL.md)。样片展示成片效果。随包提供空白桌面，示例内的房屋、矿车和钟表需按新书重做。没有附带配音服务、模型账号或付费额度。

<details>
<summary>换了口播，哪些地方需要跟着改？</summary>

先用实录重新定位关键词，再检查动作的接触帧、镜头焦点、物件印字、乐句、拟音和字幕。保留旧版。只改字幕时核对导出前后的音轨摘要，避免无意重压声音。

</details>

## 使用与反馈

代码、流程和空白书桌按 [MIT](LICENSE) 开源，允许修改和商用。样片、品牌和字体见[素材说明](NOTICE.md)。样片使用合成声音。只处理有权使用的书稿、配音和素材。请勿在问题反馈中上传原书、账号、授权信息或私人项目。参阅[反馈与协作](CONTRIBUTING.md)和[私下报告问题](SECURITY.md)。
