# Authored sprite library from a 3D render worker

Route for replacing primitive procedural shapes with an authored asset family: parametric geometry rendered to RGBA sprites through one fixed camera and one lighting rig, post-processed to measured targets, then composited at true player size for review.

## 1. Fix the camera and prove which faces it sees

2:1 dimetric, orthographic, elevation 30 degrees from horizontal:

```python
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 7.6
cam.rotation_euler = (math.radians(60), 0.0, math.radians(135))  # X = 90 - elevation
cam.location = Vector(target) + (cam.matrix_world.to_3x3() @ Vector((0, 0, 1))) * 40
```

Before authoring detail, compute `view = -(R @ (0,0,1))` and name the visible walls. Azimuth 45 puts the camera in the (+X, -Y) quadrant and renders the +X and -Y faces, so a facade authored on +Y is invisible and every candidate reads as a blank back wall. Azimuth 135 puts it in (+X, +Y) and shows the hero pair. Put doors, awnings and signage on the visible faces.

Keep the camera setup and light rig in single reusable functions so every class and prop shares anchors and light direction.

## 2. Light for separation, then grade to target

- Warm key sun, energy ~4.5-5.2, colour ~(1.0, 0.88, 0.70), angle 2 degrees.
- Cool sky so shadows read blue: world ~(0.50, 0.58, 0.78) at ~0.5 strength.
- Cool area fill from the opposite side.
- A low warm bounce so shadowed facades are not dead grey.
- Cycles, 64-96 samples, denoised: real contact shadow and ambient occlusion. One sprite renders in seconds, so a 12-24 asset batch is cheap.

Raw renders land far below the reference on saturation (~25% vs ~42%). Grade per sprite in post, RGB only, never alpha:

```python
col = pygame.Color(r, g, b)
h, s, v, _ = col.hsva
col.hsva = (h, min(100.0, s * 1.38), clamp(50.0 + (v - 50.0) * 1.10), 100)
# then warm the highlights (+r, +g, -b above ~0.58 luma)
# and cool the shadows (+b below ~0.40 luma)
```

Bake what makes a sprite sit in a scene: a soft dark ellipse at its base (contact shadow) and a 1px lighter rim on top/left silhouette pixels. Detail density is scale dependent, so measure edge density at the size the game draws, not at render resolution.

## 3. One world scale for the family

Pick px-per-unit = render_px_per_unit x post_scale and apply it to every class. A 960px render height with ortho_scale 7.6 is ~126 px/unit; post scale 0.30 gives ~37.9 px/unit. Props rendered at ortho 2.6 (369 px/unit) need post scale ~0.103; a figure at ortho 1.3 needs ~0.051. Derive the factor mathematically.

Do not resize a sprite until it looks right in isolation. A 1.5 m "car" next to a 2.5 m door reads as a toy and the review blames the art instead of the number.

Sanity ratios at 37.9 px/unit: person ~26x34 px, car ~65x57, street lamp ~15x45, three-storey shop ~117x175.

## 4. Drive the render worker without a live session

A GPU workstation reached over SSH kills child processes on disconnect, so launch through a scheduled task and control it with files:

1. `scp` the generator script and a `.bat` to the worker.
2. Delete the status file BEFORE starting, then `schtasks /Run /TN <task>`.
3. Poll the status file. A `DONE` read within seconds of launch is usually the previous run's file: confirm with the output PNG mtime and log tail before trusting it.
4. Give the generator subset modes (`--props-only`, `--class X --variant N`) so a changed family re-renders alone instead of the whole library.
5. Keep the generator script plus one `.blend` as the editable master. Sprites are derivatives.

## 5. Composite at player size before integration

Build a throwaway harness that draws the shipped ground tiles, blits sprites with correct y-sort and anchors, and writes one 1280x720 frame. Label the banner as a direction preview, explicitly not an integration: it is the artifact that earns a usable art-direction verdict before any renderer work.

Vary footprint, height and palette across placements, and put props where they belong (clustered near cafes and market rows, vehicles on road tiles) instead of scattering them evenly.

Verify the harness actually draws what it claims. A dict keyed by `name.png` queried with `name` renders nothing, and the preview then reviews as "no props, sparse, sterile". Before acting on that verdict, count the draw calls or pixel-diff two builds.

## 6. Measure, then hand the decision back

Run the measurement harness over the reference's own art files and the candidate at matched size: mean luminance, mean saturation, coarse colour-class mass (warm/neutral/white/green/blue/dark), and edge density. These diagnose specific properties; they never establish quality.

Report the numbers with the matched captures, then let the owner choose direction. If the reference is a shipped product with a large authored library, say plainly that the remaining gap is art production, not more tuning of a primitive renderer.
