# Office-Drama Stick-Figure Template (from reference video)

Separate from all existing projects. Nothing in them was touched.

## Reference analysis (measured)
- Format: 720x1280 vertical (9:16), 30 fps, AAC audio, ~142 s long.
- ~40 hard cuts in 142 s, so a new shot about every 3.5 s. Cuts alternate between
  - wide two-shot (both characters, desk between them)
  - close/medium single of whoever is speaking
  - reaction shot of the listener (arms crossed, eyebrow raised)
- Locations: scene A = corner office (US flag, NYC skyline window, whiteboard,
  wood desk, tan sofa). Scene B = server room (racks, blue tile floor, double doors).
  The location changes once, at about 2/3 of the way through, with the story.
- Animation: limbs/eyes/mouth swap between a few poses per character (talk mouth open/closed,
  eyebrow up, arms crossed, shrug, point). Slow push-in/pan on the still. No walk cycles.
- Audio: one narrator/character voice track, mean level -32 dB, peak -12 dB. No music was measured as prominent.

## Style bible (apply to every video)
- Flat 2D cartoon: thick black outlines, round beige heads, big white eyes with brown pupils,
  thin black stick legs, simple solid-color torso and tie, soft cel shading, muted pastel backgrounds.
- Same animation filter on every video (locked). Only the narrative and (optionally) the font/colour theme changes.

## Text layers (fixed positions)
1. Hook title, top: white rounded box, black bold sans, 3 lines, centered, about y=90-235 px.
   Template text: `POV: {hook}`. Stays on screen for the whole video.
2. Word captions, lower-middle (about y=880 px): all caps, white with black outline, condensed bold font,
   2-4 words at a time, the currently spoken word highlighted with a pink/red box behind it.

## Characters (add as many as you like; each = a sheet in characters.json)
| id | role | look |
|---|---|---|
| EMP | protagonist | brown swoop hair, blue shirt, blue tie |
| BOSS | antagonist | short dark-grey hair, brown suit, tan shirt |
| SARAH | coworker | auburn hair in side bun, teal shirt, orange tie, blue eyes |
Rule: new characters only need `hair`, `outfit`, `eyes`, `voice`; all share the same body/face rig.

## Per-video variables (everything else stays fixed)
`hook`, `script` (lines with speaker + shot type + expression), `locations`, `voice per character`,
`caption highlight colour`, `font` (the "different font style per video"; the animation look stays the same).
See `video.example.json`.

## Pipeline (per video)
1. Write script into `video.json`.
2. Generate each shot image: character sheet + location + expression -> 720x1280 still, same prompt
   prefix (the style bible above) so the look never drifts.
3. Generate voice per line (distinct voice per character); get word timings.
4. Compose: stills with slow zoom, cuts on line boundaries, hook title box, word-highlight captions, voice.
5. Export 720x1280 MP4 and publish.

## Current build (code-drawn, free)

Sample output: `the-idea-thief.mp4` (48.5 s, 1080x1920, 30 fps, stereo).

Files:
- `video.json`: hook, characters, locations and the 15 script lines. Edit this for a new story.
- `voices_kokoro.py`: makes one voice per character with Kokoro (free, offline), writes `timings.json` and `voices_mix.wav`.
  Needs `pip install kokoro-onnx soundfile` and the model files `kokoro-v1.0.onnx` and `voices-v1.0.bin`
  from https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0 (set the `K=` path at the top).
- `ambience.py`: office/boardroom background sound plus the scene-change whoosh, mixed under the voices into `final_mix.wav`.
- `backgrounds.py`: the office and boardroom, drawn once and cached.
- `animate.py`: characters, walking, lip sync, camera, transitions, captions. Renders `output.mp4`.
- `render_animatic.py`: the first rough silent animatic (kept for reference).

Run order:
1. `python3 voices_kokoro.py`
2. `python3 ambience.py`
3. `python3 animate.py`

The per-line staging (shot, mood, gesture), speakers and walk blocking live in `animate.py` (`ST`, `SPK`, `draw_scene`).
Characters are entries in `CH` in `animate.py`.
