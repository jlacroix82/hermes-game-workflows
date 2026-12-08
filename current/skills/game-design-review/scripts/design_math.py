"""Calculate declared game-design models with no project or engine dependency."""

import argparse
from fractions import Fraction
import json
import math
from typing import NamedTuple


EMPTY_TIER_POLICIES = ("no-award", "reroll-tier", "all-eligible")


class Tier(NamedTuple):
    name: str
    weight: Fraction
    eligible: int


def streaks(size: int, hits: int, draws: int) -> dict:
    if size <= 0 or not 0 <= hits <= size or draws < 0:
        raise ValueError("Use a positive bag size, a hit count within that size, and nonnegative draws.")
    misses = size - hits
    maximum = 2 * misses if hits else None
    example = None
    if hits and misses:
        example = {
            "first_bag": [{"outcome": "hit", "count": hits}, {"outcome": "miss", "count": misses}],
            "next_bag": [{"outcome": "miss", "count": misses}, {"outcome": "hit", "count": hits}],
        }
    if hits == 0 or draws == 0:
        fresh = average = 1.0
    elif draws > 2 * misses:
        fresh = average = 0.0
    else:
        # Any same-length slice within a uniformly shuffled bag has these odds.
        within_bag = [1.0]
        for length in range(1, min(misses, draws) + 1):
            within_bag.append(within_bag[-1] * (misses - length + 1) / (size - length + 1))

        def miss_probability(length):
            return within_bag[length] if length < len(within_bag) else 0.0

        fresh = miss_probability(draws)
        inside = max(0, size - draws + 1) * fresh
        across_refills = math.fsum(
            miss_probability(remaining) * miss_probability(draws - remaining)
            for remaining in range(1, min(size, draws - 1) + 1)
        )
        # A window containing a complete bag with a hit contributes zero.
        average = (inside + across_refills) / size

    return {
        "bag_size": size,
        "hits_per_bag": hits,
        "draws": draws,
        "average_hit_probability": hits / size,
        "no_hit_independent": (misses / size) ** draws,
        "no_hit_fresh_bag": fresh,
        "no_hit_average_bag_slot": average,
        "max_consecutive_misses_across_refills": maximum,
        "max_drought_example": example,
    }


def rarity(tiers: list[Tier], empty_tier: str) -> dict:
    if empty_tier not in EMPTY_TIER_POLICIES:
        raise ValueError("Choose a supported empty-tier policy.")
    if len({tier.name for tier in tiers}) != len(tiers) or any(
        not tier.name.strip() or tier.weight < 0 or tier.eligible < 0 for tier in tiers
    ):
        raise ValueError("Use unique tier names, nonnegative weights, and nonnegative eligible counts.")
    total = sum((tier.weight for tier in tiers), Fraction(0))
    if total <= 0:
        raise ValueError("Supply at least one positive tier weight.")

    nominal = {tier.name: tier.weight / total for tier in tiers}
    delivered = {tier.name: nominal[tier.name] if tier.eligible else Fraction(0) for tier in tiers}
    blocked = 1 - sum(delivered.values())
    fallback = {}
    if empty_tier == "reroll-tier":
        fallback = delivered.copy()
    elif empty_tier == "all-eligible":
        fallback = {tier.name: Fraction(tier.eligible) for tier in tiers}
    fallback_total = sum(fallback.values())
    if blocked and fallback_total:
        for name, weight in fallback.items():
            delivered[name] += blocked * weight / fallback_total

    return {
        "empty_tier_policy": empty_tier,
        "tiers": {
            tier.name: {
                "eligible": tier.eligible,
                "nominal_probability": float(nominal[tier.name]),
                "delivered_probability": float(delivered[tier.name]),
            }
            for tier in tiers
        },
        "no_award_probability": float(1 - sum(delivered.values())),
    }


def armor(health: Fraction, hit: Fraction, rating: Fraction, scale: Fraction) -> dict:
    if health <= 0 or hit <= 0 or rating < 0 or scale <= 0:
        raise ValueError("Use positive health, hit and scale values, and a nonnegative armor rating.")
    mitigation = rating / (rating + scale)
    taken = hit * (1 - mitigation)
    return {
        "mitigation": float(mitigation),
        "damage_taken_per_hit": float(taken),
        "effective_health": float(health / (1 - mitigation)),
        "identical_hits_to_defeat": math.ceil(health / taken),
    }


def fraction_input(value: str) -> Fraction:
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as error:
        raise argparse.ArgumentTypeError("Use a finite decimal, integer or fraction.") from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    draw_parser = commands.add_parser("streaks", help="Compare independent rolls and shuffled bags.")
    draw_parser.add_argument("--size", type=int, required=True)
    draw_parser.add_argument("--hits", type=int, required=True)
    draw_parser.add_argument("--draws", type=int, required=True)

    rarity_parser = commands.add_parser("rarity", help="Calculate tier odds before and after eligibility.")
    rarity_parser.add_argument("--tier", action="append", nargs=3, required=True, metavar=("NAME", "WEIGHT", "COUNT"))
    rarity_parser.add_argument("--empty-tier", choices=EMPTY_TIER_POLICIES, required=True)

    armor_parser = commands.add_parser("armor", help="Calculate fixed-hit damage and effective health.")
    for parameter in ("health", "hit", "armor", "scale"):
        armor_parser.add_argument(f"--{parameter}", type=fraction_input, required=True)

    args = parser.parse_args()
    try:
        if args.command == "streaks":
            result = streaks(args.size, args.hits, args.draws)
        elif args.command == "rarity":
            tiers = [Tier(name, fraction_input(weight), int(count)) for name, weight, count in args.tier]
            result = rarity(tiers, args.empty_tier)
        else:
            result = armor(args.health, args.hit, args.armor, args.scale)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (ValueError, OverflowError, argparse.ArgumentTypeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
