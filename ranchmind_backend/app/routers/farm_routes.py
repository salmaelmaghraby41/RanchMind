from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from .. import farm_rules, models, schemas
from ..database import get_db

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ==================== 1. USERS ====================
@router.get("/users/", response_model=list[schemas.UserResponse], tags=["Users"])
def get_users(db: Session = Depends(get_db)):
    return db.query(models.User).all()


@router.post("/users/", response_model=schemas.UserResponse, status_code=201, tags=["Users"])
def create_user(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.Username == user_in.Username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")

    user_data = user_in.model_dump()
    user_data["Password"] = pwd_context.hash(user_data["Password"])
    new_user = models.User(**user_data)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


# ==================== 2. MILK PRODUCTION ====================
@router.get("/milk/", response_model=list[schemas.MilkProductionResponse], tags=["Milk Production"])
def get_milk_records(db: Session = Depends(get_db)):
    return db.query(models.MilkProduction).all()


@router.post("/milk/", response_model=schemas.MilkProductionResponse, status_code=201, tags=["Milk Production"])
def create_milk_record(milk_in: schemas.MilkProductionCreate, db: Session = Depends(get_db)):
    animal = db.query(models.Animal).filter(models.Animal.Animal_ID == milk_in.Animal_ID).first()
    if not animal:
        raise HTTPException(status_code=400, detail="Animal_ID not found")

    record = models.MilkProduction(**milk_in.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


# ==================== 3. VACCINATIONS ====================
@router.get("/vaccinations/", response_model=list[schemas.VaccinationResponse], tags=["Vaccinations"])
def get_vaccinations(db: Session = Depends(get_db)):
    return db.query(models.Vaccination).all()


@router.post("/vaccinations/", response_model=schemas.VaccinationResponse, status_code=201, tags=["Vaccinations"])
def create_vaccination(vac_in: schemas.VaccinationCreate, db: Session = Depends(get_db)):
    animal = db.query(models.Animal).filter(models.Animal.Animal_ID == vac_in.Animal_ID).first()
    if not animal:
        raise HTTPException(status_code=400, detail="Animal_ID not found")

    vac = models.Vaccination(**vac_in.model_dump())
    db.add(vac)
    db.commit()
    db.refresh(vac)
    return vac


# ==================== 4. GESTATION ====================
@router.get("/gestations/", response_model=list[schemas.GestationResponse], tags=["Gestation"])
def get_gestations(db: Session = Depends(get_db)):
    return db.query(models.Gestation).all()


def _calving_date_for(animal: models.Animal, mating_date: date) -> date:
    if mating_date > date.today():
        raise HTTPException(status_code=400, detail="Mating_Date cannot be in the future")
    try:
        return farm_rules.expected_calving_date(animal.Type, mating_date)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.get("/gestations/calving-date", response_model=schemas.CalvingDatePreview, tags=["Gestation"])
def preview_calving_date(animal_id: int, mating_date: date, db: Session = Depends(get_db)):
    """Expected calving date for an animal, without saving anything."""
    animal = db.query(models.Animal).filter(models.Animal.Animal_ID == animal_id).first()
    if not animal:
        raise HTTPException(status_code=404, detail="Animal not found")

    return schemas.CalvingDatePreview(
        Animal_ID=animal.Animal_ID,
        Animal_Type=animal.Type,
        Mating_Date=mating_date,
        Gestation_Days=farm_rules.GESTATION_DAYS.get(animal.Type, 0),
        Expected_Calving_Date=_calving_date_for(animal, mating_date),
    )


@router.post("/gestations/", response_model=schemas.GestationResponse, status_code=201, tags=["Gestation"])
def create_gestation(ges_in: schemas.GestationCreate, db: Session = Depends(get_db)):
    animal = db.query(models.Animal).filter(models.Animal.Animal_ID == ges_in.Animal_ID).first()
    if not animal:
        raise HTTPException(status_code=400, detail="Animal_ID not found")

    ges = models.Gestation(
        **ges_in.model_dump(),
        Expected_Calving_Date=_calving_date_for(animal, ges_in.Mating_Date),
    )
    db.add(ges)
    db.commit()
    db.refresh(ges)
    return ges


# ==================== 5. MEDICAL RECORDS ====================
@router.get("/medical-records/", response_model=list[schemas.MedicalRecordResponse], tags=["Medical Records"])
def get_medical_records(db: Session = Depends(get_db)):
    return db.query(models.MedicalRecord).all()


@router.post("/medical-records/", response_model=schemas.MedicalRecordResponse, status_code=201, tags=["Medical Records"])
def create_medical_record(med_in: schemas.MedicalRecordCreate, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.User_ID == med_in.User_ID).first()
    animal = db.query(models.Animal).filter(models.Animal.Animal_ID == med_in.Animal_ID).first()
    if not user or not animal:
        raise HTTPException(status_code=400, detail="Invalid User_ID or Animal_ID")

    med = models.MedicalRecord(**med_in.model_dump())
    db.add(med)
    db.commit()
    db.refresh(med)
    return med


# ==================== 6. INVENTORY ====================
@router.get("/inventory/", response_model=list[schemas.InventoryItemResponse], tags=["Inventory"])
def get_inventory(db: Session = Depends(get_db)):
    return db.query(models.InventoryItem).all()


@router.post("/inventory/", response_model=schemas.InventoryItemResponse, status_code=201, tags=["Inventory"])
def create_inventory_item(item_in: schemas.InventoryItemCreate, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.User_ID == item_in.User_ID).first()
    if not user:
        raise HTTPException(status_code=400, detail="User_ID not found")

    item = models.InventoryItem(**item_in.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


# ==================== 7. AUDIT LOGS ====================
@router.get("/audit-logs/", response_model=list[schemas.AuditLogResponse], tags=["Audit Logs"])
def get_audit_logs(db: Session = Depends(get_db)):
    return db.query(models.AuditLog).all()


@router.post("/audit-logs/", response_model=schemas.AuditLogResponse, status_code=201, tags=["Audit Logs"])
def create_audit_log(log_in: schemas.AuditLogCreate, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.User_ID == log_in.User_ID).first()
    if not user:
        raise HTTPException(status_code=400, detail="User_ID not found")

    log = models.AuditLog(**log_in.model_dump())
    db.add(log)
    db.commit()
    db.refresh(log)
    return log