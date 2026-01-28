from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from backend.database import get_db
from backend.models import User, Destination, Tour, UserRole
from backend.schemas import DestinationCreate, DestinationResponse, TourCreate, TourResponse, TourWithDestination, ChatLogResponse
from backend.auth import get_current_user
from backend.utils import seeding

router = APIRouter(prefix="/api/admin", tags=["Admin"])

def check_admin(user: User = Depends(get_current_user)):
    # Simple role check, expand if needed
    if user.role != UserRole.ADMIN and user.role != UserRole.STAFF:
         raise HTTPException(status_code=403, detail="Not authorized")
    return user

# --- Destinations ---

@router.post("/destinations", response_model=DestinationResponse)
def create_destination(destination: DestinationCreate, db: Session = Depends(get_db), current_user: User = Depends(check_admin)):
    db_dest = Destination(**destination.dict())
    db.add(db_dest)
    db.commit()
    db.refresh(db_dest)
    return db_dest

@router.put("/destinations/{destination_id}", response_model=DestinationResponse)
def update_destination(destination_id: int, destination: DestinationCreate, db: Session = Depends(get_db), current_user: User = Depends(check_admin)):
    db_dest = db.query(Destination).filter(Destination.id == destination_id).first()
    if not db_dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    
    for key, value in destination.dict().items():
        setattr(db_dest, key, value)
    
    db.commit()
    db.refresh(db_dest)
    return db_dest

@router.delete("/destinations/{destination_id}")
def delete_destination(destination_id: int, db: Session = Depends(get_db), current_user: User = Depends(check_admin)):
    db_dest = db.query(Destination).filter(Destination.id == destination_id).first()
    if not db_dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    db.delete(db_dest)
    db.commit()
    return {"message": "Destination deleted"}

# --- Tours ---

@router.post("/tours", response_model=TourResponse)
def create_tour(tour: TourCreate, db: Session = Depends(get_db), current_user: User = Depends(check_admin)):
    # Validate destination exists
    dest = db.query(Destination).filter(Destination.id == tour.destination_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
        
    db_tour = Tour(**tour.dict())
    db.add(db_tour)
    db.commit()
    db.refresh(db_tour)
    return db_tour

@router.put("/tours/{tour_id}", response_model=TourResponse)
def update_tour(tour_id: int, tour: TourCreate, db: Session = Depends(get_db), current_user: User = Depends(check_admin)):
    db_tour = db.query(Tour).filter(Tour.id == tour_id).first()
    if not db_tour:
        raise HTTPException(status_code=404, detail="Tour not found")
        
    for key, value in tour.dict().items():
        setattr(db_tour, key, value)
    
    db.commit()
    db.refresh(db_tour)
    return db_tour

@router.delete("/tours/{tour_id}")
def delete_tour(tour_id: int, db: Session = Depends(get_db), current_user: User = Depends(check_admin)):
    db_tour = db.query(Tour).filter(Tour.id == tour_id).first()
    if not db_tour:
        raise HTTPException(status_code=404, detail="Tour not found")
    db.delete(db_tour)
    db.commit()
    return {"message": "Tour deleted"}

# --- Gallery ---
from fastapi import File, UploadFile, Form
import shutil
import os
import uuid
from backend.models import GalleryImage
from backend.schemas import GalleryImageResponse 

@router.post("/gallery/upload", response_model=GalleryImageResponse)
async def upload_gallery_image(
    title: str = Form(...), 
    caption: str = Form(...), 
    file: UploadFile = File(...), 
    db: Session = Depends(get_db), 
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
    db.add(db_image)
    db.commit()
    db.refresh(db_image)
    
    return db_image

@router.delete("/gallery/{image_id}")
def delete_gallery_image(image_id: int, db: Session = Depends(get_db), current_user: User = Depends(check_admin)):
    db_image = db.query(GalleryImage).filter(GalleryImage.id == image_id).first()
    if not db_image:
        raise HTTPException(status_code=404, detail="Image not found")
    
    # Use full path to delete file, handling both forward and back slashes for safety 
    # (though web_path was stored with forward slashes)
    try:
        if db_image.image_url.startswith("/"):
            file_to_delete = db_image.image_url.lstrip("/")
        else:
            file_to_delete = db_image.image_url
        
        # Security/Sanity Check: Make sure it's inside static/uploads
        if "static/uploads" in file_to_delete and os.path.exists(file_to_delete):
            os.remove(file_to_delete)
    except Exception as e:
        print(f"Error deleting file: {e}") # Non-blocking

    db.delete(db_image)
    db.commit()
    return {"message": "Image deleted"}

from backend.models import ChatLog, Visitor, Booking
from backend.schemas import ChatLogResponse

@router.get("/chat-logs", response_model=List[ChatLogResponse])
def get_chat_logs(db: Session = Depends(get_db), current_user: User = Depends(check_admin)):
    return db.query(ChatLog).order_by(ChatLog.timestamp.desc()).limit(100).all()

# --- Stats ---

@router.get("/stats")
def get_admin_stats(period: str = "day", db: Session = Depends(get_db), current_user: User = Depends(check_admin)):
    from sqlalchemy import func, extract
    from datetime import datetime, timedelta

    total_visitors = db.query(Visitor).count()
    total_bookings = db.query(Booking).count()
    
    # Base query for visitor trends
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    if period == "month":
        # Group by Year and Month
        visitor_stats = db.query(
            func.strftime('%Y-%m', Visitor.visit_time).label('period_label'),
            func.count(Visitor.id).label('count')
        ).group_by('period_label')\
         .order_by('period_label')\
         .all()
    elif period == "week":
        # Group by Year and Week
        visitor_stats = db.query(
            func.strftime('%Y-W%W', Visitor.visit_time).label('period_label'),
            func.count(Visitor.id).label('count')
        ).group_by('period_label')\
         .order_by('period_label')\
         .all()
    else:
        # Default: Daily for last 30 days
        visitor_stats = db.query(
            func.date(Visitor.visit_time).label('period_label'),
            func.count(Visitor.id).label('count')
        ).filter(Visitor.visit_time >= thirty_days_ago)\
         .group_by('period_label')\
         .order_by('period_label')\
         .all()

    visitor_trends = [{"date": s.period_label, "count": s.count} for s in visitor_stats]
    
    # NEW: Visitors by Page
    visitors_by_page = db.query(
        Visitor.page_visited,
        func.count(Visitor.id).label('count')
    ).group_by(Visitor.page_visited).all()
    
    page_stats = [{"page": s.page_visited, "count": s.count} for s in visitors_by_page]

    # NEW: Bookings by Status
    bookings_by_status = db.query(
        Booking.status,
        func.count(Booking.id).label('count')
    ).group_by(Booking.status).all()
    
    status_stats = [{"status": s.status, "count": s.count} for s in bookings_by_status]
    
    return {
        "total_visitors": total_visitors,
        "total_bookings": total_bookings,
        "visitor_trends": visitor_trends,
        "visitors_by_page": page_stats,
        "bookings_by_status": status_stats
    }

# --- Maintenance/Seeding ---

@router.post("/maintenance/seed-data")
def run_seed_data(current_user: User = Depends(check_admin)):
    try:
        seeding.seed_destinations()
        return {"message": "General data seeded successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/maintenance/seed-packages")
def run_seed_packages(current_user: User = Depends(check_admin)):
    try:
        seeding.seed_all() # seed_all handles both destinations and tours
        return {"message": "All packages and destinations seeded"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/maintenance/seed-analytics")
def run_seed_analytics(current_user: User = Depends(check_admin)):
    try:
        seeding.seed_analytics()
        return {"message": "Simulated analytics data generated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/maintenance/seed-chatbot")
def run_seed_chatbot(current_user: User = Depends(check_admin)):
    try:
        seeding.seed_chatbot_kb()
        return {"message": "Chatbot knowledge base seeded from JSON"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
