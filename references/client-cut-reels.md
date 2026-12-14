# Motion graphics on the user's own cut (talking head + b-roll)

The loop for "here is my cut, add the motion graphics". Client facts are in `clients.local.md`.

## 1. Start before the cut arrives
- If they say "start the designs, wait for my cut": build a design draft on the raw take, muted, with
  estimated times. Label it "design draft, estimated timing". Keep the b-roll list empty.
- Hang every cue on one `T` table (word times in ms through `fr()`). When the cut lands, only `T` and
  the b-roll list change, not the design.
- Style reference = the last reel **the user finished themselves**, plus our approved ones. Ask for that file.
- One signature graphic per reel, taken from the script's own idea, that keeps coming back (a rack that
  fills up, a door whose panels light per muscle). Change it every reel so a series does not look copied.

## 2. Check the cut first
- Contact sheet at 1 fps, then whisper word times. Look for:
  - **a second-camera layer exported unscaled**, covering part of the main shot;
  - **a line said twice**. Tell the user and say the times. Don't cut their audio until they say so;
  - talking head showing for only a few frames between two b-rolls (a "glitch").
- If a layer is broken, rebuild from the raw clips following their own cuts: match each frame of the cut to
  the raw take (grey thumbnails, best continuous path), sync the second camera by audio, keep their audio
  untouched. The rebuilt file must have the same frame count as the cut.
- Confirm a file really is the reel they named before building on it.

## 3. Captions and layout
- Creative placement is welcome, but **never over a face or a product**, including boxes held or on the table.
- Keep 130 px free on each side at 1080 wide. Check the widest word of every beat; long words need a smaller size.
- Pick two or three fixed zones per reel from a real frame: for example the wall above the head while the
  person talks, and the lower third over b-roll. Re-check the zones for each camera angle.
- A graphic that fills the screen needs its own background, and **captions must be drawn after it**.
- White text on bright b-roll needs a stronger brand-colour shade behind it, not a black stroke.
- A seasonal theme (Christmas) stays in brand colours and light: snow, string lights, a bow, a gift-list card.
  Every decoration has an end time and never sits on a word.

## 4. B-roll
- List clips already used in the client's other reels (`STATE.md`) and use unused ones first.
- **No gaps between neighbouring shots**: the next one starts on the frame where the last one ends. A fade-out
  before a cut flashes the talking head. Hold the clip to the cut, or slow it down to reach.
- A product explanation reads better as b-roll to b-roll. Bring the person back for the closing line and CTA.
- Vary the transitions (whip, punch, shape wipe, slide), one per cut. Look at a clip's start before picking
  a wipe: an object already moving hides the cut.

## 5. Cutting words out of a finished reel
- Keep the original voice as `vo-full.wav`. Cut the same whole-frame range from picture and voice
  (30 fps: 35 frames = 1.1667 s), with 20 ms fades on both sides of the join.
- Shift every later cue and shot by that amount, **including hard-coded ones and second-camera frame ranges**.
- Whisper the seconds around the join to prove the line is heard once, and ask the user to listen to it.

## 6. Before sending
- One contact sheet at 1 fps, plus exact frames at every spot the user noted and every new full-screen graphic.
- Say what was not checked (motion and sound are judged by the user).
