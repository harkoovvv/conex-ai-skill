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
import os
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "template"
CUT_SPEED = 99999.0  # auto-editor's marker for "remove this chunk"


def die(msg):
    sys.exit("silence-cut: " + msg)


def need(tool, hint):
    if not shutil.which(tool):
        die(f"{tool} is not installed. {hint}")


def new_id():
    return str(uuid.uuid4()).upper()


def probe(video):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(video)],
        capture_output=True, text=True, encoding="utf-8")
    if out.returncode != 0:
        die("ffprobe could not read the file: " + out.stderr.strip())
    info = json.loads(out.stdout)
    v = next((s for s in info["streams"] if s.get("codec_type") == "video"), None)
    if v is None:
        die("no video stream found (audio-only files are not supported yet)")
    w, h = int(v["width"]), int(v["height"])
    rot = 0
    for sd in v.get("side_data_list", []):
        rot = int(sd.get("rotation", rot) or rot)
    if abs(rot) in (90, 270):
        w, h = h, w
    return {
        "width": w, "height": h,
        "duration_us": int(float(info["format"]["duration"]) * 1_000_000),
        "has_audio": any(s.get("codec_type") == "audio" for s in info["streams"]),
    }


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


def default_drafts_root():
    if sys.platform == "darwin":
        return Path.home() / "Movies/CapCut/User Data/Projects/com.lveditor.draft"
    return Path(os.environ.get("LOCALAPPDATA", "")) / "CapCut/User Data/Projects/com.lveditor.draft"


def build_content(blank, parts, video, meta, kept):
    d = json.loads(json.dumps(blank))
    mats = d["materials"]
    vid = dict(parts["video"], id=new_id(), path=video.as_posix(), material_name=video.name,
               duration=meta["duration_us"], width=meta["width"], height=meta["height"],
               has_audio=meta["has_audio"])
    mats["videos"].append(vid)
    segments, cursor = [], 0
    per_segment = ("speeds", "placeholder_infos", "canvases", "sound_channel_mappings",
                   "material_colors", "vocal_separations")
    for start, end in kept:
        end = min(end, meta["duration_us"])
        dur = end - start
        if dur <= 0:
            continue
        refs = []
        for kind in per_segment:
            m = dict(parts[kind], id=new_id())
            mats[kind].append(m)
            refs.append(m["id"])
        seg = json.loads(json.dumps(parts["segment"]))
        seg.update(id=new_id(), material_id=vid["id"], extra_material_refs=refs,
                   source_timerange={"start": start, "duration": dur},
                   target_timerange={"start": cursor, "duration": dur})
        segments.append(seg)
        cursor += dur
    if not segments:
        die("nothing was loud enough to keep. Try a lower --threshold (for example 0.02).")
    d["tracks"] = [dict(parts["track"], id=new_id(), segments=segments)]
    d["duration"] = cursor
    d["canvas_config"] = dict(d.get("canvas_config") or {}, ratio="original",
                              width=meta["width"], height=meta["height"])
    return d, cursor, len(segments)


def write_draft(root, name, video, meta, kept):
    if not (TEMPLATE / "draft_content.json").exists():
        die(f"template folder is missing: {TEMPLATE}")
    if not root.is_dir():
        die(f"CapCut projects folder not found: {root}\nOpen CapCut once, or pass --drafts-root.")
    dest = root / name
    n = 1
    while dest.exists():
        n += 1
        dest = root / f"{name} ({n})"
    timeline, project, draft = new_id(), new_id(), new_id()
    now = time.time()
    now_us = int(now * 1_000_000)

    parts = json.loads((TEMPLATE / "_parts.json").read_text(encoding="utf-8"))
    blank = json.loads((TEMPLATE / "draft_content.json").read_text(encoding="utf-8")
                       .replace("__TIMELINE__", timeline))
    content, total_us, count = build_content(blank, parts, video, meta, kept)
    content_text = json.dumps(content, ensure_ascii=False, separators=(",", ":"))

    tmp = Path(tempfile.mkdtemp(prefix="capcut-draft-", dir=root.parent))
    try:
        for src in TEMPLATE.rglob("*"):
            rel = Path(str(src.relative_to(TEMPLATE)).replace("__TIMELINE__", timeline))
            if src.is_dir() or src.name == "_parts.json":
                continue
            out = tmp / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            if src.name in ("draft_content.json", "template-2.tmp"):
                out.write_text(content_text, encoding="utf-8")
                continue
            text = (src.read_text(encoding="utf-8")
                    .replace("__TIMELINE__", timeline).replace("__ROOT__", root.as_posix()))
            if src.name == "draft_meta_info.json":
                m = json.loads(text)
                m.update(draft_fold_path=dest.as_posix(), draft_root_path=root.as_posix(),
                         draft_name=dest.name, draft_id=draft, tm_draft_create=now_us,
                         tm_draft_modified=now_us, tm_duration=total_us)
                text = json.dumps(m, ensure_ascii=False, separators=(",", ":"))
            elif src.name == "project.json":
                p = json.loads(text)
                p.update(id=project, create_time=now_us, update_time=now_us)
                for t in p["timelines"]:
                    t.update(create_time=now_us, update_time=now_us)
                text = json.dumps(p, ensure_ascii=False, separators=(",", ":"))
            elif src.name == "draft_settings":
                text = ("[General]\ndraft_create_time=%d\ndraft_last_edit_time=%d\n"
                        "real_edit_seconds=0\nreal_edit_keys=0\ncloud_last_modify_platform=windows\n"
                        % (now, now))
            out.write_text(text, encoding="utf-8")
        tmp.rename(dest)
    except Exception:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return dest, total_us, count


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
        root = Path(a.drafts_root) if a.drafts_root else default_drafts_root()
        dest, _, count = write_draft(root, a.name or f"{video.stem} - silence cut", video, meta, kept)
        report.update(capcut_project=dest.name, capcut_folder=str(dest), clips=count)
    if a.clips:
        files = write_clips(video, a.margin, a.threshold, video.with_name(video.stem + "_clips"))
        report.update(clip_files=len(files), clip_folder=str(files[0].parent) if files else "")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
