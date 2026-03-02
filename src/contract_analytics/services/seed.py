"""Seed default playbook targets."""

from sqlalchemy.orm import Session

from contract_analytics.models.playbook_target import PlaybookTarget

DEFAULT_PLAYBOOK_TARGETS = [
    {
        "term_type": "liability_cap",
        "term_subtype": "absolute_cap",
        "target_value_text": "$1,000,000 or 1x annual contract value",
        "target_value_numeric": 1_000_000,
        "target_value_unit": "usd",
        "direction": "at_or_below",
        "description": "Target liability cap at or below $1M or 1x ACV",
    },
    {
        "term_type": "payment_terms",
        "term_subtype": "net_days",
        "target_value_text": "Net 30",
        "target_value_numeric": 30,
        "target_value_unit": "days",
        "direction": "at_or_below",
        "description": "Target payment terms at Net 30 or better",
    },
    {
        "term_type": "warranty",
        "term_subtype": "warranty_period",
        "target_value_text": "12 months",
        "target_value_numeric": 12,
        "target_value_unit": "months",
        "direction": "at_or_above",
        "description": "Target warranty period of at least 12 months",
    },
    {
        "term_type": "termination",
        "term_subtype": "notice_period",
        "target_value_text": "30 days",
        "target_value_numeric": 30,
        "target_value_unit": "days",
        "direction": "at_or_below",
        "description": "Termination notice period no more than 30 days",
    },
    {
        "term_type": "sla",
        "term_subtype": "uptime_sla",
        "target_value_text": "99.9%",
        "target_value_numeric": 99.9,
        "target_value_unit": "percent",
        "direction": "at_or_above",
        "description": "SLA uptime at or above 99.9%",
    },
]


def seed_default_targets(db: Session) -> int:
    """Seed default playbook targets if none exist.

    Returns the number of targets created.
    """
    existing = db.query(PlaybookTarget).count()
    if existing > 0:
        return 0

    created = 0
    for target_data in DEFAULT_PLAYBOOK_TARGETS:
        target = PlaybookTarget(**target_data)
        db.add(target)
        created += 1

    db.commit()
    return created
