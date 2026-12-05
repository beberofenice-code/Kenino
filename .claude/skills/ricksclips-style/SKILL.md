---
name: ricksclips-style
description: Make a vertical YouTube Short in the Ricks Clips / "Not So Dumb" style (crisp thick-outlined 2D bean-head characters grounded inside semi-realistic, cinematic PBR 3D worlds, one continuous camera flight, narrated and captioned) rendered with headless Blender 4.2+ EEVEE Next. Use whenever the user asks for a new short, a Ricks-style video, a scene/still/render with this kit, or anything touching tools/, engine/, characters/, blender/ or kit/ in this repo.
---

# Ricks Clips / "Not So Dumb" style: full-quality PBR 3D short production

This repo is the Ricks Clips Style Kit. Before doing anything, read these in order. They are binding:

1. [`CLAUDE.md`](../../../CLAUDE.md): repo instructions for Claude.
2. [`RULEBOOK.md`](../../../RULEBOOK.md): **mandatory rules + PRE-DELIVERY CHECKLIST.** Tick every item before anything ships.
3. [`docs/01_STYLE_BIBLE.md`](../../../docs/01_STYLE_BIBLE.md): the locked character look, motion, camera, sets, glow and captions.
4. [`docs/04_PIPELINE.md`](../../../docs/04_PIPELINE.md): script → voice → timing → captions → cast → world → stills → mix → render.
5. [`docs/08_SET_QUALITY_CELYXI_STUDY.md`](../../../docs/08_SET_QUALITY_CELYXI_STUDY.md): the set-quality bar (detailed, layered sets).
6. [`blender/README.md`](../../../blender/README.md): the Blender 4.2+ EEVEE Next stage (procedural PBR sets, lighting presets, character cards).
7. [`tools/new_project.py`](../../../tools/new_project.py): the only allowed way to start a new short.

Also read docs/02, docs/03, docs/05 and docs/07 as CLAUDE.md requires.

## Default Video Output Specs

- **Resolution:** `720×1280` (9:16 vertical 720p) — `tools/captions.py` keeps its `PlayRes 1080×1920` (`ScaledBorderAndShadow: yes`) design untouched and libass scales it proportionally to `720×1280`.
- **Duration:** `35 seconds` (target `33–37 s`, `~85–95` spoken words).
- **Frame Rate:** `30 FPS` constant frame rate (`1,050` frames for 35 s, `0–1049`; locked CFR in FFmpeg via `-framerate 30` input and `-r 30 -fps_mode cfr` output).

## MANDATORY VISUAL STANDARD: Realistic PBR 3D World + Thick-Outlined Cartoon Characters

**Flat solid-color blockouts are PERMANENTLY BANNED.** Every new short MUST pair crisp thick-outlined 2D `characters/rick.js` characters with semi-realistic, cinematic Blender 4.2+ EEVEE Next 3D environments:

### 1. Blender 4.2+ EEVEE Next API Discipline
- Always render with `BLENDER_EEVEE_NEXT` (Blender 4.2 LTS; falls back to `BLENDER_EEVEE` on 4.3+/5.0).
- **NEVER** use deprecated 3.x/4.1 properties (e.g. `eevee.use_bloom`, `bloom_*`, `use_soft_shadows`, `shadow_cascade_size`, `shadow_cube_size`).
- Use `AgX` view transform with `AgX - Medium High Contrast` look and Blender 4.2 **Compositor `CompositorNodeGlare` (`glare_type = 'FOG_GLOW'`)** + `CompositorNodeColorBalance` so headlights, candles, lamps, and reveal clues bloom cleanly without washing out whites or colors.
- Keep `eevee.use_raytracing = True` and `eevee.use_shadows = True` for real screen-space reflections and directional shadows.

### 2. Procedural PBR Materials & Contact Shadows (`blender/parts/a_lib.py`)
- Never paint architectural, ground, vehicle, or organic surfaces with flat unvaried colors. Use the reusable `Principled BSDF` builders:
  - `mat_brick_wall` & `mat_brick_paver` (herringbone & running bond, mortar depth bump, micro-grain noise, per-brick color variation, roughness `0.65–0.88`).
  - `mat_asphalt` & `mat_concrete` / `mat_stucco` (multi-scale noise/aggregate bump, weathered variation, roughness `0.75–0.92`).
  - `mat_car_paint` (`Coat Weight = 1.0`, roughness `0.12–0.22`, metallic flake), `mat_chrome` (`Metallic = 1.0, Roughness = 0.08`), `mat_rubber_tire` (`Roughness = 0.85`, tread bump).
  - `mat_glass_reflective` (Fresnel reflective sky/environment glass showing real reflections AND dark/warm semi-transparent recessed interiors — never flat blue quads!).
  - `mat_wood`, `mat_foliage` (with subtle SSS warmth), `mat_fabric` (woven bump + sheen), `mat_painted_metal`, `mat_cloud`.
- **Contact shadows are mandatory:** every architectural and ground material multiplies `ShaderNodeAmbientOcclusion` (`Distance = 0.35–0.80 m`) into `Base Color` so tires, curbs, corners, walls, and props sit solidly grounded with dark contact crevices.

### 3. Cinematic Sky, Directional Shadows & Mandatory Time-of-Day Shift (`a_lib.py` & `c_fx.py`)
- Replace flat ambient world fills with the hybrid **Nishita sky (`ShaderNodeTexSky`) + gradient sky + soft 3D multi-lobe clouds (`make_cloud`, zero dark ink outline)**.
- Cast crisp diagonal shadows with a directional `SUN` light (`angle = 0.02–0.06 rad`) across sidewalks, cars, walls, and characters.
- Use the built-in presets via `SET_LOOK[setname]`, per-frame `mood` in `frames.json`, or `--mood`:
  - `morning_crisp`: vivid blue sky, warm-white diagonal sun, cool sky fill.
  - `golden_hour`: warm amber low key light, purple-peach-gold sky, deeper violet shadows, glowing practical lamps/headlights/windows.
  - `moody_interior`: dark corners, warm practical `POINT`/`SPOT` lights with real falloff, and cool rim light.
- **Every short MUST include at least one lighting or time-of-day shift** (e.g. `morning_crisp` → `golden_hour`, exterior daylight → `moody_interior`) to punctuate story escalation or the twist.

### 4. Dense Foreground / Midground / Background Dressing — No Raw Primitives (`b_props.py`)
- **Ban raw primitive blockouts:** no single-cone trees, no plain spheres for foliage/clouds, no untextured flat boxes for buildings or cars.
- Use beveled multi-part generators in `blender/parts/b_props.py` (and match their detail bar for custom story props):
  - **Vehicles (`make_car`, `tire`)**: beveled chassis, dark wheel-arch liners, hollow cabin with interior seats/dash/steering wheel/mirror, slanted A/B/C pillars, recessed `mat_glass_reflective` windshields & side windows, windshield wipers, side mirrors, chrome side trim & bumpers, grille, glowing headlights/taillights, detailed rubber tires with chrome hubcaps, lug nuts, and visible valve stems.
  - **Buildings (`make_building`, `make_window_unit`, `make_storefront_window`, `make_awning`, `make_signboard`)**: multi-story brick facades, recessed window frames with interior **venetian blinds**, beveled concrete sills/lintels/cornices, deep recessed display windows with 3D interior shelves & pendant lights, striped woven-fabric awnings, downspouts, chimneys, and crisp readable 3D signboards.
  - **Street & interior dressing**: herringbone brick sidewalks (`make_sidewalk`), segmented beveled concrete curbs, double-yellow asphalt roads with grates & manholes (`make_road`), cast-iron streetlamps (`make_streetlamp`), fire hydrants (`make_hydrant`), street signs (`make_street_sign`), slatted benches (`make_bench`), multi-branch layered trees (`make_tree`), planters, bins, bollards, bistro sets, newsboxes, crates, plus opposite-side background buildings behind the camera so reflective glass mirrors real world depth.
- Every shot MUST dress **foreground, midground, and background** with zero empty voids.

### 5. Character Grounding, Camera Cinematics & Storytelling Cutaways (`e_cards_cam.py` & `f_drive.py`)
- 2D cartoon characters (`characters/rick.js`) keep their **crisp thick dark outlines** and clean bright white faces while receiving **subtle directional shading** (`card_mat` emission + gentle parabolic-wrapped `Principled BSDF`) and casting **real opaque directional silhouette shadows** + soft foot contact-shadow discs onto the ground and props.
- Enable **Camera Depth of Field** (`dof.use_dof = True`, default `--dof 1`), tuned (`f/2.8–f/5.6`) so foreground characters and hero props stay tack-sharp while distant buildings soften naturally.
- Use smooth eased dolly / whip-zoom / orbit / cutaway camera rigs (`cam_dolly`, `cam_whip_zoom`, `cam_orbit`, `cam_cutaway_push`).
- Include **visual storytelling cutaway beats** (`make_cutaway_notebook`, `make_cutaway_calendar`, `make_cutaway_clock`, crisp in-world signs) and **spotlight/glow clue highlights** (`make_clue_highlight`, `set_clue_glow`, `set_clue_spotlight`) on key reveals.

### 6. Captions & Pacing (`tools/captions.py`)
- Default to **1–2 bold white words at a time** (`--max-words 2`, `--max-chars 14`), Lilita One bold (`98 px`), crisp black outline (`10 px`) + soft dark drop shadow (`4 px`), snappy pop (`88% → 100%` in `70 ms`).
- Place in the **lower safe zone (`--y 1380` on `1080×1920`, ~72% height)** so captions never overlap 3D storefront signs or character faces while staying above bottom YouTube Shorts UI chrome.

## MANDATORY RULE: new project + headless Blender, every time

**Every new short MUST:**

1. **Be created with `python3 tools/new_project.py <slug>`.** Never hand-copy engine files and never start from an old project.
2. **Have full `XF` export support.** `projects/<slug>/web/story.js` must export
   `TOTAL, SHOTS, XF, shotAt, camAt(f, sid), dofAt(f, sid), actorsAt(f, T, sid)`, and every shot is `{ id, a, b, set }`.
   `camAt`/`dofAt`/`actorsAt` must accept an explicit shot id, because the last `XF` frames of each shot also export the
   NEXT shot's state for the moving dissolve. Card `draw` receives `{ g }` (a 2D context on a 600×1000 unit canvas,
   feet at (300, 975)) and must draw with the LOCKED `characters/rick.js` renderer (`T.rick(g, outfit, opts)`).
   Working reference: `blender/test/story_test.js`.
3. **Be rendered through headless Blender 4.2+ EEVEE Next** for the PBR 3D sets, lighting presets, reflections, shadows and depth of field:
   ```bash
   python3 tools/build_toon.py projects/<slug>                 # toon.js = toonbase + rick.js + rick_ext.js + cast
   # stage the Blender web dir: blender/web/* + projects/<slug>/web/{story.js,toon.js}
   node blender/export.mjs <data_dir>                          # frames.json, cards/*.webp, tex/*.png (run from the dir holding web/)
   # build dense PBR sets in projects/<slug>/blender/d_sets.py (same `set` names + SET_X offsets as story.js)
   python3 blender/build.py <work>/scene.py projects/<slug>/blender/d_sets.py
   xvfb-run -a blender -b -P scene.py -- --data data --out frames --frames 0-N --engine EEVEE --samples 16 --resume
   ```
   Use `xvfb-run -a` whenever `$DISPLAY` is unset. `bash blender/test/run_test.sh <workdir> [frame]` is a known-good
   end-to-end example of exactly this flow.
4. **Be finished here, not handed off.** After the frames: optional subtle screen glow, captions (`tools/captions.py` → `.ass`),
   and the sound mix with ffmpeg, using the same filter chain as `blender/RENDER_BLENDER.bat` step 2.
   **Never stop at a Windows `RENDER.bat` / `RENDER_BLENDER.bat` handoff.** The .bat files are only for the user's own PC.
   Note: this overrides CLAUDE.md rule 6 ("render on the user's PC") for this environment.

The browser engine (`tools/render.mjs`, `kit/tools/render.mjs`) is for stills, previews and the motion-QA proxy only.
It never produces the final video.

## Quality gates (from CLAUDE.md / RULEBOOK.md, still mandatory)
- Show a design sheet for a NEW cast before building (never reuse characters).
- Check a still from the middle of every shot (`tools/sheet.py` contact sheet) before the full render — verify zero flat solid-color blockouts, grounded AO contact shadows, reflective glass with visible interiors, dense FG/MG/BG dressing, and at least one lighting/time-of-day shift.
- Before any full render: `python3 tools/study/qa_motion.py <preview.mp4>` must pass (a WORKBENCH-engine Blender proxy is fine).
- ElevenLabs (`tools/tts.py`): run without `--yes` first to show the credit cost, wait for the user's OK, then ONE take.
- Never commit API keys (`.env` is git-ignored). Never overwrite a previous render.

## Environment notes (verified)
- Python 3.10+, Node 18+ (22.6+ for setup.sh type stripping), FFmpeg, Blender 4.2+ are required.
- `pip install -r requirements.txt`. Keep PyAV below 16: newer PyAV breaks faster-whisper (`tools/timing.py` silently
  falls back to silence alignment).
- Playwright: a global install works: `ln -sfn "$(npm root -g)/playwright" node_modules/playwright` (or `npm i`).
- Blender 4.2 names EEVEE Next `BLENDER_EEVEE_NEXT`; `blender/parts/a_lib.py` targets `BLENDER_EEVEE_NEXT` first with `BLENDER_EEVEE` fallback for 4.3+/5.0, using zero deprecated 3.x/4.1 properties.
- Default render resolution is `720×1280` at `30 FPS` CFR (`1,050` frames for 35 s); for reference, an EEVEE Next `1080×1920` still with raytracing + AO rendered in ~1–3 minutes on CPU (seconds on GPU).
