from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.database import get_db
from backend.models import Destination, Tour
from backend.schemas import DestinationResponse, TourResponse, TourWithDestination

router = APIRouter(prefix="/api/public", tags=["Public"])

@router.get("/destinations", response_model=List[DestinationResponse])
def get_destinations(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    destinations = db.query(Destination).offset(skip).limit(limit).all()
    return destinations

@router.get("/destinations/{destination_id}", response_model=DestinationResponse)
def get_destination(destination_id: int, db: Session = Depends(get_db)):
    destination = db.query(Destination).filter(Destination.id == destination_id).first()
    if not destination:
        raise HTTPException(status_code=404, detail="Destination not found")
    return destination

@router.get("/tours", response_model=List[TourWithDestination])
def get_tours(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    tours = db.query(Tour).offset(skip).limit(limit).all()
    return tours

@router.get("/tours/{tour_id}", response_model=TourWithDestination)
def get_tour(tour_id: int, db: Session = Depends(get_db)):
    tour = db.query(Tour).filter(Tour.id == tour_id).first()
    if not tour:
        raise HTTPException(status_code=404, detail="Tour not found")
    return tour

from backend.models import GalleryImage
from backend.schemas import GalleryImageResponse

@router.get("/gallery", response_model=List[GalleryImageResponse])
def get_gallery_images(db: Session = Depends(get_db)):
    return db.query(GalleryImage).order_by(GalleryImage.uploaded_at.desc()).all()
