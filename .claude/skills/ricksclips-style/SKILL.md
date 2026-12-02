---
name: ricksclips-style
description: Make a vertical YouTube Short in the Ricks Clips style (2D bean-head characters acting in a detailed, inked 3D world, one continuous camera flight, narrated and captioned) at full quality, with headless Blender 4.2+ sets. Use whenever the user asks for a new short, a Ricks-style video, a scene/still/render with this kit, or anything touching tools/, engine/, characters/, blender/ or kit/ in this repo.
---

# Ricks Clips style: full-quality short production

This repo is the Ricks Clips Style Kit. Before doing anything, read these in order. They are binding:

1. [`CLAUDE.md`](../../../CLAUDE.md): repo instructions for Claude.
2. [`RULEBOOK.md`](../../../RULEBOOK.md): **mandatory rules + PRE-DELIVERY CHECKLIST.** Tick every item before anything ships.
3. [`docs/01_STYLE_BIBLE.md`](../../../docs/01_STYLE_BIBLE.md): the locked character look, motion, camera, sets, glow and captions.
4. [`docs/04_PIPELINE.md`](../../../docs/04_PIPELINE.md): script → voice → timing → captions → cast → world → stills → mix → render.
5. [`docs/08_SET_QUALITY_CELYXI_STUDY.md`](../../../docs/08_SET_QUALITY_CELYXI_STUDY.md): the set-quality bar (detailed, layered sets).
6. [`blender/README.md`](../../../blender/README.md): the Blender stage (real 3D sets, EEVEE, character cards).
7. [`tools/new_project.py`](../../../tools/new_project.py): the only allowed way to start a new short.

Also read docs/02, docs/03, docs/05 and docs/07 as CLAUDE.md requires.

## MANDATORY RULE: new project + headless Blender, every time

**Every new short MUST:**

1. **Be created with `python3 tools/new_project.py <slug>`.** Never hand-copy engine files and never start from an old project.
2. **Have full `XF` export support.** `projects/<slug>/web/story.js` must export
   `TOTAL, SHOTS, XF, shotAt, camAt(f, sid), dofAt(f, sid), actorsAt(f, T, sid)`, and every shot is `{ id, a, b, set }`.
   `camAt`/`dofAt`/`actorsAt` must accept an explicit shot id, because the last `XF` frames of each shot also export the
   NEXT shot's state for the moving dissolve. Card `draw` receives `{ g }` (a 2D context on a 600×1000 unit canvas,
   feet at (300, 975)) and must draw with the LOCKED `characters/rick.js` renderer (`T.rick(g, outfit, opts)`).
   Working reference: `blender/test/story_test.js`.
3. **Be rendered through headless Blender 4.2+** for the high-quality 3D sets, lighting, shadows and depth of field:
   ```bash
   python3 tools/build_toon.py projects/<slug>                 # toon.js = toonbase + rick.js + rick_ext.js + cast
   # stage the Blender web dir: blender/web/* + projects/<slug>/web/{story.js,toon.js}
   node blender/export.mjs <data_dir>                          # frames.json, cards/*.webp, tex/*.png (run from the dir holding web/)
   # build the sets for this story in blender/parts/d_sets_example.py (same `set` names + SET_X offsets as story.js)
   python3 blender/build.py <work>/scene.py
   xvfb-run -a blender -b -P scene.py -- --data data --out frames --frames 0-N --engine EEVEE --samples 16 --resume
   ```
   Use `xvfb-run -a` whenever `$DISPLAY` is unset. `bash blender/test/run_test.sh <workdir> [frame]` is a known-good
   end-to-end example of exactly this flow.
4. **Be finished here, not handed off.** After the frames: glow (screen blend 0.4), captions (`tools/captions.py` → `.ass`),
   and the sound mix with ffmpeg, using the same filter chain as `blender/RENDER_BLENDER.bat` step 2.
   **Never stop at a Windows `RENDER.bat` / `RENDER_BLENDER.bat` handoff.** The .bat files are only for the user's own PC.
   Note: this overrides CLAUDE.md rule 6 ("render on the user's PC") for this environment.

The browser engine (`tools/render.mjs`, `kit/tools/render.mjs`) is for stills, previews and the motion-QA proxy only.
It never produces the final video.

## Quality gates (from CLAUDE.md / RULEBOOK.md, still mandatory)
- Show a design sheet for a NEW cast before building (never reuse characters).
- Check a still from the middle of every shot (`tools/sheet.py` contact sheet) before the full render.
- Before any full render: `python3 tools/study/qa_motion.py <preview.mp4>` must pass (a WORKBENCH-engine Blender proxy is fine).
- ElevenLabs (`tools/tts.py`): run without `--yes` first to show the credit cost, wait for the user's OK, then ONE take.
- Never commit API keys (`.env` is git-ignored). Never overwrite a previous render.

## Environment notes (verified)
- Python 3.10+, Node 18+ (22.6+ for setup.sh type stripping), FFmpeg, Blender 4.2+ are required.
- `pip install -r requirements.txt`. Keep PyAV below 16: newer PyAV breaks faster-whisper (`tools/timing.py` silently
  falls back to silence alignment).
- Playwright: a global install works: `ln -sfn "$(npm root -g)/playwright" node_modules/playwright` (or `npm i`).
- Blender 4.2 names EEVEE `BLENDER_EEVEE_NEXT`; `blender/parts/a_lib.py` handles both names.
- An EEVEE 1080×1920 still takes about 2 minutes on CPU in the cloud container.
