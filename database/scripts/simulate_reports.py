"""Create SIMULATED defect reports for the heatmap demo.

NOT real data. Built-in assumption: older blocks get more reports.
Sends reports through the data service API, so it also tests the API.
Needs the data service reachable at BASE_URL (e.g. via kubectl port-forward).
"""
import datetime
import random

import requests

BASE_URL = "http://localhost:5002"
N_REPORTS = 150
FIX_RATE = 0.2  # share of reports marked as already fixed

# How often each defect appears in the simulation (adds up to 1)
DEFECT_MIX = {"spalling": 0.15, "major_crack": 0.10, "minor_crack": 0.20,
              "peeling": 0.20, "algae": 0.15, "stain": 0.15, "plain": 0.05}

# Same urgency rules as the Gateway (see docs/API_CONTRACT.md)
PRIORITY = {"spalling": "urgent", "major_crack": "urgent",
            "minor_crack": "schedule", "peeling": "schedule",
            "algae": "cosmetic", "stain": "cosmetic", "plain": "none"}

LOCATIONS = ["Ground floor lift lobby", "Void deck", "Level 3 corridor",
             "Level 8 corridor", "Staircase", "Lift landing", "Rubbish chute area"]


def priority_for(defect, confidence):
    return "needs_review" if confidence < 0.6 else PRIORITY[defect]


def main():
    rng = random.Random(7)  # same seed = same demo data every run
    this_year = datetime.date.today().year

    blocks = requests.get(f"{BASE_URL}/blocks", timeout=10).json()
    # Older block = higher chance of being picked (the simulation's assumption)
    weights = [max(1, this_year - (b["year_completed"] or this_year)) for b in blocks]

    created = fixed = 0
    for _ in range(N_REPORTS):
        block = rng.choices(blocks, weights=weights)[0]
        defect = rng.choices(list(DEFECT_MIX), weights=list(DEFECT_MIX.values()))[0]
        confidence = round(rng.uniform(0.55, 0.98), 2)

        resp = requests.post(f"{BASE_URL}/records", timeout=10, json={
            "block": block["block"], "street": block["street"],
            "location_note": rng.choice(LOCATIONS),
            "defect_type": defect, "confidence": confidence,
            "priority": priority_for(defect, confidence),
        })
        resp.raise_for_status()
        created += 1

        if rng.random() < FIX_RATE:
            record_id = resp.json()["id"]
            requests.patch(f"{BASE_URL}/records/{record_id}",
                           json={"status": "fixed"}, timeout=10).raise_for_status()
            fixed += 1

    print(f"Created {created} simulated reports ({fixed} marked fixed)")


if __name__ == "__main__":
    main()