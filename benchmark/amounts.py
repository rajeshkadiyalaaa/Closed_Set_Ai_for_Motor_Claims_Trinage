"""Draw repair amounts from the reported severity's reference median."""

from math import exp

from policy import amount_basis


def draw_amount(config, row, inflated, rng):
    rules = config["amounts"]
    basis = amount_basis(config, row)
    minimum = int(row["policy_deductable"]) + rules["min_margin_over_deductible"]
    step = rules["round_to"]
    lo, hi = rules["normal_clip_ratio"]
    for _ in range(1 + rules["max_redraws"]):
        if inflated:
            factor = float(rng.uniform(*rules["inflation_factor_range"]))
            ratio = factor
        else:
            factor = None
            ratio = max(lo, min(hi, exp(rng.normal(0, rules["lognormal_sigma"]))))
        amount = round(basis * ratio / step) * step
        if amount >= minimum:
            return amount, factor
    return None
