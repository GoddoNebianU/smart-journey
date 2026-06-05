"""Aggregate raw behavior xlsx into per-attraction statistics JSON.

Reads data/processed/景点景区旅游数据行为分析数据.xlsx,
produces data/behavior_stats.json with aggregated metrics.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, quantiles

from openpyxl import load_workbook


def load_raw(path: str) -> list[dict]:
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb.active
    if ws is None:
        wb.close()
        return []
    rows_iter = ws.iter_rows(values_only=True)
    header: list[str] = []
    results: list[dict] = []
    for i, row in enumerate(rows_iter):
        if i == 0:
            header = [str(c or "") for c in row]
            continue
        row_vals = [str(c or "") for c in row]
        if len(header) == len(row_vals):
            results.append(dict(zip(header, row_vals)))
    wb.close()
    return results


def _safe_float(v: str | None) -> float | None:
    if not v:
        return None
    try:
        return float(v)
    except (ValueError, TypeError):
        return None


def _safe_int(v: str | None) -> int | None:
    f = _safe_float(v)
    return int(f) if f is not None else None


def aggregate(rows: list[dict]) -> dict:
    # Group rows by attraction
    by_attraction: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        name = r.get("attraction_name", "")
        if name:
            by_attraction[name].append(r)

    attraction_stats: list[dict] = []
    for name, records in sorted(by_attraction.items()):
        n = len(records)

        # Stay duration
        stays = [_safe_float(r.get("stay_duration")) for r in records]
        stays = [s for s in stays if s is not None]

        # Costs
        ticket_costs = [_safe_float(r.get("ticket_cost")) for r in records]
        ticket_costs = [c for c in ticket_costs if c is not None]
        food_costs = [_safe_float(r.get("food_cost")) for r in records]
        food_costs = [c for c in food_costs if c is not None]
        shopping_costs = [_safe_float(r.get("shopping_cost")) for r in records]
        shopping_costs = [c for c in shopping_costs if c is not None]
        transport_costs = [_safe_float(r.get("transport_cost")) for r in records]
        transport_costs = [c for c in transport_costs if c is not None]
        entertainment_costs = [_safe_float(r.get("entertainment_cost")) for r in records]
        entertainment_costs = [c for c in entertainment_costs if c is not None]
        total_costs = [_safe_float(r.get("total_cost")) for r in records]
        total_costs = [c for c in total_costs if c is not None]

        # Satisfaction
        satisfactions = [_safe_int(r.get("satisfaction")) for r in records]
        satisfactions = [s for s in satisfactions if s is not None]

        # Demographics
        ages = [_safe_int(r.get("age")) for r in records]
        ages = [a for a in ages if a is not None]
        genders = Counter(r.get("gender", "") for r in records)
        group_sizes = [_safe_int(r.get("group_size")) for r in records]
        group_sizes = [g for g in group_sizes if g is not None]

        # Attraction type
        types = Counter(r.get("attraction_type", "") for r in records)
        attraction_type = types.most_common(1)[0][0] if types else ""

        # Monthly visitor distribution
        months: dict[str, int] = defaultdict(int)
        for r in records:
            date_str = r.get("visit_date", "")
            if date_str:
                month_key = date_str[:7] if len(date_str) >= 7 else date_str
                months[month_key] += 1
        monthly_trend = [
            {"month": m, "visitors": c} for m, c in sorted(months.items())
        ]

        # Satisfaction distribution
        satis_dist = Counter(str(s) for s in satisfactions)

        # Age groups
        def _age_group(a: int) -> str:
            if a < 18:
                return "under_18"
            if a < 25:
                return "18-24"
            if a < 35:
                return "25-34"
            if a < 45:
                return "35-44"
            if a < 55:
                return "45-54"
            return "55+"

        age_groups = Counter(_age_group(a) for a in ages)

        stat: dict = {
            "name": name,
            "type": attraction_type,
            "visitor_count": n,
            "avg_stay_hours": round(mean(stays), 2) if stays else 0,
            "median_stay_hours": round(quantiles(stays, n=2)[0], 2) if len(stays) >= 2 else (round(stays[0], 2) if stays else 0),
            "avg_total_cost": round(mean(total_costs), 2) if total_costs else 0,
            "avg_ticket_cost": round(mean(ticket_costs), 2) if ticket_costs else 0,
            "avg_food_cost": round(mean(food_costs), 2) if food_costs else 0,
            "avg_shopping_cost": round(mean(shopping_costs), 2) if shopping_costs else 0,
            "avg_transport_cost": round(mean(transport_costs), 2) if transport_costs else 0,
            "avg_entertainment_cost": round(mean(entertainment_costs), 2) if entertainment_costs else 0,
            "cost_breakdown": {
                "ticket": round(mean(ticket_costs), 2) if ticket_costs else 0,
                "food": round(mean(food_costs), 2) if food_costs else 0,
                "shopping": round(mean(shopping_costs), 2) if shopping_costs else 0,
                "transport": round(mean(transport_costs), 2) if transport_costs else 0,
                "entertainment": round(mean(entertainment_costs), 2) if entertainment_costs else 0,
            },
            "avg_satisfaction": round(mean(satisfactions), 2) if satisfactions else 0,
            "satisfaction_distribution": {k: v for k, v in sorted(satis_dist.items())},
            "gender_distribution": {k: v for k, v in sorted(genders.items())},
            "avg_age": round(mean(ages), 1) if ages else 0,
            "age_group_distribution": {k: v for k, v in sorted(age_groups.items())},
            "avg_group_size": round(mean(group_sizes), 1) if group_sizes else 0,
            "monthly_trend": monthly_trend,
        }
        attraction_stats.append(stat)

    # Overall summary
    all_stays = []
    all_costs = []
    all_satisfactions = []
    for r in rows:
        s = _safe_float(r.get("stay_duration"))
        if s is not None:
            all_stays.append(s)
        c = _safe_float(r.get("total_cost"))
        if c is not None:
            all_costs.append(c)
        sat = _safe_int(r.get("satisfaction"))
        if sat is not None:
            all_satisfactions.append(sat)

    unique_tourists = len(set(r.get("tourist_id", "") for r in rows))

    return {
        "total_records": len(rows),
        "unique_tourists": unique_tourists,
        "unique_attractions": len(by_attraction),
        "overall_avg_stay": round(mean(all_stays), 2) if all_stays else 0,
        "overall_avg_cost": round(mean(all_costs), 2) if all_costs else 0,
        "overall_avg_satisfaction": round(mean(all_satisfactions), 2) if all_satisfactions else 0,
        "attractions": attraction_stats,
    }


def main() -> None:
    base = Path(__file__).resolve().parent.parent / "data"
    xlsx_path = base / "processed" / "景点景区旅游数据行为分析数据.xlsx"
    out_path = base / "behavior_stats.json"

    if not xlsx_path.exists():
        print(f"xlsx not found: {xlsx_path}")
        return

    print(f"Loading {xlsx_path} ...")
    rows = load_raw(str(xlsx_path))
    print(f"Raw rows: {len(rows)}")

    print("Aggregating ...")
    stats = aggregate(rows)
    print(f"Attractions: {stats['unique_attractions']}")

    out_path.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved to {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
