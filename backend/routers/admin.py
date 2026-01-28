from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from backend.models import User, Destination, Tour, UserRole, Booking, Visitor, ChatLog, GalleryImage
from backend.schemas import DestinationCreate, DestinationResponse, TourCreate, TourResponse, TourWithDestination, ChatLogResponse, GalleryImageResponse
from backend.auth import get_current_user
from backend.utils import seeding
from beanie import PydanticObjectId
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/admin", tags=["Admin"])

async def check_admin(user: User = Depends(get_current_user)):
    # Simple role check, expand if needed
    if user.role != UserRole.ADMIN and user.role != UserRole.STAFF:
         raise HTTPException(status_code=403, detail="Not authorized")
    return user

# --- Destinations ---

@router.post("/destinations", response_model=DestinationResponse)
async def create_destination(destination: DestinationCreate, current_user: User = Depends(check_admin)):
    db_dest = Destination(**destination.dict())
    await db_dest.create()
    return db_dest

@router.put("/destinations/{destination_id}", response_model=DestinationResponse)
async def update_destination(destination_id: str, destination: DestinationCreate, current_user: User = Depends(check_admin)):
    db_dest = await Destination.get(destination_id)
    if not db_dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    
    # Update fields
    req_data = destination.dict(exclude_unset=True)
    for key, value in req_data.items():
        setattr(db_dest, key, value)
    
    await db_dest.save()
    return db_dest

@router.delete("/destinations/{destination_id}")
async def delete_destination(destination_id: str, current_user: User = Depends(check_admin)):
    db_dest = await Destination.get(destination_id)
    if not db_dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    await db_dest.delete()
    return {"message": "Destination deleted"}

# --- Tours ---

@router.post("/tours", response_model=TourResponse)
async def create_tour(tour: TourCreate, current_user: User = Depends(check_admin)):
    # Validate destination exists if provided
    if tour.destination_id:
        dest = await Destination.get(tour.destination_id)
        if not dest:
            raise HTTPException(status_code=404, detail="Destination not found")
        
    tour_data = tour.dict()
    if tour.destination_id:
        tour_data['destination_id'] = str(tour.destination_id)
        
    db_tour = Tour(**tour_data)
    await db_tour.create()
    return db_tour

@router.put("/tours/{tour_id}", response_model=TourResponse)
async def update_tour(tour_id: str, tour: TourCreate, current_user: User = Depends(check_admin)):
    db_tour = await Tour.get(tour_id)
    if not db_tour:
        raise HTTPException(status_code=404, detail="Tour not found")
        
    req_data = tour.dict(exclude_unset=True)
    if 'destination_id' in req_data and req_data['destination_id']:
        req_data['destination_id'] = str(req_data['destination_id'])
        
    for key, value in req_data.items():
        setattr(db_tour, key, value)
    
    await db_tour.save()
    return db_tour

@router.delete("/tours/{tour_id}")
async def delete_tour(tour_id: str, current_user: User = Depends(check_admin)):
    db_tour = await Tour.get(tour_id)
    if not db_tour:
        raise HTTPException(status_code=404, detail="Tour not found")
    await db_tour.delete()
    return {"message": "Tour deleted"}

# --- Gallery ---
from fastapi import File, UploadFile, Form
import shutil
import os
import uuid

@router.post("/gallery/upload", response_model=GalleryImageResponse)
async def upload_gallery_image(
    title: str = Form(...), 
    caption: str = Form(...), 
    file: UploadFile = File(...), 
    current_user: User = Depends(check_admin)
):
    # Define upload directory
    UPLOAD_DIR = "static/uploads"
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    # Create unique filename
    file_extension = file.filename.split(".")[-1]
    unique_filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = f"{UPLOAD_DIR}/{unique_filename}"
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Relative path for serving
    web_path = f"/static/uploads/{unique_filename}"
    
    # Save to DB
    db_image = GalleryImage(
        title=title,
        caption=caption,
        image_url=web_path
    )
    await db_image.create()
    
    return db_image

@router.delete("/gallery/{image_id}")
async def delete_gallery_image(image_id: str, current_user: User = Depends(check_admin)):
    db_image = await GalleryImage.get(image_id)
    if not db_image:
        raise HTTPException(status_code=404, detail="Image not found")
    
    # Use full path to delete file
    try:
        if db_image.image_url.startswith("/"):
            file_to_delete = db_image.image_url.lstrip("/")
        else:
            file_to_delete = db_image.image_url
        
        # Security/Sanity Check
        if "static/uploads" in file_to_delete and os.path.exists(file_to_delete):
            os.remove(file_to_delete)
    except Exception as e:
        print(f"Error deleting file: {e}") # Non-blocking

    await db_image.delete()
    return {"message": "Image deleted"}

@router.get("/chat-logs", response_model=List[ChatLogResponse])
async def get_chat_logs(current_user: User = Depends(check_admin)):
    return await ChatLog.find_all().sort("-timestamp").limit(100).to_list()

# --- Stats ---

@router.get("/stats")
async def get_admin_stats(period: str = "day", current_user: User = Depends(check_admin)):
    
    total_visitors = await Visitor.count()
    total_bookings = await Booking.count()
    
    # Base query for visitor trends
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    match_stage = {}
    date_format = "%Y-%m-%d"
    
    if period == "month":
        date_format = "%Y-%m"
        # Maybe last 12 months?
        match_stage = {"visit_time": {"$gte": datetime.utcnow() - timedelta(days=365)}}
    elif period == "week":
        date_format = "%Y-W%V" # ISO Week
        match_stage = {"visit_time": {"$gte": datetime.utcnow() - timedelta(days=90)}}
    else:
        # Default: Daily for last 30 days
        match_stage = {"visit_time": {"$gte": thirty_days_ago}}

    pipeline = [
        {"$match": match_stage},
        {"$group": {
            "_id": {"$dateToString": {"format": date_format, "date": "$visit_time"}},
            "count": {"$sum": 1}
        }},
        {"$sort": {"_id": 1}}
    ]
    
    visitor_stats = await Visitor.aggregate(pipeline).to_list()
    visitor_trends = [{"date": s["_id"], "count": s["count"]} for s in visitor_stats]
    
    # NEW: Visitors by Page
    page_pipeline = [
        {"$group": {"_id": "$page_visited", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]
    visitors_by_page = await Visitor.aggregate(page_pipeline).to_list()
    page_stats = [{"page": s["_id"], "count": s["count"]} for s in visitors_by_page]

    # NEW: Bookings by Status
    status_pipeline = [
        {"$group": {"_id": "$status", "count": {"$sum": 1}}}
    ]
    bookings_by_status = await Booking.aggregate(status_pipeline).to_list()
    status_stats = [{"status": s["_id"], "count": s["count"]} for s in bookings_by_status]
    
    return {
        "total_visitors": total_visitors,
        "total_bookings": total_bookings,
        "visitor_trends": visitor_trends,
        "visitors_by_page": page_stats,
        "bookings_by_status": status_stats
    }

# --- Maintenance/Seeding ---

@router.post("/maintenance/seed-data")
async def run_seed_data(current_user: User = Depends(check_admin)):
    try:
        await seeding.seed_destinations()
        return {"message": "General data seeded successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/maintenance/seed-packages")
async def run_seed_packages(current_user: User = Depends(check_admin)):
    try:
        await seeding.seed_all() 
        return {"message": "All packages and destinations seeded"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/maintenance/seed-analytics")
async def run_seed_analytics(current_user: User = Depends(check_admin)):
    try:
        await seeding.seed_analytics()
        return {"message": "Simulated analytics data generated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/maintenance/seed-chatbot")
async def run_seed_chatbot(current_user: User = Depends(check_admin)):
    try:
        await seeding.seed_chatbot_kb()
        return {"message": "Chatbot knowledge base seeded from JSON"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
