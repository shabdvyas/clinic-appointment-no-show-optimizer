"""Clinic overbooking optimiser using binomial no-show maths."""
from math import comb

def overflow_probability(booked, capacity, show_probability):
    """P(more patients show up than capacity)."""
    total = 0.0
    for shows in range(capacity + 1, booked + 1):
        total += comb(booked, shows) * show_probability ** shows * (1 - show_probability) ** (booked - shows)
    return total

def expected_shows(booked, show_probability):
    return booked * show_probability

def evaluate(capacity, no_show_rate, max_overbook=6, revenue_per_patient=800, overtime_cost=500):
    show_p = 1 - no_show_rate; rows = []
    for extra in range(max_overbook + 1):
        booked = capacity + extra
        overflow_p = overflow_probability(booked, capacity, show_p)
        expected = expected_shows(booked, show_p)
        served = min(expected, capacity + extra * 0.5)
        idle = max(0.0, capacity - expected)
        expected_value = served * revenue_per_patient - overflow_p * overtime_cost * max(extra, 1)
        rows.append({"extra": extra, "booked": booked, "expected_shows": expected,
                     "overflow_probability": overflow_p, "idle_slots": idle,
                     "expected_value": expected_value})
    return rows

def recommend(rows, risk_limit=0.25):
    safe = [r for r in rows if r["overflow_probability"] <= risk_limit]
    return max(safe, key=lambda r: r["expected_value"]) if safe else rows[0]

def reminder_effect(base_no_show, reminder_coverage, reduction=0.35):
    """Reminders cut no-shows among reminded patients."""
    return base_no_show * (1 - reminder_coverage * reduction)

def demo():
    capacity = 20; base_rate = 0.22
    improved = reminder_effect(base_rate, reminder_coverage=0.8)
    print("=== Clinic No-Show Optimizer ===")
    print(f"Capacity {capacity} slots; no-show {base_rate:.0%} -> {improved:.0%} with reminders")
    for label, rate in [("Without reminders", base_rate), ("With reminders", improved)]:
        rows = evaluate(capacity, rate); best = recommend(rows)
        print(label + ":")
        for r in rows:
            print(f"  overbook +{r['extra']}: expected shows {r['expected_shows']:.1f}, "
                  f"overflow risk {r['overflow_probability']:.0%}, idle {r['idle_slots']:.1f}")
        print(f"  Recommended overbooking: +{best['extra']} slots")
    print("- Segment by doctor/day: Monday and new patients usually no-show more.")
    print("- Confirmations 24h before beat same-day reminders.")

if __name__ == "__main__":
    demo()


# ---------------------------------------------------------------------------
# Practical checklist and reporting helpers
# ---------------------------------------------------------------------------
CHECKLIST = [
    "Send reminders 24h and 2h before",
    "Track no-shows by doctor and day",
    "Offer easy rescheduling links",
    "Keep a waitlist to fill cancellations",
    "Do not overbook emergency-heavy sessions",
]

def print_checklist():
    """Print the practical checklist for this tool."""
    print("\nPractical checklist:")
    for index, item in enumerate(CHECKLIST, start=1):
        print(f"  {index}. {item}")

def checklist_progress(done_indexes):
    """Return completion percentage for checklist items marked done."""
    if not CHECKLIST:
        return 100.0
    done = {i for i in done_indexes if 1 <= i <= len(CHECKLIST)}
    return len(done) / len(CHECKLIST) * 100

def validate_positive(label, value):
    """Shared validation helper for future extensions of this tool."""
    if value is None or value <= 0:
        raise ValueError(f"{label} must be positive")
    return value

if __name__ == "__main__":
    print_checklist()
    print(f"Checklist progress (first 2 done): {checklist_progress([1, 2]):.0f}%")
