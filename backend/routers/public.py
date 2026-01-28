from fastapi import APIRouter, Depends, HTTPException
from typing import List
from backend.models import Destination, Tour, GalleryImage
from backend.schemas import DestinationResponse, TourResponse, TourWithDestination, GalleryImageResponse

router = APIRouter(prefix="/api/public", tags=["Public"])

@router.get("/destinations", response_model=List[DestinationResponse])
async def get_destinations(skip: int = 0, limit: int = 100):
    destinations = await Destination.find_all().skip(skip).limit(limit).to_list()
    return destinations

@router.get("/destinations/{destination_id}", response_model=DestinationResponse)
async def get_destination(destination_id: str):
    destination = await Destination.get(destination_id)
    if not destination:
        raise HTTPException(status_code=404, detail="Destination not found")
    return destination

@router.get("/tours", response_model=List[TourWithDestination])
async def get_tours(skip: int = 0, limit: int = 100):
    tours = await Tour.find_all().skip(skip).limit(limit).to_list()
    # Manually populate destination
    for tour in tours:
        if tour.destination_id:
            tour.destination = await Destination.get(tour.destination_id)
    return tours

@router.get("/tours/{tour_id}", response_model=TourWithDestination)
async def get_tour(tour_id: str):
    tour = await Tour.get(tour_id)
    if not tour:
        raise HTTPException(status_code=404, detail="Tour not found")
    
    if tour.destination_id:
        tour.destination = await Destination.get(tour.destination_id)
        
    return tour

@router.get("/gallery", response_model=List[GalleryImageResponse])
async def get_gallery_images():
    return await GalleryImage.find_all().sort("-uploaded_at").to_list()
