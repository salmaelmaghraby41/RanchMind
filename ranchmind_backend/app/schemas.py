from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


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


class GestationCreate(GestationBase):
    pass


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