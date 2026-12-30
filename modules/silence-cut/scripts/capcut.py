"""Write a CapCut desktop project from a list of clips. Shared by silence_cut.py and capcut_project.py.

Only ever ADDS a new project folder; never touches the user's other projects. Media is linked where it
is (not copied), so the files must stay put afterwards.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "template"
VIDEO_HELPERS = ("speeds", "placeholder_infos", "canvases", "sound_channel_mappings",
                 "material_colors", "vocal_separations")
AUDIO_HELPERS = ("speeds", "placeholder_infos", "beats", "sound_channel_mappings", "vocal_separations")


def die(msg):
    sys.exit("capcut: " + msg)


def need(tool, hint):
    if not shutil.which(tool):
        die(f"{tool} is not installed. {hint}")


def new_id():
    return str(uuid.uuid4()).upper()


def us(seconds):
    return int(round(float(seconds) * 1_000_000))


def probe(path):
    """width, height, duration_us, has_audio, has_video for a media file."""
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)],
        capture_output=True, text=True, encoding="utf-8")
    if out.returncode != 0:
        die(f"ffprobe could not read {path}: {out.stderr.strip()}")
    info = json.loads(out.stdout)
    v = next((s for s in info["streams"] if s.get("codec_type") == "video"), None)
    w = h = 0
    if v is not None:
        w, h = int(v["width"]), int(v["height"])
        rot = 0
        for sd in v.get("side_data_list", []):
            rot = int(sd.get("rotation", rot) or rot)
        if abs(rot) in (90, 270):
            w, h = h, w
    return {
        "width": w, "height": h, "has_video": v is not None,
        "duration_us": us(info["format"]["duration"]),
        "has_audio": any(s.get("codec_type") == "audio" for s in info["streams"]),
    }


def default_drafts_root():
    if sys.platform == "darwin":
        return Path.home() / "Movies/CapCut/User Data/Projects/com.lveditor.draft"
    return Path(os.environ.get("LOCALAPPDATA", "")) / "CapCut/User Data/Projects/com.lveditor.draft"


def _copy(obj, **changes):
    new = json.loads(json.dumps(obj))
    new.update(changes)
    return new


def _build(blank, parts, canvas, fps, video_tracks, audio_tracks):
    """video_tracks / audio_tracks: lists of tracks; a track is a list of clips
    {file: Path, src_us, dur_us, at_us, volume}. Track 0 of video is the main track."""
    d = _copy(blank)
    mats = d["materials"]
    seen = {}
    tracks, total = [], 0

    def material(clip, kind):
        key = (kind, str(clip["file"]))
        if key in seen:
            return seen[key]
        meta = probe(clip["file"])
        f = clip["file"]
        if kind == "video":
            m = _copy(parts["video"], id=new_id(), path=f.as_posix(), material_name=f.name,
                      duration=meta["duration_us"], width=meta["width"], height=meta["height"],
                      has_audio=meta["has_audio"])
            mats["videos"].append(m)
        else:
            m = _copy(parts["audio"], id=new_id(), path=f.as_posix(), name=f.name,
                      duration=meta["duration_us"], music_id=str(uuid.uuid4()),
                      local_material_id=str(uuid.uuid4()),
                      unique_id=hashlib.md5(f.as_posix().encode("utf-8")).hexdigest())
            mats["audios"].append(m)
        seen[key] = (m["id"], meta["duration_us"])
        return seen[key]

    def add_track(clips, kind, index, overlay=False):
        nonlocal total
        segs = []
        for c in clips:
            mid, length = material(c, kind)
            dur = min(c["dur_us"], length - c["src_us"]) if c["dur_us"] else length - c["src_us"]
            if dur <= 0:
                continue
            refs = []
            for h in (VIDEO_HELPERS if kind == "video" else AUDIO_HELPERS):
                m = _copy(parts[h], id=new_id())
                mats[h].append(m)
                refs.append(m["id"])
            seg = _copy(parts["segment" if kind == "video" else "audio_segment"],
                        id=new_id(), material_id=mid, extra_material_refs=refs,
                        source_timerange={"start": c["src_us"], "duration": dur},
                        target_timerange={"start": c["at_us"], "duration": dur},
                        volume=c.get("volume", 1.0), track_render_index=index)
            if not c.get("volume", 1.0):
                seg["last_nonzero_volume"] = 1.0
            segs.append(seg)
            total = max(total, c["at_us"] + dur)
        if segs:
            base = parts["track" if kind == "video" else "audio_track"]
            tracks.append(_copy(base, id=new_id(), segments=segs, flag=2 if overlay else 0))

    index = 0
    for i, clips in enumerate(video_tracks):
        add_track(clips, "video", index, overlay=i > 0)
        index += 1
    for clips in audio_tracks:
        add_track(clips, "audio", index)
        index += 1
    if not tracks:
        die("no clips to put on the timeline")
    d["tracks"] = tracks
    d["duration"] = total
    d["fps"] = float(fps)
    d["canvas_config"] = dict(d.get("canvas_config") or {}, ratio="original",
                              width=canvas[0], height=canvas[1])
    return d, total


def write_project(name, canvas, fps, video_tracks, audio_tracks=(), root=None):
    """Create the project folder. Returns (folder, duration_us). Never overwrites: adds ' (2)'."""
    root = Path(root) if root else default_drafts_root()
    if not (TEMPLATE / "draft_content.json").exists():
        die(f"template folder is missing: {TEMPLATE}")
    if not root.is_dir():
        die(f"CapCut projects folder not found: {root}\nOpen CapCut once, or pass --drafts-root.")
    dest, n = root / name, 1
    while dest.exists():
        n += 1
        dest = root / f"{name} ({n})"
    timeline, project, draft = new_id(), new_id(), new_id()
    now = time.time()
    now_us = int(now * 1_000_000)

    parts = json.loads((TEMPLATE / "_parts.json").read_text(encoding="utf-8"))
    blank = json.loads((TEMPLATE / "draft_content.json").read_text(encoding="utf-8")
                       .replace("__TIMELINE__", timeline))
    content, total = _build(blank, parts, canvas, fps, list(video_tracks), list(audio_tracks))
    content_text = json.dumps(content, ensure_ascii=False, separators=(",", ":"))

    tmp = Path(tempfile.mkdtemp(prefix="capcut-draft-", dir=root.parent))
    try:
        for src in TEMPLATE.rglob("*"):
            if src.is_dir() or src.name == "_parts.json":
                continue
            out = tmp / Path(str(src.relative_to(TEMPLATE)).replace("__TIMELINE__", timeline))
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
                         tm_draft_modified=now_us, tm_duration=total)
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
    return dest, total


def add_to_bin(project, files):
    """Add media files to an existing project's media bin (not the timeline).
    The project must be closed in CapCut: an open project is rewritten when CapCut saves."""
    project = Path(project)
    meta_path = project / "draft_meta_info.json"
    if not meta_path.is_file():
        die(f"not a CapCut project folder: {project}")
    if (project / ".locked").exists():
        die(f"'{project.name}' is open in CapCut. Go back to CapCut's home screen first, then run again.")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    group = next((g for g in meta["draft_materials"] if g.get("type") == 0), None)
    if group is None:
        group = {"type": 0, "value": []}
        meta["draft_materials"].append(group)
    have = {v.get("file_Path") for v in group["value"]}
    store_path = project / "draft_virtual_store.json"
    if store_path.is_file():
        store = json.loads(store_path.read_text(encoding="utf-8"))
    else:
        store = {"draft_materials": [], "draft_virtual_store": [
            {"type": 0, "value": [{"creation_time": 0, "display_name": "", "filter_type": 0, "id": "",
                                   "import_time": 0, "import_time_us": 0, "material_color_tag": "",
                                   "sort_sub_type": 0, "sort_type": 0, "subdraft_filter_type": 0}]},
            {"type": 1, "value": []}, {"type": 2, "value": []}]}
    links = next(g for g in store["draft_virtual_store"] if g.get("type") == 1)["value"]
    added, skipped = [], []
    now = time.time()
    for i, f in enumerate(files):
        f = Path(f).resolve()
        if not f.is_file():
            die(f"file not found: {f}")
        if f.as_posix() in have:
            skipped.append(f.name)
            continue
        info = probe(f)
        entry_id = str(uuid.uuid4())
        group["value"].append({
            "ai_group_type": "", "create_time": int(f.stat().st_mtime), "duration": info["duration_us"],
            "enter_from": 0, "extra_info": f.name, "file_Path": f.as_posix(), "height": info["height"],
            "id": entry_id, "import_time": int(now), "import_time_ms": int(now * 1_000_000) + i,
            "item_source": 1, "material_color_tag": "", "md5": "",
            "metetype": "video" if info["has_video"] else "music",
            "roughcut_time_range": {"duration": info["duration_us"], "start": 0},
            "sub_time_range": {"duration": -1, "start": -1}, "type": 0, "width": info["width"]})
        links.append({"child_id": entry_id, "parent_id": ""})
        have.add(f.as_posix())
        added.append(f.name)
    meta["tm_draft_modified"] = int(now * 1_000_000)
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    store_path.write_text(json.dumps(store, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return added, skipped
