#!/usr/bin/env python3
"""Turn one of our finished edits into a CapCut project the user can keep editing by hand.

  python capcut_project.py <spec.json> [--drafts-root DIR]
  python capcut_project.py --add-to "<project name>" <file> [<file> ...]     # media bin only

--add-to puts extra files (raw clips, alternate takes, music) in an existing project's media bin so
the user can drag them in. The project must be closed in CapCut. A spec can do the same at build
time with "bin": ["path", ...].

The spec lists what goes on the timeline. Times are seconds, or frames when "fps" is given and the
key ends in "_f". Paths are relative to the spec file.

  {
    "name": "Project name",
    "fps": 24, "width": 1080, "height": 1920,
    "video": [                                   # main track, laid end to end in this order
      {"file": "out/picture.mp4", "in_f": 0,  "dur_f": 22},
      {"file": "out/picture.mp4", "in_f": 22, "dur_f": 30}
    ],
    "overlays": [ [ {"file": "...", "at": 1.0, "in": 0, "dur": 2.0} ] ],   # optional extra video tracks
    "audio": [                                   # one list per audio track
      [ {"file": "out/vo.wav",    "at": 0} ],
      [ {"file": "out/music.wav", "at": 0, "volume": 0.8} ]
    ],
    "mute_video": true                           # picture clips silent (the stems carry the sound)
  }

Splitting ONE picture file at every shot boundary keeps handles on each clip (drag an edge to
retime). Listing separate files per shot gives named clips but no handles.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capcut  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description="Build an editable CapCut project from a clip list.")
    ap.add_argument("spec", nargs="?")
    ap.add_argument("files", nargs="*")
    ap.add_argument("--add-to", metavar="PROJECT")
    ap.add_argument("--drafts-root")
    a = ap.parse_args()
    capcut.need("ffprobe", "Install ffmpeg.")
    if a.add_to:
        root = Path(a.drafts_root) if a.drafts_root else capcut.default_drafts_root()
        files = ([a.spec] if a.spec else []) + a.files
        added, skipped = capcut.add_to_bin(root / a.add_to, files)
        print(json.dumps({"capcut_project": a.add_to, "added": len(added),
                          "already_there": len(skipped)}, indent=1))
        return
    if not a.spec:
        ap.error("give a spec file, or --add-to with files")
    spec_path = Path(a.spec).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    fps = spec.get("fps", 30)

    def t(clip, key, default=None):
        if key + "_f" in clip:
            return capcut.us(clip[key + "_f"] / fps)
        if key in clip and clip[key] is not None:
            return capcut.us(clip[key])
        return default

    def resolve(clip):
        f = Path(clip["file"])
        f = f if f.is_absolute() else (spec_path.parent / f)
        f = f.resolve()
        if not f.is_file():
            capcut.die(f"file not found: {f}")
        return f

    mute = spec.get("mute_video", False)
    main_track, cursor = [], 0
    for c in spec.get("video", []):
        f = resolve(c)
        src = t(c, "in", 0)
        dur = t(c, "dur") or capcut.probe(f)["duration_us"] - src
        main_track.append({"file": f, "src_us": src, "dur_us": dur, "at_us": cursor,
                           "volume": 0.0 if mute else c.get("volume", 1.0)})
        cursor += dur

    def free_track(clips, vol_default=1.0):
        return [{"file": resolve(c), "src_us": t(c, "in", 0), "dur_us": t(c, "dur"),
                 "at_us": t(c, "at", 0), "volume": c.get("volume", vol_default)} for c in clips]

    video_tracks = [main_track] + [free_track(o) for o in spec.get("overlays", [])]
    audio_tracks = [free_track(tr) for tr in spec.get("audio", [])]
    dest, total = capcut.write_project(spec["name"], (spec["width"], spec["height"]), fps,
                                       video_tracks, audio_tracks, a.drafts_root)
    binned = 0
    if spec.get("bin"):
        binned = len(capcut.add_to_bin(dest, [resolve({"file": b}) for b in spec["bin"]])[0])
    print(json.dumps({"bin_files": binned, "capcut_project": dest.name, "capcut_folder": str(dest),
                      "duration_sec": round(total / 1e6, 2), "video_clips": len(main_track),
                      "audio_tracks": len(audio_tracks)}, indent=1))


if __name__ == "__main__":
    main()
