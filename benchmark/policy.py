"""Evaluate the published handling policy on complete case attributes."""


OUTCOMES = ("eligible_fast_track", "appraisal_required")
LOW_SEVERITIES = ("Trivial Damage", "Minor Damage")


def amount_basis(config, row):
    extent = config["reference_extent_by_severity"][row["incident_severity"]]
    return config["amounts"]["median_by_extent"][extent]


def evaluate(config, row, extent, angle, quality, amount):
    severity = row["incident_severity"]
    incident = row["incident_type"]
    expected_angle = config["collision_to_angle"][row["collision_type"]]
    amounts = config["amounts"]
    fired = {
        "photo_unusable": quality == "severe",
        "theft_unverifiable": incident == "Vehicle Theft",
        "total_loss_valuation": severity == "Total Loss",
        "severity_overclaim": severity == "Major Damage" and extent == "localized",
        "angle_mismatch": expected_angle is not None and expected_angle != angle,
        "amount_inflated": amount / amount_basis(config, row) > amounts["inflation_detect_ratio"],
        "scope_review": severity in LOW_SEVERITIES and extent == "extensive",
        "liability_unclear": (
            incident == "Multi-vehicle Collision" and row["police_report_available"] == "?"
        ),
    }
    triggers = [reason for reason in config["rule_precedence"] if fired.get(reason)]
    if triggers:
        return triggers[0], triggers

    eligible = (
        severity in LOW_SEVERITIES
        and extent in config["severity_compatible_extent"][severity]
        and amount <= amounts["fast_track_limit"]
        and amount >= int(row["policy_deductable"]) + amounts["min_margin_over_deductible"]
    )
    return (OUTCOMES[0] if eligible else OUTCOMES[1]), []
