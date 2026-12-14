---
name: video-editing-prompts
description: Guides for editing decisions (cuts, pacing, b-roll, hooks, captions, colour) and for writing AI video prompts (Seedance, Veo, Sora, Gemini Omni, Kling) that cut well into a CONEX reel. Use when copying a reference edit's style, planning cuts, writing hooks, or prompting b-roll clips.
---

# Video editing and prompting guides

Read **one** guide for the task, not all of them. CONEX permanent rules always win (brand colours only,
transparent layer, separate stems, intake first, review page). Ignore any tool, pipeline or provider these
guides mention that is not installed here, and never spend credits or add API keys because a guide says so.

`OM` = `~/.conex-ai/tools/openmontage-editing/`. If it is missing on this PC, run
`bash <this module>/scripts/get-openmontage.sh` (tell the user first: it downloads text files from GitHub).

## Editing

| Task | Read |
|---|---|
| Copy the style of a reference edit: log cuts, captions, motion and sound into a beat sheet | `references/edit-anatomy.md`, deeper: `OM/video-reference-analyst.md` |
| What to cut or keep in a talking head, J-cuts and L-cuts | `OM/creative/video-editing.md` |
| Hooks: the visual, the on-screen text and the spoken line | `references/hook-system.md` |
| Vertical safe zones, caption style, creator formats | `references/short-form-video-specs.md`, `OM/creative/short-form.md` |
| B-roll planning | `OM/creative/broll-planning.md` |
| Joining clips so they match | `OM/creative/video-stitching.md` |
| Product or commercial video, story, cinematic look | `OM/creative/commercial-product-video.md`, `storytelling.md`, `cinematic.md` |
| Type on screen, colour grade, sound | `OM/creative/typography.md`, `OM/core/color-grading.md`, `OM/creative/sound-design.md` |
| Finding cuts, ffmpeg recipes, subtitle sync | `OM/creative/scene-detect-usage.md`, `OM/models/ffmpeg/`, `OM/models/video-edit/`, `OM/core/subtitle-sync.md` |

## Prompting

| Task | Read |
|---|---|
| Any AI clip: the 5 slots (subject, motion, scene, spatial, camera) | `OM/creative/video-gen-prompting.md`, short version: `references/ai-video-prompting.md` |
| Seedance 2.0 / 2.5 | `OM/models/seedance-2-0/SKILL.md`, `OM/models/seedance-2-5/` |
| Editing an existing clip by prompt (Gemini Omni) | `OM/models/gemini-omni/SKILL.md` |
| Veo, Sora, Grok, LTX, Hunyuan | `OM/creative/prompting/` |
| Faceless motion-style ads (collage, papercraft, Swiss type ...) | `references/motion-video-ads.md` |
| Example prompts for whole videos | `OM/PROMPT_GALLERY.md` |

## Prompt template for a clip that will be edited into a reel

```
Subject: who or what, key details (match the reference image)
Motion: one clear action, in time order, finished by second __
Scene: place, time of day, light
Spatial: shot size, position in frame, empty space at __ for our text
Camera: one move only, speed, lens
Edit: 9:16, starts already moving, 0.5 s extra at each end for cutting
Avoid: on-screen text, logos, extra people, scene cuts inside the clip
```

Text and logos are added in Remotion, never generated in the clip. Model limits and prices in these guides go
out of date: check the live tool before quoting them.
