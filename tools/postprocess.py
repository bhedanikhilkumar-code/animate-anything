#!/usr/bin/env python3
"""Post-process any animate-anything MP4 using ffmpeg (zero extra Python deps).

Features:
  - Reframe to 9:16 (1080x1920), 16:9 (1920x1080), 1:1 (1080x1080), 4:5 (1080x1350),
    or any custom WIDTHxHEIGHT via blur background (default), solid pad, or center crop.
  - Mix background music (--audio) with volume control and fade-out.
  - Add a voiceover (--voiceover); automatically ducks background music when both are given.
  - Burn in SRT captions (--srt).

Requires ffmpeg on PATH or `imageio-ffmpeg` installed (via `python3 install.py --setup-deps`).
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

RATIO_PRESETS: dict[str, tuple[int, int]] = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
}


def find_ffmpeg() -> str | None:
    path = shutil.which("ffmpeg")
    if path:
        return path
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def probe_duration(ffmpeg: str, media_path: Path) -> float | None:
    """Parse duration in seconds from `ffmpeg -i` stderr (avoids needing ffprobe)."""
    proc = subprocess.run(
        [ffmpeg, "-i", str(media_path)],
        capture_output=True,
        text=True,
    )
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr or "")
    if not match:
        return None
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def parse_size(ratio: str | None, size: str | None) -> tuple[int, int] | None:
    if size:
        m = re.fullmatch(r"(\d+)x(\d+)", size.strip().lower())
        if not m:
            raise SystemExit(f"Invalid --size '{size}'. Expected WIDTHxHEIGHT (e.g. 1920x1080).")
        w, h = int(m.group(1)), int(m.group(2))
        if w < 16 or h < 16 or w % 2 or h % 2:
            raise SystemExit("Width and height must be even integers >= 16.")
        return w, h
    if ratio:
        return RATIO_PRESETS[ratio]
    return None


def escape_srt_path(srt_path: Path) -> str:
    """Escape a file path for ffmpeg's subtitles filter (cross-platform)."""
    p = srt_path.resolve().as_posix()
    p = p.replace(":", r"\:").replace("'", r"\'").replace(",", r"\,")
    return p


def build_command(args: argparse.Namespace, ffmpeg: str) -> list[str]:
    inp = Path(args.input).resolve()
    out = Path(args.out).resolve()
    if not inp.is_file():
        raise SystemExit(f"Input video not found: {inp}")

    target_size = parse_size(args.ratio, args.size)
    duration = probe_duration(ffmpeg, inp)

    cmd: list[str] = [ffmpeg, "-y", "-i", str(inp)]
    audio_idx: int | None = None
    vo_idx: int | None = None
    next_idx = 1

    if args.audio:
        ap = Path(args.audio).resolve()
        if not ap.is_file():
            raise SystemExit(f"Audio file not found: {ap}")
        cmd.extend(["-stream_loop", "-1", "-i", str(ap)])
        audio_idx = next_idx
        next_idx += 1

    if args.voiceover:
        vp = Path(args.voiceover).resolve()
        if not vp.is_file():
            raise SystemExit(f"Voiceover file not found: {vp}")
        cmd.extend(["-i", str(vp)])
        vo_idx = next_idx
        next_idx += 1

    filters: list[str] = []
    video_label = "[0:v]"

    if target_size:
        w, h = target_size
        if args.fit == "blur":
            filters.append(
                f"{video_label}split=2[bg][fg];"
                f"[bg]scale={w}:{h}:force_original_aspect_ratio=increase,"
                f"crop={w}:{h},setsar=1,boxblur=25:5[bgb];"
                f"[fg]scale={w}:{h}:force_original_aspect_ratio=decrease,setsar=1[fgs];"
                f"[bgb][fgs]overlay=(W-w)/2:(H-h)/2,setsar=1[v_sized]"
            )
            video_label = "[v_sized]"
        elif args.fit == "pad":
            bg = args.bg_color.lstrip("#")
            if not re.fullmatch(r"[0-9a-fA-F]{6}", bg):
                raise SystemExit(f"Invalid --bg-color '{args.bg_color}'. Use hex like #111111.")
            filters.append(
                f"{video_label}scale={w}:{h}:force_original_aspect_ratio=decrease,"
                f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x{bg},setsar=1[v_sized]"
            )
            video_label = "[v_sized]"
        elif args.fit == "crop":
            filters.append(
                f"{video_label}scale={w}:{h}:force_original_aspect_ratio=increase,"
                f"crop={w}:{h},setsar=1[v_sized]"
            )
            video_label = "[v_sized]"

    if args.srt:
        sp = Path(args.srt).resolve()
        if not sp.is_file():
            raise SystemExit(f"SRT file not found: {sp}")
        esc = escape_srt_path(sp)
        style = (
            "FontName=Inter,FontSize=15,PrimaryColour=&H00FFFFFF,"
            "OutlineColour=&H00000000,BorderStyle=1,Outline=1.5,Alignment=2,MarginV=24"
        )
        filters.append(f"{video_label}subtitles='{esc}':force_style='{style}'[v_sub]")
        video_label = "[v_sub]"

    audio_label: str | None = None
    if audio_idx is not None and vo_idx is not None:
        bgm_vol = max(0.0, min(args.volume, 0.35))
        fade = ""
        if duration and args.fade_out > 0 and duration > args.fade_out:
            start = max(0.0, duration - args.fade_out)
            fade = f",afade=t=out:st={start:.2f}:d={args.fade_out:.2f}"
        filters.append(f"[{audio_idx}:a]volume={bgm_vol:.3f}{fade}[bgm]")
        filters.append(f"[{vo_idx}:a]volume=1.0[vo]")
        filters.append("[bgm][vo]amix=inputs=2:duration=first:dropout_transition=2[a_out]")
        audio_label = "[a_out]"
    elif audio_idx is not None:
        fade = ""
        if duration and args.fade_out > 0 and duration > args.fade_out:
            start = max(0.0, duration - args.fade_out)
            fade = f",afade=t=out:st={start:.2f}:d={args.fade_out:.2f}"
        filters.append(f"[{audio_idx}:a]volume={args.volume:.3f}{fade}[a_out]")
        audio_label = "[a_out]"
    elif vo_idx is not None:
        filters.append(f"[{vo_idx}:a]volume=1.0[a_out]")
        audio_label = "[a_out]"

    if filters:
        cmd.extend(["-filter_complex", ";".join(filters)])
        cmd.extend(["-map", video_label])
        if audio_label:
            cmd.extend(["-map", audio_label])
        else:
            cmd.extend(["-map", "0:a?"])
    else:
        cmd.extend(["-map", "0:v", "-map", "0:a?"])

    cmd.extend(
        [
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "20",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
        ]
    )
    if audio_label:
        cmd.extend(["-c:a", "aac", "-b:a", "192k", "-shortest"])
    else:
        cmd.extend(["-c:a", "copy"])

    if duration:
        cmd.extend(["-t", f"{duration:.3f}"])
    cmd.append(str(out))
    return cmd


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Reframe aspect ratio, mix music/voiceover, and burn SRT captions into any MP4."
    )
    parser.add_argument("input", nargs="?", help="Input MP4 file")
    parser.add_argument("--out", help="Output MP4 file")
    parser.add_argument(
        "--ratio",
        choices=list(RATIO_PRESETS.keys()),
        help="Target aspect ratio preset: 9:16, 16:9, 1:1, or 4:5",
    )
    parser.add_argument("--size", help="Custom target WIDTHxHEIGHT (overrides --ratio)")
    parser.add_argument(
        "--fit",
        choices=["blur", "pad", "crop"],
        default="blur",
        help="How to fit the video when reframing (default: blur)",
    )
    parser.add_argument(
        "--bg-color",
        default="#111111",
        help="Background hex color when using --fit pad (default: #111111)",
    )
    parser.add_argument("--audio", help="Background music audio file (MP3/WAV/M4A)")
    parser.add_argument(
        "--volume",
        type=float,
        default=0.35,
        help="Background music volume 0.0-1.0 (default: 0.35; auto-capped with --voiceover)",
    )
    parser.add_argument(
        "--fade-out",
        type=float,
        default=0.8,
        help="Fade-out seconds at end of background music (default: 0.8)",
    )
    parser.add_argument("--voiceover", help="Voiceover audio file (MP3/WAV/M4A)")
    parser.add_argument("--srt", help="SRT captions file to burn into the video")
    parser.add_argument("--dry-run", action="store_true", help="Print ffmpeg command without running")
    parser.add_argument("--check", action="store_true", help="Check if ffmpeg is available")
    args = parser.parse_args()

    ffmpeg = find_ffmpeg()
    if args.check:
        print(json.dumps({"ffmpeg": ffmpeg, "ready": bool(ffmpeg)}, indent=2))
        return 0 if ffmpeg else 1

    if not args.input or not args.out:
        parser.error("Provide both input MP4 and --out path (or use --check).")
    if not ffmpeg:
        raise SystemExit(
            "ffmpeg not found. Run `python3 install.py --setup-deps` or install ffmpeg first."
        )

    cmd = build_command(args, ffmpeg)
    if args.dry_run:
        print(" ".join(cmd))
        return 0

    Path(args.out).resolve().parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(cmd)
    if proc.returncode == 0:
        print(f"Saved: {Path(args.out).resolve()}")
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
