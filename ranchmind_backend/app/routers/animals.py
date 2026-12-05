from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/animals", tags=["Animals"])


@router.get("/", response_model=list[schemas.AnimalResponse])
def get_animals(db: Session = Depends(get_db)):
    return db.query(models.Animal).all()


@router.get("/{animal_id}", response_model=schemas.AnimalResponse)
def get_animal(animal_id: int, db: Session = Depends(get_db)):
    animal = db.query(models.Animal).filter(models.Animal.Animal_ID == animal_id).first()
    if not animal:
        raise HTTPException(status_code=404, detail="Animal not found")
    return animal


@router.post("/", response_model=schemas.AnimalResponse, status_code=201)
def create_animal(animal_in: schemas.AnimalCreate, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.User_ID == animal_in.User_ID).first()
    if not user:
        raise HTTPException(status_code=400, detail="User_ID not found")

    new_animal = models.Animal(**animal_in.model_dump())
    db.add(new_animal)
    db.commit()
    db.refresh(new_animal)
    return new_animal