# Third-party notices

The CONEX AI skill bundles skills written by other people. Each stays under its own licence.
The CONEX parts (`SKILL.md`, `references/`, `scripts/`, `assets/`, `modules/conex-product-reel`,
`modules/remotion-reel`, `modules/demo-logins`) belong to CONEX Media.

## HeyGen HyperFrames (Apache License 2.0)

Copyright 2026 HeyGen, Inc. Source: https://github.com/heygen-com/hyperframes

Modules: `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `slideshow`,
`remotion-to-hyperframes`, `reverse-any-video`, `style-sampling`, `figma`.

Licence text: `modules/LICENSE-HYPERFRAMES-Apache-2.0.txt`.
Changes: these copies were taken from the upstream `skills/` folder and may differ from it;
CONEX Media adapted them to run inside this skill (folder layout and how the CLI is called).

## Remotion skills

Copyright Remotion AG. Source: https://github.com/remotion-dev/skills

Module: `remotion-best-practices`. The upstream repository states no licence; the files are
included unmodified in substance for use with Remotion and remain the property of Remotion.
Using Remotion itself needs a Remotion licence: free for individuals and companies of up to
3 people, a paid Company License otherwise. See https://www.remotion.dev/license

## MIT-licensed packs

Each folder carries its own `LICENSE` file.

| Module | Source |
|---|---|
| `motion-graphics-pack` | https://github.com/charlie947/motion-graphics-skills |
| `lottie-motion-design` | https://github.com/lottiefiles/motion-design-skill |
| `text-to-lottie` | https://github.com/diffusionstudio/lottie |
| `remotion-choreography` | https://github.com/haidrrrry/claude-remotion-skill |
| `animation-skills-pack` | https://github.com/artemnovitckii/claude-animation-skills |
| `design-skillstack` | https://github.com/freshtechbro/claudedesignskills |
| `video-editing-prompts` (5 guides in `references/`) | https://github.com/coreyhaines31/marketingskills |

## Not included: Figma's official skills

`figma-use`, `figma-use-motion` and `figma-implement-motion` are not redistributed here.
Install them from Figma's official plugin: https://github.com/figma/mcp-server-guide

## Not included: OpenMontage

The OpenMontage guides (AGPL-3.0, https://github.com/OpenMontageInc/OpenMontage) are not redistributed here.
`modules/video-editing-prompts/scripts/get-openmontage.sh` downloads them to the user's own PC.

## Not included: auto-editor

`modules/silence-cut` calls `auto-editor` (WyattBlue/auto-editor, The Unlicense) when it is installed on
the user's PC (`pip install auto-editor`). It is not bundled. `modules/silence-cut/template/` is a blank
CapCut project saved by CapCut, scrubbed of device and user details; see its `SOURCE.txt`.
