# Blender stage (steps 6-7): semi-realistic PBR 3D sets + thick-outlined 2D cartoon characters (Blender 4.2+ EEVEE Next)

The browser engine plans every frame (camera path, where each character stands, which pose card it shows).
Blender 4.2+ EEVEE Next builds rich, beveled, procedurally shaded PBR 3D environments with `ShaderNodeAmbientOcclusion` contact shadows, hybrid Nishita + gradient skies, directional `SUN` shadows, reflective glass with visible recessed interiors, `AgX - Medium High Contrast` color management, and Compositor `FOG_GLOW` glare. Crisp thick-outlined 2D cartoon character cards (`characters/rick.js`) sit inside the world with subtle directional shading, opaque cast shadows, and grounded foot contact shadows.

## Files
- `parts/a_lib.py` Blender 4.2+ EEVEE Next setup (`BLENDER_EEVEE_NEXT`, zero deprecated 3.x/4.1 flags), AgX + Compositor `FOG_GLOW` glare & color grade, hybrid Nishita/gradient sky dome, lighting mood presets (`morning_crisp`, `golden_hour`, `moody_interior`), reusable procedural PBR material library (`mat_brick_wall`, `mat_brick_paver`, `mat_asphalt`, `mat_concrete`, `mat_stucco`, `mat_car_paint`, `mat_chrome`, `mat_painted_metal`, `mat_rubber_tire`, `mat_glass_reflective`, `mat_wood`, `mat_foliage`, `mat_fabric`, `mat_cloud`) with AO contact shadows, and beveled/lathe/blob/3D-font geometry helpers
- `parts/b_props.py` multi-part beveled PBR prop generators (cars with hollow interior seats, pillars, recessed reflective glass, wipers, mirrors, chrome trim, tires with hubcaps & valve stems; multi-story brick buildings with recessed windows, venetian blinds, concrete sills/lintels, awnings, readable 3D signboards; street dressing: herringbone sidewalks, segmented curbs, double-yellow roads, streetlamps, hydrants, street signs, benches, multi-branch layered trees, planters, bins, bistro sets, newsboxes, clouds; cutaway props: notebook, calendar, clock; glowing spotlight clue highlights)
- `parts/c_fx.py` 3D FX pool + directional `SUN`/fill/rim/`clue_spot` lighting rig + `apply_lighting_preset()`
- `parts/d_sets_example.py` **example sets** (dense sunlit brick urban street + moody detective study interior). Replace per project via `python3 blender/build.py out.py projects/<slug>/blender/d_sets.py`.
- `parts/e_cards_cam.py` grounded 2D cartoon character cards (crisp thick outlines, subtle directional shading, hard shadow-ray silhouettes, soft foot contact AO), tuned Camera DOF, and eased dolly/whip-zoom/orbit/cutaway camera rigs
- `parts/f_drive.py` per-frame driver: reads `data/frames.json`, applies set/per-frame/CLI `--mood` presets, clue spotlights, camera rigs, DOF, grounded character cards, renders, and mixes dissolves. Resumable.
- `build.py` joins `parts/*.py` into `scene.py`
- `export.mjs` + `web/` export your `story.js` from the browser: `frames.json`, character cards (`cards/*.webp`), textures (`tex/*.png`)

## Quick test (no story needed)
```bash
python3 blender/build.py
xvfb-run -a blender -b -P blender/scene.py -- --demo --out demo --engine EEVEE --samples 16
```
Renders showcase stills (`morning_crisp` street, `golden_hour` street with glowing clue, wide street, and `moody_interior` study) into `demo/`.

## CLI flags
- `--engine EEVEE|CYCLES|WORKBENCH` (default `EEVEE` → `BLENDER_EEVEE_NEXT` in Blender 4.2, `BLENDER_EEVEE` in 4.3+)
- `--mood morning_crisp|golden_hour|moody_interior` (optional lighting mood override)
- `--samples 16` (EEVEE TAA render samples)
- `--scale 1.0` (resolution multiplier on 720×1280 for `9:16` or 1280×720 for `16:9`)
- `--frames 0-1049` (default `1,050` frames = `35 s` at `30 FPS` CFR; target `33–37 s`, `~85–95` spoken words)
- `--dof 1|0` (Camera Depth of Field, default `1`)
- `--bloom 1|0` (Compositor `FOG_GLOW` glare, default `1`)
- `--ink 0.25` (world accent ink multiplier for legacy props; PBR props default to `ink=0`)
- `--resume` (skip already-rendered frames)

## Real video
1. Put your `story.js` (exports `TOTAL, SHOTS, XF, shotAt, camAt, dofAt, actorsAt`, each shot `{id, a, b, set}`) and the built `toon.js` in `web/`.
2. `node export.mjs data` (needs Node + `npm i playwright`).
3. Build your dense PBR sets in `projects/<slug>/blender/d_sets.py` with the same `set` names and X offsets as your story (at least one lighting/time-of-day shift).
4. `python3 blender/build.py scene.py projects/<slug>/blender/d_sets.py`, then run Blender (`--engine EEVEE --samples 16 --resume`).
5. Finish with ffmpeg (locked `30 FPS` CFR via `-framerate 30 ... -r 30 -fps_mode cfr`) + bold 1–2 word lower-safe-zone captions (`python3 tools/captions.py work/words.json captions.ass`) + sound mix.
