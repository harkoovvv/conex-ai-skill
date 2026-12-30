#!/usr/bin/env python3
"""Cut the silences out of a recording and hand it over as an editable CapCut project.

  python silence_cut.py <video> [--name "Project name"] [--margin 0.2sec] [--threshold 0.04]
                        [--clips] [--no-capcut] [--drafts-root DIR] [--plan FILE]

What it does
  1. auto-editor listens to the audio and lists the loud parts (nothing is rendered).
  2. A new CapCut project is written with the ORIGINAL file on the timeline, already split:
     one clip per kept part. Every clip keeps its full handles, so in CapCut you can drag a
     clip edge back out to recover a word, delete a clip, or reorder.
  3. --clips also writes each kept part as its own file (for CapCut on a phone).

The source video is never changed or moved. CapCut links to it where it is, so keep it there.
"""
import argparse
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capcut  # noqa: E402
from capcut import die, need, probe  # noqa: E402

CUT_SPEED = 99999.0  # auto-editor's marker for "remove this chunk"


def analyse(video, margin, threshold, plan_path):
    """Run auto-editor in list-only mode. Returns kept ranges as (start_us, end_us)."""
    cmd = ["auto-editor", str(video), "--edit", f"audio:threshold={threshold}", "--margin", margin,
           "--export", "v1", "-o", str(plan_path), "--no-open"]
    run = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if run.returncode != 0 or not plan_path.exists():
        die("auto-editor failed:\n" + (run.stderr or run.stdout).strip())
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    tb = Fraction(plan["timebase"])

    def us(frame):
        return int(Fraction(frame) / tb * 1_000_000)

    return [(us(a), us(b)) for a, b, speed in plan["chunks"] if speed != CUT_SPEED and b > a]


def write_clips(video, margin, threshold, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = ["auto-editor", str(video), "--edit", f"audio:threshold={threshold}", "--margin", margin,
           "--export", "clip-sequence", "-o", str(out_dir / (video.stem + video.suffix)), "--no-open"]
    run = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if run.returncode != 0:
        die("auto-editor clip export failed:\n" + (run.stderr or run.stdout).strip())
    return sorted(p for p in out_dir.iterdir() if p.is_file())


def main():
    ap = argparse.ArgumentParser(description="Cut silences and make an editable CapCut project.")
    ap.add_argument("video")
    ap.add_argument("--name", help="CapCut project name (default: '<file> - silence cut')")
    ap.add_argument("--margin", default="0.2sec", help="air kept around speech (default 0.2sec)")
    ap.add_argument("--threshold", default="0.04", help="loudness that counts as speech, 0-1 (default 0.04)")
    ap.add_argument("--clips", action="store_true", help="also write each kept part as its own file")
    ap.add_argument("--no-capcut", action="store_true", help="skip the CapCut project")
    ap.add_argument("--drafts-root", help="CapCut projects folder, if not the default")
    ap.add_argument("--plan", help="where to save the cut list JSON (default: next to the video)")
    a = ap.parse_args()

    need("auto-editor", "Install it with: pip install auto-editor")
    need("ffprobe", "Install ffmpeg.")
    video = Path(a.video).resolve()
    if not video.is_file():
        die(f"file not found: {video}")
    meta = probe(video)
    if not meta["has_video"]:
        die("no video stream found (audio-only files are not supported yet)")
    if not meta["has_audio"]:
        die("the file has no audio, so there is nothing to measure")

    plan = Path(a.plan).resolve() if a.plan else video.with_name(video.stem + ".cuts.json")
    kept = analyse(video, a.margin, a.threshold, plan)
    kept_us = sum(e - s for s, e in kept)
    report = {
        "source": str(video), "clips": len(kept),
        "original_sec": round(meta["duration_us"] / 1e6, 2), "kept_sec": round(kept_us / 1e6, 2),
        "removed_sec": round((meta["duration_us"] - kept_us) / 1e6, 2), "cut_list": str(plan),
    }
    if not a.no_capcut:
        cursor, track = 0, []
        for s, e in kept:
            e = min(e, meta["duration_us"])
            if e > s:
                track.append({"file": video, "src_us": s, "dur_us": e - s, "at_us": cursor})
                cursor += e - s
        if not track:
            die("nothing was loud enough to keep. Try a lower --threshold (for example 0.02).")
        dest, _ = capcut.write_project(a.name or f"{video.stem} - silence cut",
                                       (meta["width"], meta["height"]), 30, [track], root=a.drafts_root)
        report.update(capcut_project=dest.name, capcut_folder=str(dest), clips=len(track))
    if a.clips:
        files = write_clips(video, a.margin, a.threshold, video.with_name(video.stem + "_clips"))
        report.update(clip_files=len(files), clip_folder=str(files[0].parent) if files else "")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
