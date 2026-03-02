"""Analytics service for portfolio aggregation and analysis."""

from collections import defaultdict
from datetime import date
from statistics import mean, median, stdev

from sqlalchemy import distinct, func
from sqlalchemy.orm import Session

from contract_analytics.models.contract import Contract, ContractStatus
from contract_analytics.models.extracted_term import ExtractedTerm
from contract_analytics.models.playbook_target import PlaybookTarget


def get_portfolio_summary(
    db: Session,
    date_from: date | None = None,
    date_to: date | None = None,
) -> dict:
    """Compute portfolio-level summary statistics."""
    query = db.query(Contract)
    if date_from:
        query = query.filter(Contract.effective_date >= date_from)
    if date_to:
        query = query.filter(Contract.effective_date <= date_to)

    total = query.count()
    completed = query.filter(Contract.status == ContractStatus.COMPLETED).count()
    pending = query.filter(
        Contract.status.in_([ContractStatus.PENDING, ContractStatus.EXTRACTING])
    ).count()
    failed = query.filter(Contract.status == ContractStatus.FAILED).count()

    term_count = (
        db.query(func.count(ExtractedTerm.id))
        .join(Contract)
        .filter(Contract.status == ContractStatus.COMPLETED)
        .scalar()
        or 0
    )

    unique_cps = (
        db.query(func.count(distinct(Contract.counterparty_name)))
        .filter(Contract.counterparty_name.isnot(None))
        .scalar()
        or 0
    )

    value_stats = (
        db.query(
            func.sum(Contract.contract_value),
            func.avg(Contract.contract_value),
        )
        .filter(Contract.contract_value.isnot(None))
        .first()
    )

    date_range = (
        db.query(
            func.min(Contract.effective_date),
            func.max(Contract.effective_date),
        )
        .filter(Contract.effective_date.isnot(None))
        .first()
    )

    return {
        "total_contracts": total,
        "completed_extractions": completed,
        "pending_extractions": pending,
        "failed_extractions": failed,
        "total_terms_extracted": term_count,
        "unique_counterparties": unique_cps,
        "total_contract_value": value_stats[0] if value_stats else None,
        "avg_contract_value": value_stats[1] if value_stats else None,
        "date_range_start": date_range[0] if date_range else None,
        "date_range_end": date_range[1] if date_range else None,
    }


def get_term_distribution(
    db: Session,
    term_type: str,
    term_subtype: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> dict:
    """Get distribution of values for a given term type."""
    query = (
        db.query(ExtractedTerm)
        .join(Contract)
        .filter(
            ExtractedTerm.term_type == term_type,
            Contract.status == ContractStatus.COMPLETED,
        )
    )
    if term_subtype:
        query = query.filter(ExtractedTerm.term_subtype == term_subtype)
    if date_from:
        query = query.filter(Contract.effective_date >= date_from)
    if date_to:
        query = query.filter(Contract.effective_date <= date_to)

    terms = query.all()

    # Separate numeric and text-only terms
    numeric_entries = [
        (t.value_numeric, t.contract_id)
        for t in terms
        if t.value_numeric is not None
    ]
    values = [v for v, _ in numeric_entries]

    # Compute stats
    stats = {
        "min": min(values) if values else None,
        "max": max(values) if values else None,
        "mean": round(mean(values), 2) if values else None,
        "median": round(median(values), 2) if values else None,
        "count": len(values),
    }

    # Build buckets based on term type
    buckets = _build_buckets(numeric_entries, term_type)

    return {
        "term_type": term_type,
        "term_subtype": term_subtype,
        "total_contracts": len({t.contract_id for t in terms}),
        "buckets": buckets,
        "stats": stats,
    }


def _build_buckets(
    entries: list[tuple[float, int]], term_type: str
) -> list[dict]:
    """Group numeric values into buckets appropriate for the term type."""
    if not entries:
        return []

    # Define bucket ranges by term type
    bucket_ranges = _get_bucket_ranges(term_type)

    bucket_data: dict[str, list[int]] = defaultdict(list)
    for value, contract_id in entries:
        label = _assign_bucket(value, bucket_ranges)
        bucket_data[label].append(contract_id)

    total = len(entries)
    buckets = []
    for label, _ in bucket_ranges:
        if label in bucket_data:
            ids = bucket_data[label]
            buckets.append({
                "label": label,
                "count": len(ids),
                "percentage": round(len(ids) / total * 100, 1),
                "contract_ids": list(set(ids)),
            })
        else:
            buckets.append({
                "label": label,
                "count": 0,
                "percentage": 0.0,
                "contract_ids": [],
            })

    return buckets


def _get_bucket_ranges(term_type: str) -> list[tuple[str, tuple[float, float]]]:
    """Return (label, (min_inclusive, max_exclusive)) pairs for a term type."""
    if term_type == "liability_cap":
        return [
            ("$0 - $500K", (0, 500_000)),
            ("$500K - $1M", (500_000, 1_000_000)),
            ("$1M - $2M", (1_000_000, 2_000_000)),
            ("$2M - $5M", (2_000_000, 5_000_000)),
            ("$5M+", (5_000_000, float("inf"))),
        ]
    elif term_type == "payment_terms":
        return [
            ("Net 15 or less", (0, 16)),
            ("Net 30", (16, 31)),
            ("Net 45", (31, 46)),
            ("Net 60", (46, 61)),
            ("Net 60+", (61, float("inf"))),
        ]
    elif term_type == "warranty":
        return [
            ("0-30 days", (0, 1.1)),
            ("1-3 months", (1.1, 3.1)),
            ("3-6 months", (3.1, 6.1)),
            ("6-12 months", (6.1, 12.1)),
            ("12+ months", (12.1, float("inf"))),
        ]
    elif term_type == "termination":
        return [
            ("0-15 days", (0, 16)),
            ("16-30 days", (16, 31)),
            ("31-60 days", (31, 61)),
            ("61-90 days", (61, 91)),
            ("90+ days", (91, float("inf"))),
        ]
    elif term_type == "sla":
        return [
            ("< 99%", (0, 99)),
            ("99.0%", (99, 99.5)),
            ("99.5%", (99.5, 99.9)),
            ("99.9%", (99.9, 99.95)),
            ("99.95%+", (99.95, 100.1)),
        ]
    else:
        # Generic buckets
        return [
            ("Low", (0, 25)),
            ("Medium-Low", (25, 50)),
            ("Medium", (50, 75)),
            ("Medium-High", (75, 100)),
            ("High", (100, float("inf"))),
        ]


def _assign_bucket(
    value: float, ranges: list[tuple[str, tuple[float, float]]]
) -> str:
    """Assign a value to the appropriate bucket."""
    for label, (low, high) in ranges:
        if low <= value < high:
            return label
    # Fallback to last bucket
    return ranges[-1][0]


def get_term_trends(
    db: Session,
    term_type: str,
    term_subtype: str | None = None,
    granularity: str = "quarter",
) -> list[dict]:
    """Get how average term values have changed over time."""
    query = (
        db.query(Contract.effective_date, ExtractedTerm.value_numeric)
        .join(ExtractedTerm)
        .filter(
            ExtractedTerm.term_type == term_type,
            ExtractedTerm.value_numeric.isnot(None),
            Contract.effective_date.isnot(None),
            Contract.status == ContractStatus.COMPLETED,
        )
    )
    if term_subtype:
        query = query.filter(ExtractedTerm.term_subtype == term_subtype)

    results = query.all()

    # Group by period
    period_values: dict[str, list[float]] = defaultdict(list)
    for eff_date, value in results:
        period = _format_period(eff_date, granularity)
        period_values[period].append(value)

    # Build sorted data points
    data_points = []
    for period in sorted(period_values.keys()):
        vals = period_values[period]
        data_points.append({
            "period": period,
            "avg_value": round(mean(vals), 2),
            "min_value": min(vals),
            "max_value": max(vals),
            "count": len(vals),
        })

    return data_points


def _format_period(d: date, granularity: str) -> str:
    """Format a date into a period string based on granularity."""
    if granularity == "month":
        return d.strftime("%Y-%m")
    elif granularity == "quarter":
        quarter = (d.month - 1) // 3 + 1
        return f"{d.year}-Q{quarter}"
    else:  # year
        return str(d.year)


def get_counterparty_comparison(
    db: Session,
    term_type: str,
    term_subtype: str | None = None,
    counterparties: list[str] | None = None,
) -> list[dict]:
    """Compare term values across counterparties."""
    query = (
        db.query(Contract.counterparty_name, ExtractedTerm.value_numeric)
        .join(ExtractedTerm)
        .filter(
            ExtractedTerm.term_type == term_type,
            ExtractedTerm.value_numeric.isnot(None),
            Contract.counterparty_name.isnot(None),
            Contract.status == ContractStatus.COMPLETED,
        )
    )
    if term_subtype:
        query = query.filter(ExtractedTerm.term_subtype == term_subtype)
    if counterparties:
        query = query.filter(Contract.counterparty_name.in_(counterparties))

    results = query.all()

    # Group by counterparty
    cp_values: dict[str, list[float]] = defaultdict(list)
    for cp_name, value in results:
        cp_values[cp_name].append(value)

    summaries = []
    for cp_name in sorted(cp_values.keys()):
        vals = cp_values[cp_name]
        summaries.append({
            "counterparty": cp_name,
            "avg_value": round(mean(vals), 2),
            "min_value": min(vals),
            "max_value": max(vals),
            "count": len(vals),
            "values": vals,
        })

    return summaries


def get_playbook_deviations(
    db: Session,
    term_type: str | None = None,
) -> dict:
    """Compare extracted terms against playbook targets."""
    targets_query = db.query(PlaybookTarget)
    if term_type:
        targets_query = targets_query.filter(PlaybookTarget.term_type == term_type)
    targets = targets_query.all()

    deviations = []
    in_compliance = 0
    out_of_compliance = 0

    for target in targets:
        terms_query = (
            db.query(ExtractedTerm, Contract.counterparty_name)
            .join(Contract)
            .filter(
                ExtractedTerm.term_type == target.term_type,
                Contract.status == ContractStatus.COMPLETED,
            )
        )
        if target.term_subtype:
            terms_query = terms_query.filter(
                ExtractedTerm.term_subtype == target.term_subtype
            )

        for term, counterparty in terms_query.all():
            compliant = _evaluate_compliance(term, target)
            deviation_pct = _compute_deviation_pct(term.value_numeric, target)

            if compliant:
                in_compliance += 1
            else:
                out_of_compliance += 1

            deviations.append({
                "contract_id": term.contract_id,
                "counterparty": counterparty,
                "term_type": term.term_type,
                "term_subtype": term.term_subtype,
                "actual_value": term.value_numeric,
                "actual_text": term.value_text,
                "target_value": target.target_value_numeric,
                "target_text": target.target_value_text,
                "deviation_pct": deviation_pct,
                "direction": target.direction,
                "in_compliance": compliant,
            })

    total = in_compliance + out_of_compliance
    return {
        "term_type": term_type,
        "total_terms_evaluated": total,
        "in_compliance_count": in_compliance,
        "out_of_compliance_count": out_of_compliance,
        "compliance_rate": round(in_compliance / total * 100, 1) if total else 0.0,
        "deviations": deviations,
    }


def _evaluate_compliance(term: ExtractedTerm, target: PlaybookTarget) -> bool:
    """Check whether an extracted term is in compliance with a target."""
    if term.value_numeric is None or target.target_value_numeric is None:
        # Can't evaluate numerically; treat as non-compliant
        return False

    actual = term.value_numeric
    target_val = target.target_value_numeric

    if target.direction == "at_or_below":
        return actual <= target_val
    elif target.direction == "at_or_above":
        return actual >= target_val
    elif target.direction == "exact":
        return actual == target_val
    elif target.direction == "range":
        max_val = target.target_max_numeric or target_val
        return target_val <= actual <= max_val
    return False


def _compute_deviation_pct(
    actual: float | None, target: PlaybookTarget
) -> float | None:
    """Compute percentage deviation from target."""
    if actual is None or target.target_value_numeric is None:
        return None
    if target.target_value_numeric == 0:
        return None
    return round(
        (actual - target.target_value_numeric) / target.target_value_numeric * 100, 1
    )
