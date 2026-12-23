"""Reproduce the launch example offline. Run from any directory with Python 3.10+."""
from pathlib import Path
import csv

DATA = Path(__file__).resolve().parents[1] / "data"


def rows(name):
    with (DATA / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


periods = rows("load.csv")
for plan in rows("plans.csv"):
    stored = backup = shortfall = 0
    capacity = int(plan["battery_mwh"])
    for row in periods:
        balance = int(row["renewable_mwh"]) - int(row["demand_mwh"])
        if balance >= 0:
            stored = min(capacity, stored + balance)
            continue
        supplied = min(stored, -balance)
        stored -= supplied
        gap = -balance - supplied
        extra = min(int(plan["backup_mw"]), gap)  # Each period lasts one hour.
        backup += extra
        shortfall += gap - extra
    cost = int(plan["storage_rental_usd"]) + backup * int(plan["backup_usd_per_mwh"])
    status = "shortfall" if shortfall else "served"
    print(f"{plan['plan']} | {status} | unmet {shortfall} MWh | backup {backup} MWh | incremental USD {cost}")
