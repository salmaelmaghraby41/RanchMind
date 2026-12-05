"""
Smart alerts from the RanchMind plan:
- sudden milk drop (20% or more below the animal's recent average)
- calving soon / calving overdue (gestation 283 days cows, 315 buffaloes)
- vaccinations overdue or due soon
- stock expired, expiring soon, or below its minimum quantity

Alerts are computed from the current data on every request; nothing is stored.
"""

from collections import defaultdict
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from .. import farm_rules, models, schemas
from ..database import get_db

router = APIRouter(prefix="/alerts", tags=["Alerts"])


def milk_drop_alerts(db: Session) -> list[schemas.Alert]:
    by_animal = defaultdict(list)
    for record in db.query(models.MilkProduction).order_by(models.MilkProduction.Date).all():
        total = float(record.Morning_Quantity or 0) + float(record.Evening_Quantity or 0)
        by_animal[record.Animal_ID].append((record.Date, total))

    alerts = []
    for animal_id, records in by_animal.items():
        last_date, last_total = records[-1]
        baseline = [total for _, total in records[:-1][-farm_rules.MILK_BASELINE_RECORDS:]]
        if len(baseline) < farm_rules.MILK_MIN_BASELINE:
            continue

        average = sum(baseline) / len(baseline)
        if average <= 0:
            continue

        drop = (average - last_total) / average * 100
        if drop >= farm_rules.MILK_DROP_PERCENT:
            alerts.append(schemas.Alert(
                type="milk_drop", severity="high", animal_id=animal_id, date=last_date,
                value=round(last_total, 2), reference=round(average, 2), percent=round(drop, 1),
            ))
    return alerts


def calving_alerts(db: Session, today: date, within_days: int) -> list[schemas.Alert]:
    alerts = []
    for g in db.query(models.Gestation).all():
        if g.Status in farm_rules.CLOSED_GESTATION_STATUSES or not g.Expected_Calving_Date:
            continue

        days_left = (g.Expected_Calving_Date - today).days
        if days_left < 0:
            alerts.append(schemas.Alert(
                type="calving_overdue", severity="high", animal_id=g.Animal_ID,
                date=g.Expected_Calving_Date, days=days_left,
            ))
        elif days_left <= within_days:
            alerts.append(schemas.Alert(
                type="calving_soon", severity="high" if days_left <= 3 else "medium",
                animal_id=g.Animal_ID, date=g.Expected_Calving_Date, days=days_left,
            ))
    return alerts


def vaccination_alerts(db: Session, today: date, within_days: int) -> list[schemas.Alert]:
    alerts = []
    for v in db.query(models.Vaccination).all():
        if v.Status == "Completed":
            continue

        days_left = (v.Scheduled_Date - today).days
        if v.Status == "Overdue" or days_left < 0:
            alerts.append(schemas.Alert(
                type="vaccination_overdue", severity="high", animal_id=v.Animal_ID,
                name=v.Vaccine_Name, date=v.Scheduled_Date, days=days_left,
            ))
        elif days_left <= within_days:
            alerts.append(schemas.Alert(
                type="vaccination_due", severity="medium", animal_id=v.Animal_ID,
                name=v.Vaccine_Name, date=v.Scheduled_Date, days=days_left,
            ))
    return alerts


def stock_alerts(db: Session, today: date, within_days: int) -> list[schemas.Alert]:
    alerts = []
    for item in db.query(models.InventoryItem).all():
        if item.Expiry_Date:
            days_left = (item.Expiry_Date - today).days
            if days_left < 0:
                alerts.append(schemas.Alert(
                    type="stock_expired", severity="high", item_id=item.Item_ID,
                    name=item.Item_Name, date=item.Expiry_Date, days=days_left,
                ))
            elif days_left <= within_days:
                alerts.append(schemas.Alert(
                    type="stock_expiring", severity="medium", item_id=item.Item_ID,
                    name=item.Item_Name, date=item.Expiry_Date, days=days_left,
                ))

        if item.Quantity <= item.Min_Quantity_Alert:
            alerts.append(schemas.Alert(
                type="stock_low", severity="medium", item_id=item.Item_ID, name=item.Item_Name,
                value=item.Quantity, reference=item.Min_Quantity_Alert,
            ))
    return alerts


@router.get("/", response_model=list[schemas.Alert])
def get_alerts(
    calving_days: int = Query(farm_rules.CALVING_ALERT_DAYS, ge=0, le=120),
    vaccination_days: int = Query(farm_rules.VACCINATION_ALERT_DAYS, ge=0, le=120),
    expiry_days: int = Query(farm_rules.EXPIRY_ALERT_DAYS, ge=0, le=365),
    db: Session = Depends(get_db),
):
    """All current alerts, most urgent first."""
    today = date.today()
    alerts = (
        milk_drop_alerts(db)
        + calving_alerts(db, today, calving_days)
        + vaccination_alerts(db, today, vaccination_days)
        + stock_alerts(db, today, expiry_days)
    )

    severity_order = {"high": 0, "medium": 1}
    alerts.sort(key=lambda a: (severity_order[a.severity], a.date or date.max))
    return alerts
