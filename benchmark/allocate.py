"""Fill the reason quotas from seeded claim rows and image pools."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from math import ceil

from amounts import draw_amount
from image_facts import ImageFacts
from policy import OUTCOMES, amount_basis, evaluate


FAST_TRACK, APPRAISAL = OUTCOMES
UNUSABLE = "photo_unusable"
ANGLE_MISMATCH = "angle_mismatch"


def row_eligible(row, rule):
    incident = row["incident_type"]
    unknown_liability = incident == "Multi-vehicle Collision" and row["police_report_available"] == "?"
    return (
        ("severity" not in rule or row["incident_severity"] in rule["severity"])
        and ("incident_type" not in rule or incident in rule["incident_type"])
        and (not rule.get("exclude_theft") or incident != "Vehicle Theft")
        and (not rule.get("exclude_multi_vehicle_police_unknown") or not unknown_liability)
        and (not rule.get("require_multi_vehicle_police_unknown") or unknown_liability)
        and (not rule.get("collision_known") or row["collision_type"] != "?")
    )


@dataclass
class Case:
    claim_index: int
    claim_use_index: int
    image: ImageFacts
    amount: int
    inflation_factor: float | None
    reason: str
    base_reason: str | None
    quality: str


@dataclass(frozen=True)
class Quota:
    reason: str
    count: int
    base_reason: str | None = None

    @property
    def design(self):
        return self.base_reason or self.reason

    @property
    def name(self):
        return f"{self.reason} (clear base {self.base_reason})" if self.base_reason else self.reason


def candidate_buckets(config, row, design, buckets):
    """Combine the single-trigger policy with the pairing restrictions in spec section 7."""
    severity = row["incident_severity"]
    if design == APPRAISAL and severity != "Major Damage":
        return ()

    basis = amount_basis(config, row)
    amounts = config["amounts"]
    ratio = amounts["inflation_factor_range"][0] if design == "amount_inflated" else 1
    representative_amount = max(basis * ratio, row["policy_deductable"] + amounts["min_margin_over_deductible"])
    compatible = config["severity_compatible_extent"][severity]
    matching = config["collision_to_angle"][row["collision_type"]]
    expected = [] if design in OUTCOMES else [design]
    result = []
    for extent, angle in buckets:
        if design in (ANGLE_MISMATCH, "amount_inflated", "theft_unverifiable", "liability_unclear") and extent not in compatible:
            continue
        if design in ("total_loss_valuation", APPRAISAL) and extent != "extensive":
            continue
        if design in ("severity_overclaim", "total_loss_valuation", "liability_unclear", APPRAISAL) and angle != matching:
            continue
        if evaluate(config, row, extent, angle, "clear", representative_amount) == (design, expected):
            result.append((extent, angle))
    return tuple(result)


def make_quotas(config):
    quotas = []
    for reason, count in config["reason_targets"].items():
        if reason == UNUSABLE:
            minimum = ceil(count * config["min_photo_unusable_otherwise_approvable"])
            quotas.extend((Quota(reason, minimum, FAST_TRACK), Quota(reason, count - minimum, APPRAISAL)))
        else:
            quotas.append(Quota(reason, count))
    return quotas


def available_capacity(candidates, remaining, pools):
    buckets = set()
    row_uses = 0
    for index, options in candidates:
        available = [key for key in options if pools[key]]
        if remaining[index] and available:
            row_uses += remaining[index]
            buckets.update(available)
    return row_uses, sum(len(pools[key]) for key in sorted(buckets))


def allocate(config, claims, images, rng):
    pools = defaultdict(list)
    ranks = {}
    for rank, index in enumerate(rng.permutation(len(images))):
        image = images[index]
        pools[image.extent, image.angle].append(image)
        ranks[image.path] = rank
    for pool in pools.values():
        pool.reverse()

    size = config["size"]
    remaining = [size["max_uses_per_claim_row"]] * len(claims)
    uses = Counter()
    first_reason = {}
    quotas = make_quotas(config)
    buckets = sorted(pools)
    candidates = {}
    eligible = {
        reason: [i for i, row in enumerate(claims) if row_eligible(row, rule)]
        for reason, rule in config["row_eligibility"].items()
    }
    compatible_by_reason = defaultdict(dict)
    for quota in quotas:
        rows = []
        for index in rng.permutation(eligible[quota.reason]):
            index = int(index)
            options = candidate_buckets(config, claims[index], quota.design, buckets)
            if options:
                rows.append((index, options))
                compatible_by_reason[quota.reason].setdefault(index, []).extend(options)
        if quota.design == ANGLE_MISMATCH:
            rows.sort(key=lambda pair: claims[pair[0]]["incident_severity"] != "Major Damage")
        candidates[quota] = rows

    cases = []
    counts = Counter()
    failed_draws = defaultdict(set)

    def fill(quota, rows, use_index):
        for index, options in rows:
            if counts[quota] == quota.count:
                break
            if uses[index] != use_index - 1 or not remaining[index] or index in failed_draws[quota]:
                continue
            available = [key for key in options if pools[key]]
            if not available:
                continue
            # Protect rear-facing capacity and localized photos that have no substitute.
            bucket = min(available, key=lambda key: (
                key[1] == "rear", key[0] == "localized", ranks[pools[key][-1].path]
            ))
            row = claims[index]
            draw = draw_amount(config, row, quota.design == "amount_inflated", rng)
            if draw is None:
                failed_draws[quota].add(index)
                continue
            amount, factor = draw
            image = pools[bucket][-1]
            quality = "severe" if quota.reason == UNUSABLE else "clear"
            reason, _ = evaluate(config, row, image.extent, image.angle, quality, amount)
            if reason != quota.reason:
                failed_draws[quota].add(index)
                continue
            first_reason.setdefault(index, quota.reason)
            uses[index] += 1
            remaining[index] -= 1
            pools[bucket].pop()
            cases.append(Case(
                index, uses[index], image, amount, factor, quota.reason, quota.base_reason, quality
            ))
            counts[quota] += 1

    deferred = []
    while quotas:
        capacity = {
            quota: available_capacity(candidates[quota], remaining, pools) for quota in quotas
        }
        # Give major-damage audits first access to their rows before appraisal,
        # and draw from the reserved fast-track pool after competing quotas.
        quota = min(quotas, key=lambda q: (
            q.reason == FAST_TRACK, q.reason == APPRAISAL, min(capacity[q]) / max(1, q.count),
        ))
        quotas.remove(quota)
        fill(quota, candidates[quota], use_index=1)
        if counts[quota] < quota.count:
            deferred.append(quota)

    for quota in deferred:
        unused = [index for index in eligible[quota.reason] if not uses[index]]
        compatible = compatible_by_reason[quota.reason]
        pairable = sum(any(pools[key] for key in compatible.get(index, ())) for index in unused)
        if size["reuse_only_after_eligible_rows_exhausted"] and (
            pairable or len(unused) > size["max_unused_eligible_rows_when_reusing"]
        ):
            raise RuntimeError(
                f"Quota {quota.name}: placed {counts[quota]}/{quota.count}. "
                f"Reuse blocked by {len(unused)} unused eligible rows, {pairable} still pairable."
            )
        reuse_rows = sorted(
            candidates[quota], key=lambda pair: first_reason.get(pair[0]) == quota.reason
        )
        fill(quota, reuse_rows, use_index=2)
        if counts[quota] < quota.count:
            row_uses, photo_count = available_capacity(candidates[quota], remaining, pools)
            raise RuntimeError(
                f"Quota {quota.name}: placed {counts[quota]}/{quota.count}. Exhausted compatible "
                f"pairs ({row_uses} remaining candidate row uses, {photo_count} candidate "
                f"images, {len(failed_draws[quota])} rows skipped for amount draws)."
            )
    if len(uses) < size["min_unique_claim_rows"]:
        raise RuntimeError(f"Placed only {len(uses)} distinct claim rows, need {size['min_unique_claim_rows']}.")
    return cases


def validate_case(config, row, case):
    image = case.image
    reason, rules = evaluate(config, row, image.extent, image.angle, case.quality, case.amount)
    expected = [] if case.reason in OUTCOMES else [case.reason]
    if (reason, rules) != (case.reason, expected):
        raise RuntimeError(
            f"Row {case.claim_index} and image {image.path.name} were allocated for "
            f"{case.reason}, but policy returned {reason} with triggers {rules}."
        )
    if case.base_reason is not None:
        result = evaluate(config, row, image.extent, image.angle, "clear", case.amount)
        if result != (case.base_reason, []):
            raise RuntimeError(
                f"Row {case.claim_index} has clear-photo outcome {result}, expected {case.base_reason}."
            )
    return rules
