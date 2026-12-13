"""Mix three frame-aligned WAVs on the local machine. No score or foley is generated."""
import argparse
import json
import math
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

RATE = 48000
FPS = 30
SPF = RATE // FPS
TARGET = -15.8
FF = ["ffmpeg", "-nostdin", "-hide_banner", "-nostats"]


def require(test, message):
    if not test:
        raise ValueError(message)


def audio_pipe(x, flags):
    cmd = FF + ["-f", "f32le", "-ar", str(RATE), "-ac", str(x.shape[1]), "-i", "pipe:0"]
    return subprocess.run(cmd + flags, input=memoryview(np.ascontiguousarray(x, dtype="<f4")).cast("B"),
                          capture_output=True, check=True)


def measure(x):
    flags = ["-af", "ebur128=peak=true", "-f", "null", "-"]
    result = audio_pipe(x, flags) if isinstance(x, np.ndarray) else subprocess.run(
        FF + ["-i", str(x)] + flags, capture_output=True, check=True)
    report = result.stderr.decode(errors="replace").rsplit("Summary:", 1)[-1]
    levels = {}
    for name, key in (("LUFS", "I"), ("LRA", "LRA"), ("dBTP", "Peak")):
        match = re.search(r"\b" + key + r":\s+([-0-9.]+)", report)
        require(match, "无法读取响度或峰值，请检查音源和 FFmpeg 的 ebur128 滤镜")
        levels[name] = float(match.group(1))
    return levels


def limit(x, ceiling, attack, release, gain=0.0):
    chain = (f"volume={gain:.5f}dB,alimiter=limit={ceiling:.7f}:level=0:"
             f"attack={attack}:release={release}:latency=1")
    result = audio_pipe(x, ["-v", "error", "-af", chain, "-f", "f32le", "pipe:1"])
    # latency=1 aligns the limited output to the original contacts.
    return np.frombuffer(result.stdout, "<f4").reshape(x.shape)


def read_inputs(paths):
    tracks = []
    for path, channels, role in zip(paths, (1, 2, 2), ("人声", "原曲", "拟音")):
        require(path.is_file(), f"{role}输入不存在")
        info = sf.info(path)
        require(info.format in {"WAV", "WAVEX", "RF64"} and info.samplerate == RATE
                and info.channels == channels, f"{role}须为 48 kHz、{channels} 声道 WAV")
        require(info.frames >= RATE * 0.4 and info.frames % SPF == 0,
                f"{role}须至少 0.4 秒，且每声道采样数须为 {SPF} 的整数倍")
        require(not tracks or info.frames == len(tracks[0]), "三条音轨须等长，请先按成片帧数对齐")
        y, _ = sf.read(path, dtype="float32", always_2d=True)
        require(len(y) == info.frames and np.isfinite(y).all(), f"{role}音频不完整或含无效数值")
        peak = np.max(np.abs(y))
        require(0 < peak <= 1, f"{role}纯静音或超过满幅，请先检查输入")
        tracks.append(y)
    return tracks


def envelope(voice):
    # 10 ms energy, 80 ms history, 130 ms look-ahead. Smooth across syllables.
    windows = voice[:len(voice) // 480 * 480].reshape(-1, 480)
    db = 10 * np.log10(np.mean(windows ** 2, axis=1) + 1e-10)
    active = np.clip((db + 46) / 21, 0, 1)
    held = np.lib.stride_tricks.sliding_window_view(np.pad(active, (8, 13)), 22).max(-1)
    kernel = np.hanning(31)
    return np.convolve(held, kernel / kernel.sum(), mode="same")


def automate(voice, music, foley, events):
    speech = envelope(voice)
    curves = {"music": 3.36 + .47 - 3.61 * speech, "foley": 1.88 - 1.91 * speech}
    seconds = np.arange(len(speech)) / 100
    require(isinstance(events, list), "自动化文件须为事件数组")
    for i, e in enumerate(events, 1):
        bad = f"请检查自动化事件 {i} 的轨道、起止秒、分贝与淡入淡出时长"
        require(isinstance(e, dict) and set(e) <= {"track", "start", "end", "db", "in", "out"}
                and {"start", "end", "db"} <= set(e) and e.get("track") in ("music", "foley"), bad)
        start, end, db, up, down = e["start"], e["end"], e["db"], e.get("in", .25), e.get("out", .3)
        require(all(type(v) in (float, int) and math.isfinite(v) for v in (start, end, db, up, down))
                and 0 <= start < end <= len(voice) / RATE and up > 0 and down > 0, bad)
        curves[e["track"]] += np.interp(seconds, [start-up, start, end, end+down], [0, db, db, 0])
    for label, track in (("music", music), ("foley", foley)):
        grid = np.arange(len(speech)) * 480 + 240
        require(np.abs(curves[label]).max() <= 100, "音量自动化叠加超过 100 dB，请检查事件")
        for start in range(0, len(track), RATE * 5):
            end = min(start + RATE * 5, len(track))
            gain = np.interp(np.arange(start, end), grid, curves[label])
            track[start:end] *= (10 ** (gain / 20)).astype("f")[:, None]


def render(args):
    out = args.dest
    require(not (out.exists() or out.is_symlink()), "输出目录已存在，请使用新的目录名")
    require(shutil.which("ffmpeg"), "需要本地 FFmpeg")
    events = json.loads(args.automation.read_text(encoding="utf-8-sig")) if args.automation else []
    voice, music, foley = read_inputs([args.voice, args.original, args.foley])
    automate(voice, music, foley, events)
    foley = limit(foley, .67, 2, 65)
    combined = music + foley
    require(max(np.abs(music).max(), np.abs(combined).max()) < 1,
            "配乐或合轨将削波，请降低原曲或音效输入，或调整音量事件")
    raw = voice * .70710678 + combined
    correction = TARGET - measure(raw)["LUFS"]
    ceiling = .783
    for _ in range(4):
        master = limit(raw, ceiling, 4, 75, correction)
        levels = measure(master)
        delta = TARGET - levels["LUFS"]
        if abs(delta) <= .4 and levels["dBTP"] < -.9:
            break
        if levels["dBTP"] >= -.9:
            ceiling *= 10 ** ((-2 - levels["dBTP"]) / 20)
        correction += delta
    else:
        raise ValueError("总响度与真峰值无法兼顾，请检查输入动态范围")

    out.mkdir(parents=True, exist_ok=False)
    report = {"rate": RATE, "fps": FPS, "frames": len(voice) // SPF, "samples": len(voice),
              "duration_seconds": len(voice) / RATE, "master_gain_db": round(correction, 3),
              "limiter_ceiling": ceiling, "automation": events, "files": {}}
    for name, track in [("纯人声", voice), ("配乐", music), ("动作音效", foley),
                        ("配乐和音效", combined), ("完整混音", master)]:
        path = out / (name + ".wav")
        sf.write(path, track, RATE, subtype="PCM_24")
        meta = sf.info(path)
        require((meta.frames, meta.channels, meta.samplerate, meta.subtype) ==
                (len(voice), track.shape[1], RATE, "PCM_24"), f"{name}导出规格有误")
        report["files"][path.name] = measure(path)
    final = report["files"]["完整混音.wav"]
    require(abs(final["LUFS"] - TARGET) < .5 and final["dBTP"] < -.9, "回读混音未达标")
    data = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
    (out / "混音核验.json").write_text(data + "\n", encoding="utf-8")
    print(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="按口播让位和响度标准混音，输入须对齐 30 fps 时间轴")
    for arg in ("voice", "original", "foley", "dest"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("--automation", type=Path, help="可选 JSON 事件数组，详见 references/sound.md")
    try:
        render(parser.parse_args())
    except subprocess.CalledProcessError as exc:
        parser.error(exc.stderr.decode(errors="replace")[-800:])
    except (OSError, RuntimeError, ValueError, OverflowError) as exc:
        parser.error(str(exc))
