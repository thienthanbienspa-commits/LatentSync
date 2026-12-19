#!/usr/bin/env python3
"""Prepare a single MP4 (or upstream paired demo) for LatentSync 1.6."""
import argparse
import json
import math
import subprocess
from pathlib import Path


def run(*cmd):
    subprocess.run([str(x) for x in cmd], check=True)


def probe(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        check=True, capture_output=True, text=True,
    )
    return json.loads(result.stdout)


def stream(meta, kind):
    return next((s for s in meta["streams"] if s.get("codec_type") == kind), None)


def duration(meta, kind):
    s = stream(meta, kind)
    if s is None:
        raise ValueError(f"Missing {kind} stream")
    for value in (s.get("duration"), meta.get("format", {}).get("duration")):
        try:
            length = float(value)
            if math.isfinite(length) and length > 0:
                return length
        except (ValueError, TypeError):
            pass
    raise ValueError(f"Cannot determine {kind} duration")


def prepare(video, audio, output_dir, max_seconds):
    if not 1 <= max_seconds <= 30:
        raise ValueError("max-seconds must be 1–30 for this initial workflow")
    audio = audio or video
    vm, am = probe(video), probe(audio)
    seconds = min(duration(vm, "video"), duration(am, "audio"), max_seconds)
    if seconds < 1:
        raise ValueError("Expected at least one second of video and audio")
    output_dir.mkdir(parents=True, exist_ok=True)
    video_out, audio_out = output_dir / "video.mp4", output_dir / "audio.wav"
    base = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y"]
    run(*base, "-i", video, "-t", f"{seconds:.3f}", "-map", "0:v:0", "-an",
        "-vf", "fps=25,scale=trunc(iw/2)*2:trunc(ih/2)*2",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", video_out)
    run(*base, "-i", audio, "-t", f"{seconds:.3f}", "-map", "0:a:0", "-vn",
        "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", audio_out)
    v, a = probe(video_out), probe(audio_out)
    vs, aus = stream(v, "video"), stream(a, "audio")
    assert vs["r_frame_rate"] == "25/1"
    assert aus["sample_rate"] == "16000" and aus["channels"] == 1
    report = {
        "prepared_seconds": round(seconds, 3),
        "video_fps": 25, "audio_sample_rate_hz": 16000,
        "video_size": [vs["width"], vs["height"]],
        "note": "Preparation only; no AI inference performed yet."
    }
    (output_dir / "prepare-report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


def verify(path):
    m = probe(path)
    v, a = duration(m, "video"), duration(m, "audio")
    delta = abs(v - a)
    if delta > 0.25:
        raise ValueError(f"Output audio/video duration mismatch: {delta:.3f} seconds")
    print(json.dumps({"video_seconds": round(v, 3), "audio_seconds": round(a, 3),
                      "duration_delta_seconds": round(delta, 3),
                      "note": "Container/stream check only, not a lip-sync quality score."}, indent=2))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--verify", type=Path)
    p.add_argument("--video", type=Path)
    p.add_argument("--audio", type=Path)
    p.add_argument("--out", type=Path, default=Path("work/input"))
    p.add_argument("--max-seconds", type=int, default=15)
    args = p.parse_args()
    if args.verify:
        verify(args.verify)
    elif args.video:
        prepare(args.video, args.audio, args.out, args.max_seconds)
    else:
        p.error("--video or --verify is required")


if __name__ == "__main__":
    main()
