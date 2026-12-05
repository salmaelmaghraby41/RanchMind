from sqlalchemy import (
    Column,
    Date,
    DateTime,
    DECIMAL,
    ForeignKey,
    Integer,
    String,
    Text
)

from sqlalchemy.orm import relationship

from .database import Base


# =========================================================
# User
# =========================================================

class User(Base):

    __tablename__ = "user"

    User_ID = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    Name = Column(
        String(100),
        nullable=False
    )

    Role = Column(
        String(50),
        nullable=False
    )

    Username = Column(
        String(100),
        unique=True,
        nullable=False
    )

    Password = Column(
        String(255),
        nullable=False
    )

    animals = relationship(
        "Animal",
        back_populates="owner"
    )

    audit_logs = relationship(
        "AuditLog",
        back_populates="user"
    )

    inventory_items = relationship(
        "InventoryItem",
        back_populates="user"
    )

    medical_records = relationship(
        "MedicalRecord",
        back_populates="user"
    )


# =========================================================
# Animal
# =========================================================

class Animal(Base):

    __tablename__ = "animal"

    Animal_ID = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    Type = Column(
        String(50),
        nullable=False
    )

    Breed = Column(
        String(50),
        nullable=True
    )

    Health_Status = Column(
        String(50),
        nullable=False
    )

    User_ID = Column(
        Integer,
        ForeignKey("user.User_ID"),
        nullable=False
    )

    owner = relationship(
        "User",
        back_populates="animals"
    )

    gestations = relationship(
        "Gestation",
        back_populates="animal"
    )

    medical_records = relationship(
        "MedicalRecord",
        back_populates="animal"
    )

    milk_productions = relationship(
        "MilkProduction",
        back_populates="animal"
    )

    vaccinations = relationship(
        "Vaccination",
        back_populates="animal"
    )


# =========================================================
# Audit Log
# =========================================================

class AuditLog(Base):

    __tablename__ = "auditlog"

    Log_ID = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    Action = Column(
        String(100),
        nullable=False
    )

    Timestamp = Column(
        DateTime,
        nullable=False
    )

    Details = Column(
        Text,
        nullable=True
    )

    User_ID = Column(
        Integer,
        ForeignKey("user.User_ID"),
        nullable=False
    )

    user = relationship(
        "User",
        back_populates="audit_logs"
    )


# =========================================================
# Gestation
# =========================================================

class Gestation(Base):

    __tablename__ = "gestation"

    Gestation_ID = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    Mating_Date = Column(
        Date,
        nullable=False
    )

    Expected_Calving_Date = Column(
        Date,
        nullable=True
    )

    Status = Column(
        String(50),
        nullable=False
    )

    Animal_ID = Column(
        Integer,
        ForeignKey("animal.Animal_ID"),
        nullable=False
    )

    animal = relationship(
        "Animal",
        back_populates="gestations"
    )


# =========================================================
# Inventory Item
# =========================================================

class InventoryItem(Base):

    __tablename__ = "inventoryitem"

    Item_ID = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    Item_Name = Column(
        String(100),
        nullable=False
    )

    Category = Column(
        String(50),
        nullable=False
    )

    Quantity = Column(
        Integer,
        nullable=False
    )

    Min_Quantity_Alert = Column(
        Integer,
        nullable=False
    )

    Expiry_Date = Column(
        Date,
        nullable=True
    )

    User_ID = Column(
        Integer,
        ForeignKey("user.User_ID"),
        nullable=False
    )

    user = relationship(
        "User",
        back_populates="inventory_items"
    )


# =========================================================
# Medical Record
# =========================================================

class MedicalRecord(Base):

    __tablename__ = "medical_record"

    Record_ID = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    Symptoms = Column(
        Text,
        nullable=True
    )

    Diagnosis = Column(
        Text,
        nullable=True
    )

    Treatment = Column(
        Text,
        nullable=True
    )

    Date = Column(
        Date,
        nullable=False
    )

    User_ID = Column(
        Integer,
        ForeignKey("user.User_ID"),
        nullable=False
    )

    Animal_ID = Column(
        Integer,
        ForeignKey("animal.Animal_ID"),
        nullable=False
    )

    user = relationship(
        "User",
        back_populates="medical_records"
    )

    animal = relationship(
        "Animal",
        back_populates="medical_records"
    )


# =========================================================
# Milk Production
# =========================================================

class MilkProduction(Base):

    __tablename__ = "milkproduction"

    Production_ID = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    Date = Column(
        Date,
        nullable=False
    )

    Morning_Quantity = Column(
        DECIMAL(10, 2),
        nullable=False
    )

    Evening_Quantity = Column(
        DECIMAL(10, 2),
        nullable=False
    )

    Fat_Percentage = Column(
        DECIMAL(5, 2),
        nullable=True
    )

    Animal_ID = Column(
        Integer,
        ForeignKey("animal.Animal_ID"),
        nullable=False
    )

    animal = relationship(
        "Animal",
        back_populates="milk_productions"
    )


# =========================================================
# Vaccination
# =========================================================

class Vaccination(Base):

    __tablename__ = "vaccination"

    Vaccine_ID = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    Vaccine_Name = Column(
        String(100),
        nullable=False
    )

    Scheduled_Date = Column(
        Date,
        nullable=False
    )

    Status = Column(
        String(50),
        nullable=False
    )

    Animal_ID = Column(
        Integer,
        ForeignKey("animal.Animal_ID"),
        nullable=False
    )

    animal = relationship(
        "Animal",
        back_populates="vaccinations"
    )