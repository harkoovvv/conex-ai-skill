---
name: silence-cut
description: Hand work over as a CapCut project the user keeps editing by hand. Two tools - silence rough cut of a raw recording ("cut the silences", "remove dead air", "rough cut this"), and one of our finished edits laid out shot by shot with its audio stems ("make it editable in CapCut", "give me the CapCut project").
---

# silence-cut

A fast first pass on raw footage. `auto-editor` listens to the audio and lists the loud parts; our
script turns that list into a **CapCut project** with the original file already split on the timeline.
Nothing is rendered and the source file is never changed.

**This is not the reel cut.** Reels that carry captions, b-roll or cards are still cut from word
timings (`references/testimonial-captions.md`), so everything stays in sync. Use this module when:

- the user wants to finish the edit themselves in CapCut, or
- a long raw recording needs a quick tidy before we pick takes.

## Run

```bash
python <this module>/scripts/silence_cut.py "<video>" --name "<project name>"
```

It prints a short JSON report: clips kept, seconds removed, the CapCut project name. Tell the user
the project name and the seconds removed. The project appears in CapCut's **Projects** list on the
home screen (reopen the home screen, or restart CapCut, if it was already open).

| Option | Default | Use |
|---|---|---|
| `--margin` | `0.2sec` | Air kept around speech. Words clipped: raise to `0.3sec`. Still too loose: `0.1sec`. |
| `--threshold` | `0.04` | Loudness that counts as speech (0-1). Quiet speaker or soft endings cut off: `0.02`. Noisy room keeping too much: `0.06`. |
| `--clips` | off | Also writes each kept part as its own file in `<video>_clips/`, for CapCut on a phone. |
| `--no-capcut` | off | Only the cut list (`<video>.cuts.json`) and, with `--clips`, the clip files. |
| `--drafts-root` | CapCut's own folder | Only if CapCut keeps projects somewhere else. |

## What the user gets in CapCut

- One clip per kept part, in order, on the main track. The original file is in the media bin.
- Every clip keeps its handles: drag an edge back out to recover a breath or a clipped word.
- Canvas is set to the video's own size (a 1080x1920 recording opens as 1080x1920).
- CapCut links to the source file where it is. Do not move, rename or delete it afterwards, and
  never point the script at a temp copy.

## Finished edit to CapCut (shot by shot)

For an edit we built in code, when the user wants to retime, swap or trim shots themselves.
Loudness is the wrong tool there: music runs under everything, and silent action shots would be cut.

```bash
python <this module>/scripts/capcut_project.py "<spec.json>"
```

Write the spec next to the edit (format is in the script's header). The usual layout:

- **Main track:** the picture-only render, listed once per shot with `in_f` / `dur_f` taken from the
  edit's own shot list, so cuts land on the real boundaries and every clip keeps handles.
- **Audio:** one track each for `vo.wav`, `sfx.wav`, `music.wav` (permanent rule 3 stems), all at 0.
- `"mute_video": true` so the picture clips are silent and the stems carry the sound.

Tell the user: overlays baked into the picture (logo, cards, captions) are part of the clips and
cannot be moved separately; and the stems are the pre-master mix, so loudness can differ slightly
from the delivered file. Keep the spec file: rerun it after a new version to get a fresh project.

### Extra files in the media bin

To give the user raw clips, alternate takes or music to drag in themselves (nothing goes on the timeline):

```bash
python <this module>/scripts/capcut_project.py --add-to "<project name>" <file> <file> ...
```

Or list them under `"bin"` in the spec. The project must be closed in CapCut (home screen), because
an open project is rewritten when CapCut saves; the script refuses if it sees the project is open.
Everything here runs in the background: never take the screen to build or fill a project. The user
opens it themselves and says what they see.

## Rules

- Run it once per recording, then let the user watch. Tune `--margin` / `--threshold` only from
  their note, and make a new project each time (the script never overwrites; it adds " (2)").
- Never edit or delete the user's other CapCut projects. This script only adds a new folder.
- Loudness only: it cannot tell a retake from a good take, and music under the voice defeats it.
  For those, use the word-timing cut instead.

## Setup (once per PC)

- `pip install auto-editor` (tested with 31.13.0) and `ffmpeg` on the PATH. The script says which
  one is missing.
- CapCut desktop installed and opened at least once. Tested on CapCut 10.0.8 for Windows. CapCut has
  no import for Premiere/Final Cut XML, so we write its own project format from the blank project in
  `template/`. If a CapCut update stops opening these projects, see `SOURCE.txt` to rebuild the template.
