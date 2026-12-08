# Balance and rewards

## Choose the outcome players should experience

Identify the intended frequency, spacing or tradeoff first. Example outcomes include a visible improvement after an upgrade, occasional surprise from a rare offer, and a predictable limit on how long a player can wait for a required resource. Compare both ordinary and extreme loadouts. Measure the outcomes a player actually encounters, including dry spells, unavailable choices, the cost of recovery and visible payout. Match initial state and rules, and track any advantages introduced by a tutorial or other special mode.

## Review chance and dry spells

- Independent draws with success probability `p` have a no-success probability of `(1 - p)^n` over `n` draws. Each draw starts with the same odds under this model.
- In a shuffled bag, draw without replacement and independently reshuffle a fresh bag after exhaustion. The success share per complete bag is fixed. Conditional odds depend on the remaining contents. With at least one hit per bag, the maximum drought is twice that bag's miss count. A complete first bag can draw all its hits followed by all its misses. The next complete bag can draw all its misses followed by all its hits. Count the misses from the end of the first bag through the beginning of the second using the actual counts for this design.
- If the game needs a stricter dry-spell limit at the same average rate, compare a deliberately constrained shuffle across the refill with a calibrated guarantee. Recheck long-run frequency, waiting-time tails and predictable slots. The calculator models complete, independently shuffled bags.
- Compare the mean and the waiting-time distribution at the point where a player actually encounters the system. Include initial and depleted pools, refill boundaries and ordinary saves and reloads. For stateful odds, keep the intended state and algorithm version across reloads when the contract calls for it. Exercise visible, delivered rewards separately from raw random draws.
- Keep wagers, ordinary dice, tutorial fixtures and any reward smoothing governed by their approved rules. Proposals that change those rules need an explicit decision, an explanation of the new odds where relevant, and version compatibility.

Explore shuffled bags and other situational options in [Wyatt Cheng's four ways to control randomness](https://www.youtube.com/watch?v=AYOzD0Sxt4A) and [his marble-bag demonstration](https://www.youtube.com/watch?v=mKVGrWrEqLQ).

## Calculate visible rarity

Choose the rarity tier with its explicit probability, then select an eligible item inside that tier. State the policy for an empty tier or exhausted pool. A retry among available tiers, a roll with no award, and a fallback across eligible items produce different visible drop rates. When using sequential decisions, distinguish a conditional chance from the overall chance. A 65% common draw followed by an 80% uncommon chance on the remaining roll gives 28% uncommon and 7% rare before fallback.

For existing games, read the actual offer or grant path. Record nominal and displayed or delivered odds after eligibility, progression, stock history, filters, guarantees and repeat suppression. Check when the probability is consumed, including rejected or canceled actions, then repeat with a new item in the same tier and with an empty tier. For reordered or multiple offers, exercise the real sequence and record the slot or event measured.

## Use armor as a chosen curve

With nonnegative armor `A` and positive scale `K`, `A / (A + K)` is a possible fractional reduction. At fixed health `H` and raw hit size `D`, damage after reduction is `D * K / (A + K)`, and effective health is `H * (1 + A / K)`. At positive reference armor and target reduction `m` between zero and one, choose `K = A * (1 - m) / m`. The integer number of identical hits to defeat rounds up. Check real game damage ordering, minimum hits, caps, healing, armor penetration and rounding before converting that curve into player-facing results.

## Run a small calculation

From the skill directory, use a standard Python 3.10 or later interpreter. The calculator represents the stated model and emits JSON fractions of one as probabilities. Exercise the game's actual reward path for release claims.

```console
python3 scripts/design_math.py streaks --size 8 --hits 2 --draws 4
python3 scripts/design_math.py rarity --tier common 65 6 --tier uncommon 28 2 --tier rare 7 0 --empty-tier all-eligible
python3 scripts/design_math.py armor --health 100 --hit 30 --armor 100 --scale 200
```

The streaks command compares a fixed window starting in a fresh bag, a window averaged over equally likely starting slots, and a window of independent draws at the same average rate. For a mixed bag it also prints two legal adjacent bags that exhibit the maximum drought, with each repeated outcome shown as a count. The rarity command covers one draw with the supplied eligibility counts. Its all-eligible fallback samples eligible items uniformly. The armor result uses fixed inputs and no game-specific rounding before the final hit count.
