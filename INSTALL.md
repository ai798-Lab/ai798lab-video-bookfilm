# 安装与第一次试用 · Setup

## 先看一段

[播放或下载 47 秒样片](assets/sample.mp4)。这个包给有文件操作能力的 AI 助手使用。可以先只做口播和分镜。做完整动画时需能运行本地工具，并留出建模与渲染时间。

1. 收到完整文件夹后，确认 `SKILL.md`、`assets`、`scripts` 和 `references` 在同一层，避免重复套一层目录。在 [GitHub Releases](https://github.com/ai798-Lab/ai798lab-video-bookfilm/releases/latest) 选择 ai798lab-video-bookfilm-1.1.0.zip，或在 [ai798 Lab](https://ai798lab.com/skills/video-bookfilm-261213) 注册登录后免费下载同一份安装包。若下载的是源码包，解压后将外层文件夹改名为 ai798lab-video-bookfilm。
2. Codex 用户把整个 `ai798lab-video-bookfilm` 文件夹放进个人的 `~/.codex/skills/`。自定义了 CODEX_HOME 时，使用其下的 `skills` 目录。其他支持 SKILL.md 的助手按对应应用的个人技能目录安装。保留已有版本的备份，别把新旧文件混在一起。
3. 新开对话，附上有权使用的一小段文字。可以先说「用 $ai798lab-video-bookfilm 把这段内容写成 30 秒讲书脚本，列出每句对应的动作、焦点和声响。先不联网，不配音。」
4. 检查答案能否回到原文，装置的动作能否解释这个问题。再说「用空白书桌底模建工程，先做一镜有声样片」。配音可用本人录音或已授权的服务。

## 需要渲染时

写稿只需助手，初始化工程只需 Python。下列命令在技能目录运行，使用独立 Python 环境。完整流程在 Apple 芯片 Mac 验证，使用 Python 3.13、Blender 5.1.2、FFmpeg 与 ffprobe、Cairo。其他平台尚未完整验证。先检查本机是否已有这些工具，不要自动清除软件或更改账号。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/new_book.py "../我的讲书样片" "我的第一本书" --studio
```

若缺少 FFmpeg 或 Cairo，可在已安装 Homebrew 的 Mac 上使用 `brew install ffmpeg cairo`。Blender 是单独安装的三维软件。Python 包不能替代这几项。桌面渲染需要在 Blender 里打开新工程副本，加载本书的印字并创建场景。需要改字时请先改图再重渲对应镜头。旁白、音乐和拟音准备好以后再混音。

- 用 [三维说明](references/visual.md) 定位两页纸和摄影机。渲染前先试一帧，检查缺图和场景比例。
- 用 [混音说明](references/sound.md) 对齐三条 48 kHz 音轨。工具不克隆声音，也不代替配音、作曲与动效制作。
- 用 [出片说明](references/finish.md) 导出成片。如果脚本找不到字体，检查 assets/fonts 内两份 OTF 是否完整。遇到重名请使用新的输出目录。
- 样片的旁白为 AI 合成声音，仅供观看。包内没有原书 PDF、配音账号、专属声音模型或样片全套场景。请确保对准备发布的原文、素材、声音和音乐有相应权限。

## English quick start

Download the installable ZIP from [Releases](https://github.com/ai798-Lab/ai798lab-video-bookfilm/releases/latest) and extract it. Keep the whole folder together. For Codex, place `ai798lab-video-bookfilm` under `~/.codex/skills/` or the skills directory of your custom CODEX_HOME. Start a new session and attach a short excerpt you can use. Try “Use $ai798lab-video-bookfilm to draft a 30-second Chinese voiceover with one camera move and one sound cue per beat. Stay offline.”

Writing needs no rendering tools. To create the project, follow the example above from this folder. The full workflow was tested on Apple silicon with Python 3.13, Blender 5.1.2, Cairo, FFmpeg and ffprobe. Use a virtual environment. You provide or authorize the narration, design and animate your own scene, and create the score and effects. The sample uses a synthetic voice for demonstration. The included fonts are read locally. See [delivery](references/finish.md) for the command sequence. The detailed production notes and output templates are in Chinese.
