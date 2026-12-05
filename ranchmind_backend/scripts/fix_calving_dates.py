"""
Recompute Expected_Calving_Date for existing gestation records
(mating date + 283 days for cows, + 315 days for buffaloes).

Records added before the server started computing this date may be wrong.

    venv\\Scripts\\python.exe scripts\\fix_calving_dates.py                  # show changes (local DB)
    venv\\Scripts\\python.exe scripts\\fix_calving_dates.py --apply          # save them
    venv\\Scripts\\python.exe scripts\\fix_calving_dates.py --cloud --apply  # CLOUD_DATABASE_URL

Without --apply nothing is saved.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session  # noqa: E402

from app import farm_rules, models  # noqa: E402
from app.database import build_engine, engine as local_engine  # noqa: E402


def main() -> None:
    if "--cloud" in sys.argv:
        url = os.getenv("CLOUD_DATABASE_URL")
        if not url:
            sys.exit("CLOUD_DATABASE_URL is not set in ranchmind_backend/.env")
        engine = build_engine(url)
    else:
        engine = local_engine

    apply = "--apply" in sys.argv
    print("Target:", engine.url.render_as_string(hide_password=True))
    print("Mode:", "APPLY (saving changes)" if apply else "dry run (nothing is saved)")

    with Session(engine) as db:
        rows = (
            db.query(models.Gestation, models.Animal)
            .join(models.Animal, models.Gestation.Animal_ID == models.Animal.Animal_ID)
            .order_by(models.Gestation.Gestation_ID)
            .all()
        )

        changed = 0
        for gestation, animal in rows:
            try:
                correct = farm_rules.expected_calving_date(animal.Type, gestation.Mating_Date)
            except ValueError as error:
                print(f"  #{gestation.Gestation_ID}: skipped ({error})")
                continue

            if gestation.Expected_Calving_Date == correct:
                continue

            old = gestation.Expected_Calving_Date
            old_days = (old - gestation.Mating_Date).days if old else None
            print(
                f"  #{gestation.Gestation_ID} animal #{animal.Animal_ID} ({animal.Type}): "
                f"{old} ({old_days} days) -> {correct} ({farm_rules.GESTATION_DAYS[animal.Type]} days)"
            )
            gestation.Expected_Calving_Date = correct
            changed += 1

        if apply and changed:
            db.commit()
        else:
            db.rollback()

    print(f"{len(rows)} records checked, {changed} {'fixed' if apply else 'to fix'}.")


if __name__ == "__main__":
    main()
