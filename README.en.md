<p align="center"><a href="assets/sample.mp4"><img width="100%" src="docs/brand/cover.jpg" alt="Cover illustration. A train crosses a landscape made of folded pages under a ribbon of film. Open the sample."></a></p>

<h1 align="center">AI Book Films · A Book in 10 Minutes</h1>

<p align="center">Turn a book into a ten-minute 3D explainer in Mandarin. A miniature sunlit desk makes abstract ideas visible.</p>

<p align="center">
  <a href="INSTALL.md"><img src="https://img.shields.io/badge/Skill-Codex-12645c" alt="Codex Skill"></a>
  <a href="references/visual.md"><img src="https://img.shields.io/badge/3D-Blender-e9ae3b" alt="Blender scene"></a>
  <a href="references/finish.md"><img src="https://img.shields.io/badge/Master-1080p30-293e44" alt="Target master 1080p30"></a>
</p>

<p align="center"><a href="README.md">简体中文</a> · <b>English</b>　｜　<a href="assets/sample.mp4">47-second film</a> · <a href="INSTALL.md">Install</a> · <a href="references/example.md">Storyboard</a> · <a href="SKILL.md">Workflow</a></p>

## Give it a book

Attach a book you have permission to use. Ask for one central question, about three main ideas with references and a counterexample, then try the hardest shot. The default target is about ten minutes of finished video. Recording, building scenes and rendering take additional time. The short film here demonstrates the Daylight Desk visual style.

## Start with one question

When dough sticks to your fingers, do you reach for more flour? In the [fictional exercise](references/example.md), one ball of dough gets more flour while the other rests under a bowl. The next time a finger lifts, you can see what changed.

[Install the complete folder](INSTALL.md), open a fresh session, and attach a short passage you have permission to use. Try this prompt.

> Use $ai798lab-video-bookfilm to turn one question from this passage into 30 seconds of conversational Mandarin. For each line, describe the movement, the shift of focus and the sound cue. Point me to the source. Stop at the script and storyboard.

Record a reading before timing the shots. Produce a short test of the hardest movement with sound before building a long sequence. The production guide and templates are in Chinese.

## Watch the mechanics

[Open the narrated MP4](assets/sample.mp4) · 47 seconds · 960 × 540 preview. Download the file if your viewer cannot play it in place.

| 00:10 · Height | 00:17 · Impact |
| --- | --- |
| [![Two houses separated by page steps](docs/frames/10.25.jpg)](docs/frames/10.25.jpg) | [![Coal falling into a cart](docs/frames/17.0.jpg)](docs/frames/17.0.jpg) |
| Keep both houses in view to establish scale. | Listen for the coal to settle before the track moves. |
| **00:25 · Movement** | **00:44 · Reveal** |
| [![Interlocking brass and teal gears](docs/frames/25.0.jpg)](docs/frames/25.0.jpg) | [![Three windows on an open book](docs/frames/44.7.jpg)](docs/frames/44.7.jpg) |
| Follow the gears toward the hand. | Pull back to compare the three settings. |

## Set up your own book

Writing needs no rendering software. From this folder, use Python to start a new project. Existing destinations are protected.

```sh
python3 scripts/new_book.py "../first-film" "Making Bread" --studio
```

- [Story](references/story.md) connects claims to pages, separates interpretation from quotation and budgets the running time.
- [Camera](references/visual.md) describes the [editable starter scene](assets/daylight.blend) and its [test render](assets/daylight-preview.png). Model and animate objects for your book. The finished sample sets are not included.
- [Sound](references/sound.md) covers cue sheets and a three-track mixer. Supply authorized narration, compose your own score and create the effects.
- [Delivery](references/finish.md) covers single-line Chinese captions, two bundled font weights, timing and audio checks. Watch the action and listen to the mix before sharing.

Full production uses Blender, FFmpeg, ffprobe, Cairo and [Python packages](requirements.txt). See the [setup guide](INSTALL.md). The sample has synthetic narration. No voice account, subscription or rendering service is included.

## Access and feedback

An ai798 Lab member resource. Read the [terms](LICENSE) and [font license](assets/fonts/OFL.txt). Keep manuscripts, personal audio and account details out of Issues. See [contributing](CONTRIBUTING.md) and [private reporting](SECURITY.md).
