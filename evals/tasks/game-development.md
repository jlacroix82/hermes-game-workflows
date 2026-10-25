# Development task: complete JSON game contract

Implement a command that reads **one JSON request from stdin**, writes **one JSON response to stdout**, then exits zero. Diagnostics belong on stderr. No reference implementation or evaluator-only file is needed to understand this task. Machine-readable shapes and original public examples are in [the protocol schema](../protocol/schema.json) and [public examples](../protocol/examples.json).

## Request, response and session ownership

The literal request fields are:

```json
{"kind":"game","mode":"puzzle","save":{"schema_version":1,"lifetime":{"runs":0,"wins":0,"damage_dealt":0}},"actions":[{"type":"start"}]}
```

`mode` is exactly `puzzle`, `action` or `management`. Optional `save` and `actions` default to `{}` and `[]`. Every action uses **`type`**, such as `{"type":"haul","id":"order-17"}`; there is no `action.action` discriminator. Process the array in order. Unknown action types and actions belonging only to another mode do nothing.

Return exactly `state` and `save`:

```json
{"state":{"mode":"puzzle","phase":"title","feedback":"Ready"},"save":{"schema_version":1,"lifetime":{"runs":0,"wins":0,"damage_dealt":0}}}
```

**Each request starts a fresh session at `title`.** At initial title, `state` has only `mode`, `phase` and `feedback`. Do not restore gameplay/session fields from `save`, and do not invent a saved-session format. An unknown saved `session` field must be preserved as data but must not resume the game. Loading lifetime records does not begin a run.

`save` is a deep-preserved copy of the input. Add **`schema_version: 1`** only when absent; the field is not named `schema`. Preserve an existing version verbatim, including a future version. Add missing `lifetime` and missing `runs`, `wins`, `damage_dealt` counters with zero. Preserve unknown root/nested fields, arrays, lifetime extensions and settings. Do not flatten lifetime counters into state, reset them on loss/new run, or discard unknowns on reload. Known lifetime counters in these trusted requests are nonnegative integers; corrupt-save migration is outside this task.

## Common actions and phases

| `action.type` | Behavior |
| --- | --- |
| `start` | If phase is **not** `playing`, reset that mode's session fields below, set phase `playing`/feedback `Started`, and increment `save.lifetime.runs` once. This includes a deliberate start from `paused`, `won` or `lost`. |
| `start` while already `playing` | Ignore completely: no reset, counter increment or feedback change. |
| `title` | Set phase `title` and feedback `Ready`; retain existing mode-specific fields and lifetime records. In action mode also clear `held`. A later `start` resets session fields. |
| Ordinary gameplay outside `playing` | Ignore, except action-mode pause/focus rules below. In particular, `reset` cannot escape `won`/`lost`. |

A win sets **`phase: "won"`**, **`feedback: "Complete"`**, and increments lifetime wins exactly once. A loss sets **`phase: "lost"`** and its mode's loss feedback. Results do **not** automatically return to title. Mode-specific state fields remain present. Later gameplay input is ignored until explicit `start` or `title`; records remain preserved.

## Puzzle mode

On start, state is exactly:

```json
{"mode":"puzzle","phase":"playing","feedback":"Started","positions":[[0,0],[0,2]],"moves":0,"limit":5}
```

Coordinates are `[x,y]`, x right/y down, each in 0–2. The blocked cell is `[1,1]`. Both pieces share each move.

| Action | Playing behavior |
| --- | --- |
| `{"type":"move","dx":1,"dy":0}` | dx/dy default zero. Require integers with `abs(dx)+abs(dy)==1`; otherwise keep pieces/moves and set `Invalid direction`. |
| Valid unit move | Compute both destinations first. If **either** is outside the board or blocked, move neither, spend no turn and set `Blocked`. Otherwise move both, increment `moves` once, and set `Moved`. |
| `{"type":"reset"}` | Restore positions to `[[0,0],[0,2]]`, moves zero, limit 5, feedback `Reset`. Do not increment lifetime runs/wins. |

After an accepted move, positions `[[2,0],[2,2]]` win **before** checking the limit. Otherwise, moves >= limit loses with `No moves left`. Reset is ignored outside puzzle-playing and in other modes. The pair never splits when only one destination is legal.

## Action mode

On start, state is exactly:

```json
{"mode":"action","phase":"playing","feedback":"Started","position":[0.0,0.0],"held":[],"seconds":0.0,"health":10,"score":0}
```

| Action | Behavior |
| --- | --- |
| `{"type":"input","keys":["left","veil"]}` | Only playing: replace held with sorted, deduplicated allowed keys: left/right/up/down/veil. Missing keys defaults `[]`; unrecognized strings are ignored. Veil is held state only, with no speed/score effect. |
| `{"type":"tick","dt":0.1}` | Only playing: clamp dt to `[0,0.25]` (default zero). Compute x=right-left, y=down-up; normalize a nonzero vector; move at 4 units/second; clamp each position axis to `[-2,2]`; add clamped dt to seconds. Opposite keys cancel; diagonals have the same total speed. |
| `{"type":"pause"}` | Playing → paused/`Paused`; paused → playing/`Resumed`. Clear held on either transition. Other phases ignore it. |
| `{"type":"focus_lost"}` | Playing → paused/`Paused`, clear held. Already paused remains paused. Never resumes; other phases ignore it. |
| `{"type":"collect"}` | Only playing: increment score once. Score 3 wins and clears held. This represents a contact event; no contact detection is required in this protocol. |
| `{"type":"strike","amount":4}` | Only playing: add amount clamped to integer `[0,100]` to `save.lifetime.damage_dealt`. Default zero. Do not change health or score. |
| `{"type":"hit","amount":4}` | Only playing: subtract nonnegative integer amount (default zero) from health, floor at zero. Zero loses with `Hull exhausted` and clears held. |

Input, ticks, nonwinning collection, strikes and nonfatal hits do not change feedback. Paused input/ticks do not change held keys, movement, time, health, score or records. Resume clears old keys, so movement requires a fresh input action.

## Management mode

On start, state is exactly; resources are **nested**, not flattened:

```json
{"mode":"management","phase":"playing","feedback":"Started","resources":{"fuel":5,"lift":2,"credits":0},"day":1,"day_limit":3,"target":5,"processed":[]}
```

`state.resources.fuel/lift/credits` are session resources. `state.processed` is the array of accepted action IDs in acceptance order. Lifetime counters belong in the separate save.

| Action | Playing behavior |
| --- | --- |
| `{"type":"haul","id":"order-17"}` | Require 2 fuel **and** 1 lift before changing either. If affordable, atomically spend both and gain 3 credits. |
| `{"type":"rest","id":"rest-17"}` | Gain 1 fuel capped at 8 and 1 lift capped at 4. This still commits the ID once when at the caps. |
| Missing/empty haul/rest ID | No resources/processed changes. Feedback `Action ID required`. Trusted nonempty IDs are strings. |
| Previously accepted ID | No resources/processed changes. Feedback `Already applied`. IDs are shared across haul/rest in the run. |
| Unaffordable haul | Spend nothing and **do not append its ID**. Feedback `Insufficient resources`. After resting, retry the same previously rejected ID; it must succeed if both costs are affordable. |
| Accepted haul/rest | Append ID once, feedback `Applied`. Do not advance day or win yet, even if credits reached target. |
| `{"type":"end_day"}` | Check credits first: credits >= target wins. Otherwise day >= day_limit loses with `Contract expired`. Otherwise increment day once and set `Next day`. |

End day does not change resources/processed IDs. Terminal gameplay is ignored. An explicit start begins a new run with fresh resources/day/IDs while retaining the entire lifetime save.

## Boundary

These are trusted synthetic task inputs. Implement the specified protocol rather than a new design, automatic resume system or store API. Real hostile/corrupt saves, journal size budgets, cloud conflicts, visual quality and device/store acceptance need separate production gates.
