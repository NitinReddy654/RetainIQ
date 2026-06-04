"""Synthetic customer data generator for RetainIQ.

Generates reproducible subscription, transaction, usage, and support datasets
for local development and pipeline testing.

Author: Nitin Reddy Bommidi
"""

from __future__ import annotations

import argparse
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterable

DEFAULT_SEED = 42
DEFAULT_CUSTOMERS = 500
DEFAULT_START = datetime(2023, 1, 1)
DEFAULT_END = datetime(2024, 12, 31)

SEGMENTS = ["Enterprise", "Mid-Market", "SMB", "Startup"]
INDUSTRIES = ["SaaS", "FinTech", "HealthTech", "E-Commerce", "EdTech"]
REGIONS = ["North America", "Europe", "APAC", "LATAM"]
PLAN_TIERS = ["Starter", "Growth", "Professional", "Enterprise"]
BILLING_CYCLES = ["monthly", "annual"]
PRODUCTS = [
    ("PRD-001", "Analytics Hub", "Analytics"),
    ("PRD-002", "Workflow Engine", "Automation"),
    ("PRD-003", "Customer Portal", "Engagement"),
    ("PRD-004", "API Gateway", "Platform"),
    ("PRD-005", "Reporting Suite", "Analytics"),
]
TICKET_CATEGORIES = ["Billing", "Technical", "Onboarding", "Feature Request", "Outage"]
TICKET_PRIORITIES = ["Low", "Medium", "High", "Critical"]
TICKET_STATUSES = ["Open", "In Progress", "Resolved", "Closed"]


def _month_range(start: datetime, end: datetime) -> list[datetime]:
    months = []
    current = datetime(start.year, start.month, 1)
    while current <= end:
        months.append(current)
        if current.month == 12:
            current = datetime(current.year + 1, 1, 1)
        else:
            current = datetime(current.year, current.month + 1, 1)
    return months


def generate_customers(
    count: int,
    rng: random.Random,
    start: datetime,
    end: datetime,
) -> list[dict]:
    customers = []
    for idx in range(1, count + 1):
        signup_offset = rng.randint(0, (end - start).days - 90)
        signup_date = start + timedelta(days=signup_offset)
        churn_probability = rng.random()
        churned = churn_probability > 0.72
        churn_date = None
        if churned:
            churn_offset = rng.randint(60, (end - signup_date).days)
            churn_date = signup_date + timedelta(days=churn_offset)

        customers.append(
            {
                "customer_id": f"CUST-{idx:05d}",
                "company_name": f"RetainIQ Client {idx:04d}",
                "segment": rng.choice(SEGMENTS),
                "industry": rng.choice(INDUSTRIES),
                "region": rng.choice(REGIONS),
                "signup_date": signup_date.strftime("%Y-%m-%d"),
                "is_churned": int(churned),
                "churn_date": churn_date.strftime("%Y-%m-%d") if churn_date else "",
                "account_owner": f"owner{idx}@example.com",
            }
        )
    return customers


def generate_subscriptions(customers: list[dict], rng: random.Random) -> list[dict]:
    rows = []
    for customer in customers:
        plan = rng.choice(PLAN_TIERS)
        mrr = {
            "Starter": rng.randint(99, 299),
            "Growth": rng.randint(300, 799),
            "Professional": rng.randint(800, 2499),
            "Enterprise": rng.randint(2500, 12000),
        }[plan]
        billing_cycle = rng.choice(BILLING_CYCLES)
        status = "cancelled" if customer["is_churned"] else "active"
        rows.append(
            {
                "subscription_id": f"SUB-{customer['customer_id'].split('-')[1]}",
                "customer_id": customer["customer_id"],
                "plan_tier": plan,
                "billing_cycle": billing_cycle,
                "mrr_amount": mrr,
                "status": status,
                "start_date": customer["signup_date"],
                "end_date": customer["churn_date"] or "",
                "auto_renew": int(not customer["is_churned"]),
            }
        )
    return rows


def generate_transactions(
    customers: list[dict],
    rng: random.Random,
    start: datetime,
    end: datetime,
) -> list[dict]:
    rows = []
    txn_id = 1
    for customer in customers:
        signup = datetime.strptime(customer["signup_date"], "%Y-%m-%d")
        churn = (
            datetime.strptime(customer["churn_date"], "%Y-%m-%d")
            if customer["churn_date"]
            else end
        )
        months = _month_range(max(signup, start), min(churn, end))
        base_mrr = rng.randint(100, 8000)
        for month in months:
            amount = base_mrr * rng.uniform(0.95, 1.05)
            failed = rng.random() < (0.08 if customer["is_churned"] else 0.02)
            rows.append(
                {
                    "transaction_id": f"TXN-{txn_id:07d}",
                    "customer_id": customer["customer_id"],
                    "transaction_date": month.strftime("%Y-%m-%d"),
                    "amount_usd": round(amount, 2),
                    "payment_status": "failed" if failed else "success",
                    "payment_method": rng.choice(["credit_card", "ach", "wire"]),
                    "invoice_id": f"INV-{txn_id:07d}",
                }
            )
            txn_id += 1
    return rows


def generate_usage_events(
    customers: list[dict],
    rng: random.Random,
    start: datetime,
    end: datetime,
) -> list[dict]:
    rows = []
    event_id = 1
    for customer in customers:
        signup = datetime.strptime(customer["signup_date"], "%Y-%m-%d")
        churn = (
            datetime.strptime(customer["churn_date"], "%Y-%m-%d")
            if customer["churn_date"]
            else end
        )
        active_end = min(churn, end)
        days_active = (active_end - max(signup, start)).days
        if days_active <= 0:
            continue

        engagement_factor = 0.3 if customer["is_churned"] else 0.75
        for day_offset in range(0, days_active, rng.randint(1, 3)):
            event_date = max(signup, start) + timedelta(days=day_offset)
            if event_date > active_end:
                break
            if rng.random() > engagement_factor:
                continue
            product_code, product_name, category = rng.choice(PRODUCTS)
            rows.append(
                {
                    "event_id": f"EVT-{event_id:08d}",
                    "customer_id": customer["customer_id"],
                    "product_code": product_code,
                    "product_name": product_name,
                    "product_category": category,
                    "event_date": event_date.strftime("%Y-%m-%d"),
                    "session_count": rng.randint(1, 12),
                    "active_minutes": rng.randint(5, 180),
                    "feature_actions": rng.randint(1, 40),
                }
            )
            event_id += 1
    return rows


def generate_support_tickets(
    customers: list[dict],
    rng: random.Random,
    start: datetime,
    end: datetime,
) -> list[dict]:
    rows = []
    ticket_id = 1
    for customer in customers:
        signup = datetime.strptime(customer["signup_date"], "%Y-%m-%d")
        churn = (
            datetime.strptime(customer["churn_date"], "%Y-%m-%d")
            if customer["churn_date"]
            else end
        )
        ticket_count = rng.randint(0, 8 if customer["is_churned"] else 4)
        for _ in range(ticket_count):
            created = signup + timedelta(days=rng.randint(7, max(8, (churn - signup).days)))
            if created > end:
                continue
            rows.append(
                {
                    "ticket_id": f"TKT-{ticket_id:06d}",
                    "customer_id": customer["customer_id"],
                    "created_at": created.strftime("%Y-%m-%d"),
                    "category": rng.choice(TICKET_CATEGORIES),
                    "priority": rng.choice(TICKET_PRIORITIES),
                    "status": rng.choice(TICKET_STATUSES),
                    "resolution_hours": rng.randint(2, 96),
                    "satisfaction_score": rng.randint(1, 5),
                }
            )
            ticket_id += 1
    return rows


def write_csv(path: Path, rows: Iterable[dict]) -> None:
    rows = list(rows)
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def generate_all(
    output_dir: Path,
    seed: int = DEFAULT_SEED,
    customer_count: int = DEFAULT_CUSTOMERS,
    start: datetime = DEFAULT_START,
    end: datetime = DEFAULT_END,
) -> dict[str, Path]:
    rng = random.Random(seed)
    customers = generate_customers(customer_count, rng, start, end)

    files = {
        "subscriptions": output_dir / "raw_subscriptions.csv",
        "transactions": output_dir / "raw_transactions.csv",
        "usage_events": output_dir / "raw_usage_events.csv",
        "support_tickets": output_dir / "raw_support_tickets.csv",
    }

    write_csv(files["subscriptions"], generate_subscriptions(customers, rng))
    write_csv(files["transactions"], generate_transactions(customers, rng, start, end))
    write_csv(files["usage_events"], generate_usage_events(customers, rng, start, end))
    write_csv(files["support_tickets"], generate_support_tickets(customers, rng, start, end))

    return files


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate RetainIQ synthetic datasets")
    parser.add_argument(
        "--output-dir",
        default="include/dataset",
        help="Directory to write CSV files",
    )
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--customers", type=int, default=DEFAULT_CUSTOMERS)
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    files = generate_all(output_dir, seed=args.seed, customer_count=args.customers)
    for name, path in files.items():
        print(f"Generated {name}: {path}")


if __name__ == "__main__":
    main()
