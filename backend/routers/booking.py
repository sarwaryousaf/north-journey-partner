from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List
from backend.database import get_db
from backend.models import Booking, User, UserRole, BookingStatus
from backend.schemas import BookingCreate, BookingResponse
from backend.auth import get_current_user

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])

@router.post("/", response_model=BookingResponse)
def create_booking(booking: BookingCreate, db: Session = Depends(get_db)):
    db_booking = Booking(**booking.dict())
    db.add(db_booking)
    db.commit()
    db.refresh(db_booking)
    return db_booking

@router.get("/", response_model=List[BookingResponse])
def get_bookings(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
     if current_user.role != UserRole.ADMIN and current_user.role != UserRole.STAFF:
         raise HTTPException(status_code=403, detail="Not authorized")
     bookings = db.query(Booking).options(joinedload(Booking.tour)).all()
     return bookings
     
def send_confirmation_email(booking: Booking):
    """
    Simulation of an email notification system.
    In a real-world scenario, this would use an SMTP or API-based service (like SendGrid or AWS SES).
    """
    print(f"\n--- 📧 OUTGOING NOTIFICATION ---")
    print(f"TO: {booking.user_email}")
    print(f"SUBJECT: Booking Confirmed! - NJP Platform")
    print(f"MESSAGE: Dear {booking.user_name},\n"
          f"Your booking for '{booking.tour.title if booking.tour else 'your selected tour'}' on {booking.travel_date.strftime('%Y-%m-%d')} has been CONFIRMED. "
          f"We couldn't be more excited to have you with us!\n\n"
          f"Safe travels,\n"
          f"North Journey Partner Team")
    print(f"--- END OF EMAIL ---\n")

@router.put("/{booking_id}/status", response_model=BookingResponse)
def update_booking_status(booking_id: int, status: BookingStatus, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.ADMIN and current_user.role != UserRole.STAFF:
         raise HTTPException(status_code=403, detail="Not authorized")
    
    db_booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not db_booking:
        raise HTTPException(status_code=404, detail="Booking not found")
        
    old_status = db_booking.status
    db_booking.status = status
    db.commit()
    db.refresh(db_booking)
    
    # Trigger notification if status changed to CONFIRMED
    if status == BookingStatus.CONFIRMED and old_status != BookingStatus.CONFIRMED:
        send_confirmation_email(db_booking)
        
    return db_booking
