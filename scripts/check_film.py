"""Read-only Bookfilm MP4/SRT checks. Exit 0 on pass, 1 on mismatch, 2 on invocation/I/O error."""
import argparse
import json
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def run(*args):
    return subprocess.run(args, capture_output=True, text=True, errors="replace", check=True)


def probe(path):
    data = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_chapters",
                          "-of", "json", path).stdout)
    video = [s for s in data["streams"] if s["codec_type"] == "video"]
    audio = [s for s in data["streams"] if s["codec_type"] == "audio"]
    require(len(video) == len(audio) == 1, "需一条视频和一条音轨")
    v, a = video[0], audio[0]
    require((v["width"], v["height"], v["codec_name"], v["pix_fmt"]) ==
            (1920, 1080, "h264", "yuv420p"), "应为 1920×1080 H.264 yuv420p")
    require(Fraction(v["avg_frame_rate"]) == 30, "平均帧率偏离 30")
    require((a["codec_name"], int(a["sample_rate"]), a["channel_layout"]) ==
            ("aac", 48000, "stereo"), "应为 48 kHz 立体声 AAC")
    n = int(v["nb_frames"])
    require(n > 0 and v["start_pts"] == a["start_pts"] == 0, "音视频应从零帧开始")
    for s in (v, a):
        duration = s["duration_ts"] * Fraction(s["time_base"])
        require(abs(duration - Fraction(n, 30)) <= Fraction(1, 1000),
                f'{s["codec_type"]} 时长与帧数相差超过 1 毫秒')
    marks = []
    for i, c in enumerate(data["chapters"], 1):
        bounds = [Fraction(c["time_base"]) * c[k] * 30 for k in ("start", "end")]
        start, end = map(round, bounds)
        title = c.get("tags", {}).get("title", "").strip()
        require(title and all(abs(t - round(t)) <= Fraction(3, 100) for t in bounds)
                and (marks[-1]["end"] if marks else 0) == start < end <= n,
                f"第 {i} 章缺标题、边界不连续或未对准帧")
        marks.append(dict(title=title, start=start, end=end))
    require(not marks or marks[-1]["end"] == n, "末章未覆盖片尾")
    return n, marks, Fraction(v["time_base"])


def frame(t):
    require(re.fullmatch(r"\d{2}:[0-5]\d:[0-5]\d,\d{3}", t), f"无效 SRT 时间 {t}")
    h, m, s, ms = map(int, re.split("[:,]", t))
    return 30 * (3600*h + 60*m + s) + round(Fraction(ms * 30, 1000))


def captions(path, n):
    result = []
    content = path.read_text(encoding="utf-8-sig").strip()
    for i, part in enumerate(re.split(r"\n[ \t]*\n+", content), 1):
        lines = part.splitlines()
        require(len(lines) == 3 and lines[0].strip() == str(i) and lines[2].strip(),
                f"第 {i} 条 SRT 需连续序号、时间码和一行非空口播")
        times = lines[1].split("-->")
        require(len(times) == 2, f"第 {i} 条字幕时间码格式有误")
        start, end = (frame(t.strip()) for t in times)
        require((result[-1][1] if result else 0) <= start < end <= n,
                f"第 {i} 条字幕重叠、越界或不足一帧")
        result.append((start, end))
    return result


def decode(path, n, base):
    # Only count bright pixels in the Bookfilm main caption band. No OCR or speech matching.
    vf = ("crop=1660:64:130:936,lut=y='if(gte(val,211),255,0)',signalstats,"
          "metadata=mode=print:key=lavfi.signalstats.YAVG:file=-")
    media = run("ffmpeg", "-hide_banner", "-nostdin", "-nostats", "-xerror", "-copyts",
                "-threads", "6", "-i", path, "-map", "0:v:0", "-map", "0:a:0",
                "-vf", vf, "-fps_mode", "passthrough", "-af",
                "ashowinfo,ebur128=peak=true:framelog=verbose", "-f", "null", "-")
    rows = re.findall(r"frame:\s*(\d+)\s+pts:\s*(-?\d+)[^\n]*\nlavfi.signalstats.YAVG=([^\n]+)",
                      media.stdout)
    require(len(rows) == n, f"解码或可读时码帧数为 {len(rows)}，应为 {n}")
    bright = []
    for i, (index, pts, value) in enumerate(rows):
        require(int(index) == i and int(pts) * base * 30 == i, f"视频帧 {i} 时间异常")
        bright.append(round(float(value) * 1660 * 64 / 255))
    samples = 0
    for pts, length in re.findall(r"ashowinfo[^\n]*? pts:(-?\d+) [^\n]*?nb_samples:(\d+)",
                                  media.stderr):
        require(int(pts) == samples, f"音频采样点 {samples} 处时码不连续")
        samples += int(length)
    # Final decoded AAC block can include tail padding.
    require(-48 <= samples - n*1600 <= 1024, "音频采样数和视频时长不匹配")
    summary = media.stderr.rsplit("Summary:", 1)[-1]
    loud = re.search(r"\bI:\s+(-?[\d.]+) LUFS", summary)
    peak = re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary)
    require(loud and peak, "音频无声或 FFmpeg 未报告响度及真峰值")
    return bright, float(loud[1]), float(peak[1])


def audio_hash(path):
    return run("ffmpeg", "-v", "error", "-nostdin", "-xerror", "-i", path, "-map", "0:a:0",
               "-c", "copy", "-f", "hash", "-hash", "sha256", "-").stdout.strip()


def check(args, report):
    n, chapters, base = probe(args.film)
    cues = captions(args.srt, n)
    report.update(frames=n, fps=30, chapters=chapters, subtitles=len(cues),
                  subtitle_frames=sum(b-a for a, b in cues))
    if not chapters:
        report["note"] = "成片无章节，如需分章请检查导出设置"
    bright, loud, peak = decode(args.film, n, base)
    report.update(LUFS=loud, dBTP=peak)
    require(-16.3 <= loud <= -15.3, f"成片响度 {loud} LUFS 超出 −15.8 ±0.5")
    require(peak < -0.9, f"真峰值 {peak} dBTP 需低于 −0.9")
    for i, (a, b) in enumerate(cues, 1):
        require(min(bright[a:b]) >= 70, f"第 {i} 条预定字幕区间有帧缺少白色笔画，需回看")
    report["scope"] = "核对预定帧的主字幕区域亮点。未识别文字、逐字听校或判断动作是否流畅。"
    if args.clean:
        require(not args.clean.samefile(args.film), "净版与成片不可为同一个文件")
        n2, marks, base2 = probe(args.clean)
        require((n2, marks) == (n, chapters), "净版帧数或章节与成片不符")
        digest = audio_hash(args.film)
        require(digest == audio_hash(args.clean), "净版 AAC 内容与成片不同")
        decode(args.clean, n2, base2)
        report.update(clean=args.clean.name, same_audio=digest)


def main():
    p = argparse.ArgumentParser(description="检查 Bookfilm 字幕、帧时码、音轨、章节及 A8 混音指标")
    p.add_argument("film", type=Path)
    p.add_argument("srt", type=Path)
    p.add_argument("--clean", type=Path, help="比对无字幕有声版的帧数、章节与 AAC")
    p.add_argument("--json", type=Path, help="写入新报告，拒绝覆盖")
    args = p.parse_args()
    if args.json and (args.json.exists() or args.json.is_symlink()):
        p.error("报告路径已存在，请指定新文件")
    for path in (args.film, args.srt, args.clean):
        if path and not path.is_file():
            p.error(f"找不到文件 {path.name}")
    report = dict(file=args.film.name, ok=False)
    try:
        args.film = args.film.absolute()
        if args.clean:
            args.clean = args.clean.absolute()
        check(args, report)
        report["ok"] = True
    except subprocess.CalledProcessError as err:
        report["error"] = err.stderr[-800:].strip() or "FFmpeg 或 ffprobe 失败"
    except (KeyError, ValueError, ZeroDivisionError) as err:
        report["error"] = f"检查未通过，{err}"
    data = json.dumps(report, ensure_ascii=False, indent=2)
    if args.json:
        with args.json.open("x", encoding="utf-8") as output:
            output.write(data + "\n")
    print(data)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except OSError as exc:
        print(f"工具或文件错误，{exc}", file=sys.stderr)
        sys.exit(2)
