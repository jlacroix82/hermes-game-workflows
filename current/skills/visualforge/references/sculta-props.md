# Sculta for dimensioned props

Consider Sculta (formerly Forma) for parts driven by dimensions such as railings,
doors, machinery and modular fixtures. Preserve the editable recipe and pin the
tool version. Specify units, axes, origin, dimensions, contact points and intended
clearances. Use strict geometry evaluation and inspect named parts, clearances
and CPU previews before exporting the complete assembly to GLB.

Qualify one prop in the target engine. Check scale, orientation, pivot, materials,
collision and appearance at gameplay size. Keep rigged or textured masters in
their existing DCC workflow. Check the supported round-trip fields before
reprocessing a GLB with textures, skins or animation. Treat the GPL-licensed
tool as an authoring dependency and review its terms before distributing it.

On x213, Sculta WASM 0.4.6 processed the saved Forma hockey-goal recipe with 23
named parts and 1,344 triangles. Two fresh instances returned identical outputs.
The PNGs matched the Forma 0.4.5 trial, while the GLB hash changed. The trial
covered geometry export and CPU previews. Target-engine import is a separate check.

[Upstream format reference](https://github.com/wrong-nebula/sculta/blob/c2d1aa94b5be42c4445678d0114efd30eaaed51a/docs/reference/language-and-formats.md)
