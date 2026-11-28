"""Assign whole source-row groups while targeting split, label, and reason totals."""

from collections import Counter, defaultdict


def assign_splits(config, cases, rng):
    groups = defaultdict(list)
    for case in cases:
        groups[case.claim_index].append(case)

    row_ids = sorted(groups)
    shuffled = [groups[row_ids[index]] for index in rng.permutation(len(row_ids))]
    shuffled.sort(key=len, reverse=True)

    fractions = config["splits"]["fractions"]
    labels = config["reason_to_label"]
    assignments = {name: [] for name in fractions}
    label_counts = {name: Counter() for name in fractions}
    reason_counts = {name: Counter() for name in fractions}

    def gain(current, increment, target):
        # Reduction in squared distance divided by the target size.
        return increment * (2 * (target - current) - increment) / target

    for group in shuffled:
        group_labels = Counter(labels[case.reason] for case in group)
        group_reasons = Counter(case.reason for case in group)

        def score(split):
            frac = fractions[split]
            split_gain = gain(len(assignments[split]), len(group), len(cases) * frac)
            label_gain = sum(
                gain(label_counts[split][label], count, config["class_targets"][label] * frac)
                for label, count in group_labels.items()
            )
            reason_gain = sum(
                gain(reason_counts[split][reason], count, config["reason_targets"][reason] * frac)
                for reason, count in group_reasons.items()
            )
            return split_gain + label_gain + 0.25 * reason_gain

        split = max(fractions, key=score)
        assignments[split].extend(group)
        label_counts[split].update(group_labels)
        reason_counts[split].update(group_reasons)

    return [
        (split, rows[index])
        for split, rows in assignments.items()
        for index in rng.permutation(len(rows))
    ]
