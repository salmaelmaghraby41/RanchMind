"""
Add realistic test data to a RanchMind database.

    venv\\Scripts\\python.exe scripts\\seed_test_data.py           # local DATABASE_URL
    venv\\Scripts\\python.exe scripts\\seed_test_data.py --cloud   # CLOUD_DATABASE_URL

Dates are relative to today, so the data always contains cases for the planned
smart alerts: a sudden milk drop (>20%), calving within a week, overdue and
upcoming vaccinations, low stock and soon-to-expire inventory.
Gestation dates use 283 days for cows and 315 days for buffaloes.
Runs only once per database (it stops if the test animals already exist).
"""

import os
import random
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from passlib.context import CryptContext  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app import models  # noqa: E402
from app.database import Base, build_engine, engine as local_engine  # noqa: E402

from app.farm_rules import GESTATION_DAYS  # noqa: E402  (283 cows / 315 buffaloes)
MARKER_TAG = "[seed]"  # stored in AuditLog details to detect a previous run

today = date.today()
random.seed(42)
pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")


def d(days: int) -> date:
    return today + timedelta(days=days)


def main() -> None:
    if "--cloud" in sys.argv:
        url = os.getenv("CLOUD_DATABASE_URL")
        if not url:
            sys.exit("CLOUD_DATABASE_URL is not set in ranchmind_backend/.env")
        engine = build_engine(url)
    else:
        engine = local_engine

    print("Target:", engine.url.render_as_string(hide_password=True))
    Base.metadata.create_all(bind=engine)

    with Session(engine) as db:
        if db.query(models.AuditLog).filter(models.AuditLog.Details.like(f"%{MARKER_TAG}%")).first():
            sys.exit("Test data was already added to this database.")

        # ---------- Users ----------
        users = {}
        for name, role, username in [
            ("Eng. Salma Elmaghraby", "Manager", "manager@ranchmind.test"),
            ("Dr. Karim Nabil", "Veterinarian", "vet@ranchmind.test"),
            ("Hassan Ibrahim", "Worker", "worker@ranchmind.test"),
        ]:
            user = db.query(models.User).filter_by(Username=username).first()
            if not user:
                user = models.User(Name=name, Role=role, Username=username,
                                   Password=pwd.hash("Test@1234"))
                db.add(user)
            users[role] = user
        db.flush()
        manager, vet, worker = users["Manager"], users["Veterinarian"], users["Worker"]

        # ---------- Animals ----------
        herd = [
            ("Cow", "Holstein", "Healthy"),
            ("Cow", "Holstein", "Healthy"),
            ("Cow", "Friesian", "Sick"),          # milk drop case
            ("Cow", "Baladi", "Healthy"),
            ("Cow", "Jersey", "Pregnant"),
            ("Buffalo", "Egyptian Buffalo", "Healthy"),
            ("Buffalo", "Egyptian Buffalo", "Pregnant"),
            ("Buffalo", "Murrah", "Healthy"),
            ("Buffalo", "Murrah", "Under Treatment"),
            ("Cow", "Simmental", "Healthy"),
        ]
        animals = []
        for kind, breed, status in herd:
            a = models.Animal(Type=kind, Breed=breed, Health_Status=status, User_ID=manager.User_ID)
            db.add(a)
            animals.append(a)
        db.flush()

        # ---------- Milk production: last 14 days ----------
        milking = [a for a in animals if a.Health_Status != "Pregnant"]
        drop_animal = animals[2]  # the sick Friesian
        for a in milking:
            base = 13.0 if a.Type == "Cow" else 9.0
            base += random.uniform(-2, 3)
            fat = 3.6 if a.Type == "Cow" else 6.8
            for back in range(13, -1, -1):
                factor = 1.0
                if a is drop_animal and back <= 2:
                    factor = 0.55  # sudden drop of ~45% in the last 3 days
                morning = base * factor * random.uniform(0.95, 1.05)
                evening = base * 0.85 * factor * random.uniform(0.95, 1.05)
                db.add(models.MilkProduction(
                    Date=d(-back),
                    Morning_Quantity=Decimal(f"{morning:.2f}"),
                    Evening_Quantity=Decimal(f"{evening:.2f}"),
                    Fat_Percentage=Decimal(f"{fat + random.uniform(-0.3, 0.3):.2f}"),
                    Animal_ID=a.Animal_ID,
                ))

        # ---------- Gestation (283 cow / 315 buffalo) ----------
        def gestation(animal, expected_in_days, status):
            mating = d(expected_in_days - GESTATION_DAYS[animal.Type])
            db.add(models.Gestation(
                Mating_Date=mating,
                Expected_Calving_Date=mating + timedelta(days=GESTATION_DAYS[animal.Type]),
                Status=status,
                Animal_ID=animal.Animal_ID,
            ))

        gestation(animals[4], 5, "Near Calving")      # cow calving in 5 days
        gestation(animals[6], 40, "Pregnant")         # buffalo
        gestation(animals[0], 150, "Pregnant")
        gestation(animals[7], 260, "Under Observation")

        # ---------- Vaccinations ----------
        for animal, name, days, status in [
            (animals[0], "Foot and Mouth Disease (FMD)", 3, "Scheduled"),
            (animals[1], "Foot and Mouth Disease (FMD)", 3, "Scheduled"),
            (animals[5], "Hemorrhagic Septicemia", -4, "Scheduled"),   # overdue
            (animals[3], "Lumpy Skin Disease", -20, "Completed"),
            (animals[7], "Brucellosis Vaccine", 10, "Scheduled"),
            (animals[8], "Rift Valley Fever", -2, "Overdue"),
            (animals[9], "Three-Day Sickness (BEF)", 21, "Scheduled"),
        ]:
            db.add(models.Vaccination(Vaccine_Name=name, Scheduled_Date=d(days),
                                      Status=status, Animal_ID=animal.Animal_ID))

        # ---------- Medical records ----------
        for animal, symptoms, diagnosis, treatment, days in [
            (drop_animal, "Swollen udder, reduced milk yield, mild fever",
             "Clinical Mastitis", "Intramammary antibiotics for 5 days", -2),
            (animals[8], "Loss of appetite, nasal discharge",
             "Respiratory infection", "Oxytetracycline injection", -6),
            (animals[1], "Routine monthly checkup", "Healthy", None, -10),
            (animals[5], "Limping on left hind leg", "Foot rot",
             "Hoof trimming and zinc sulfate foot bath", -15),
        ]:
            db.add(models.MedicalRecord(Symptoms=symptoms, Diagnosis=diagnosis, Treatment=treatment,
                                        Date=d(days), User_ID=vet.User_ID, Animal_ID=animal.Animal_ID))

        # ---------- Inventory ----------
        for name, category, qty, minimum, expiry in [
            ("Concentrate Feed Mix", "Feed", 80, 150, d(120)),        # low stock
            ("Wheat Straw", "Feed", 2000, 300, None),
            ("Oxytetracycline 20%", "Medicine", 6, 10, d(90)),        # low stock
            ("FMD Vaccine Doses", "Vaccine", 40, 20, d(12)),          # expiring soon
            ("Mineral Salt Licks", "Supplement", 30, 10, d(400)),
            ("Ivermectin Injection", "Medicine", 15, 5, d(-3)),       # expired
            ("Teat Dip Solution", "Equipment", 12, 4, d(200)),
        ]:
            db.add(models.InventoryItem(Item_Name=name, Category=category, Quantity=qty,
                                        Min_Quantity_Alert=minimum, Expiry_Date=expiry,
                                        User_ID=manager.User_ID))

        # ---------- Audit log ----------
        now = datetime.now().replace(microsecond=0)
        for user, action, details, hours in [
            (manager, "Added New Animal", f"Registered {len(animals)} animals {MARKER_TAG}", 72),
            (worker, "Recorded Milk Yield", f"Logged 14 days of milk records {MARKER_TAG}", 24),
            (vet, "Added Medical Record", f"Diagnosed mastitis for Animal #{drop_animal.Animal_ID} {MARKER_TAG}", 48),
            (manager, "Updated Inventory", f"Added 7 inventory items {MARKER_TAG}", 6),
        ]:
            db.add(models.AuditLog(Action=action, Timestamp=now - timedelta(hours=hours),
                                   Details=details, User_ID=user.User_ID))

        db.commit()

    print(f"Added: 3 users, {len(animals)} animals, {len(milking) * 14} milk records, "
          "4 gestations, 7 vaccinations, 4 medical records, 7 inventory items, 4 audit logs.")


if __name__ == "__main__":
    main()
