"""
Farm rules from the RanchMind plan, kept in one place so the API,
the alerts and the scripts all use the same numbers.
"""

from datetime import date, timedelta

# Gestation length in days
GESTATION_DAYS = {
    "Cow": 283,
    "Buffalo": 315,
}

# Alert thresholds
MILK_DROP_PERCENT = 20       # alert when the last yield is this much below the recent average
MILK_BASELINE_RECORDS = 7    # how many earlier records make the average
MILK_MIN_BASELINE = 3        # need at least this many earlier records to compare

CALVING_ALERT_DAYS = 14      # warn about calvings in the next N days
VACCINATION_ALERT_DAYS = 7   # warn about vaccinations due in the next N days
EXPIRY_ALERT_DAYS = 30       # warn about stock expiring in the next N days

# Gestation statuses that mean the pregnancy is over
CLOSED_GESTATION_STATUSES = {"Calved", "Completed", "Aborted", "Cancelled"}


def expected_calving_date(animal_type: str, mating_date: date) -> date:
    """Mating date + 283 days for cows or + 315 days for buffaloes."""
    try:
        days = GESTATION_DAYS[animal_type]
    except KeyError:
        raise ValueError(
            f"Unknown animal type '{animal_type}'. Expected one of: {', '.join(GESTATION_DAYS)}"
        )
    return mating_date + timedelta(days=days)
