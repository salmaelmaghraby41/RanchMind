from datetime import date, datetime
from decimal import Decimal
import datetime as dt
from typing import Literal

from pydantic import BaseModel, ConfigDict


# =========================================================
# Alert (computed, not stored)
# =========================================================

class Alert(BaseModel):
    """
    type:
      milk_drop            value = last yield, reference = recent average, percent = drop
      calving_soon         date = expected calving, days = days left
      calving_overdue      date = expected calving, days = days late (negative)
      vaccination_overdue  name = vaccine, date = scheduled date
      vaccination_due      name = vaccine, date = scheduled date, days = days left
      stock_expired        name = item, date = expiry date
      stock_expiring       name = item, date = expiry date, days = days left
      stock_low            name = item, value = quantity, reference = minimum
    """
    type: str
    severity: Literal["high", "medium"]
    animal_id: int | None = None
    item_id: int | None = None
    name: str | None = None
    date: dt.date | None = None
    days: int | None = None
    value: float | None = None
    reference: float | None = None
    percent: float | None = None


# =========================================================
# User
# =========================================================

class UserBase(BaseModel):
    Name: str
    Role: str
    Username: str


class UserCreate(UserBase):
    Password: str


class UserResponse(UserBase):
    User_ID: int

    model_config = ConfigDict(
        from_attributes=True
    )


# =========================================================
# Animal
# =========================================================

class AnimalBase(BaseModel):
    Type: str
    Breed: str | None = None
    Health_Status: str
    User_ID: int


class AnimalCreate(AnimalBase):
    pass


class AnimalResponse(AnimalBase):
    Animal_ID: int

    model_config = ConfigDict(
        from_attributes=True
    )


# =========================================================
# Audit Log
# =========================================================

class AuditLogBase(BaseModel):
    Action: str
    Timestamp: datetime
    Details: str | None = None
    User_ID: int


class AuditLogCreate(AuditLogBase):
    pass


class AuditLogResponse(AuditLogBase):
    Log_ID: int

    model_config = ConfigDict(
        from_attributes=True
    )


# =========================================================
# Gestation
# =========================================================

class GestationBase(BaseModel):
    Mating_Date: date
    Expected_Calving_Date: date | None = None
    Status: str
    Animal_ID: int


class GestationCreate(BaseModel):
    """
    The expected calving date is not sent by the client:
    the server computes it (283 days for cows, 315 for buffaloes).
    """
    Mating_Date: date
    Status: str = "Pregnant"
    Animal_ID: int


class CalvingDatePreview(BaseModel):
    Animal_ID: int
    Animal_Type: str
    Mating_Date: date
    Gestation_Days: int
    Expected_Calving_Date: date


class GestationResponse(GestationBase):
    Gestation_ID: int

    model_config = ConfigDict(
        from_attributes=True
    )


# =========================================================
# Inventory
# =========================================================

class InventoryItemBase(BaseModel):
    Item_Name: str
    Category: str
    Quantity: int
    Min_Quantity_Alert: int
    Expiry_Date: date | None = None
    User_ID: int


class InventoryItemCreate(InventoryItemBase):
    pass


class InventoryItemResponse(InventoryItemBase):
    Item_ID: int

    model_config = ConfigDict(
        from_attributes=True
    )


# =========================================================
# Medical Record
# =========================================================

class MedicalRecordBase(BaseModel):
    Symptoms: str | None = None
    Diagnosis: str | None = None
    Treatment: str | None = None
    Date: date
    User_ID: int
    Animal_ID: int


class MedicalRecordCreate(MedicalRecordBase):
    pass


class MedicalRecordResponse(MedicalRecordBase):
    Record_ID: int

    model_config = ConfigDict(
        from_attributes=True
    )


# =========================================================
# Milk Production
# =========================================================

class MilkProductionBase(BaseModel):
    Date: date
    Morning_Quantity: Decimal
    Evening_Quantity: Decimal
    Fat_Percentage: Decimal | None = None
    Animal_ID: int


class MilkProductionCreate(MilkProductionBase):
    pass


class MilkProductionResponse(MilkProductionBase):
    Production_ID: int

    model_config = ConfigDict(
        from_attributes=True
    )


# =========================================================
# Vaccination
# =========================================================

class VaccinationBase(BaseModel):
    Vaccine_Name: str
    Scheduled_Date: date
    Status: str
    Animal_ID: int


class VaccinationCreate(VaccinationBase):
    pass


class VaccinationResponse(VaccinationBase):
    Vaccine_ID: int

    model_config = ConfigDict(
        from_attributes=True
    )