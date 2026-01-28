from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from backend.models import Booking, User, UserRole, BookingStatus, Tour
from backend.schemas import BookingCreate, BookingResponse
from backend.auth import get_current_user
from beanie import PydanticObjectId

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])

@router.post("/", response_model=BookingResponse)
async def create_booking(booking: BookingCreate):
    booking_data = booking.dict()
    # Convert tour_id to string if it's an ObjectId (handled by Pydantic but good to be safe)
    if booking.tour_id:
        booking_data['tour_id'] = str(booking.tour_id)
        
    db_booking = Booking(**booking_data)
    await db_booking.create()
    return db_booking

@router.get("/", response_model=List[BookingResponse])
async def get_bookings(current_user: User = Depends(get_current_user)):
     if current_user.role != UserRole.ADMIN and current_user.role != UserRole.STAFF:
         raise HTTPException(status_code=403, detail="Not authorized")
     
     bookings = await Booking.find_all().to_list()
     
     # Manually populate tour for response
     # This is N+1 but acceptable for small scale. 
     # For larger scale, we should use aggregation or Beanie Links.
     for booking in bookings:
         if booking.tour_id:
             booking.tour = await Tour.get(booking.tour_id)
             
     return bookings
     
def send_confirmation_email(booking: Booking, tour_title: str):
    """
    Simulation of an email notification system.
    """
    print(f"\n--- 📧 OUTGOING NOTIFICATION ---")
    print(f"TO: {booking.user_email}")
    print(f"SUBJECT: Booking Confirmed! - NJP Platform")
    print(f"MESSAGE: Dear {booking.user_name},\n"
          f"Your booking for '{tour_title}' on {booking.travel_date.strftime('%Y-%m-%d')} has been CONFIRMED. "
          f"We couldn't be more excited to have you with us!\n\n"
          f"Safe travels,\n"
          f"North Journey Partner Team")
    print(f"--- END OF EMAIL ---\n")

@router.put("/{booking_id}/status", response_model=BookingResponse)
async def update_booking_status(booking_id: str, status: BookingStatus, current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.ADMIN and current_user.role != UserRole.STAFF:
         raise HTTPException(status_code=403, detail="Not authorized")
    
    db_booking = await Booking.get(booking_id)
    if not db_booking:
        raise HTTPException(status_code=404, detail="Booking not found")
        
    old_status = db_booking.status
    db_booking.status = status
    await db_booking.save()
    
    # Trigger notification if status changed to CONFIRMED
    if status == BookingStatus.CONFIRMED and old_status != BookingStatus.CONFIRMED:
        tour_title = "your selected tour"
        if db_booking.tour_id:
            tour = await Tour.get(db_booking.tour_id)
            if tour:
                tour_title = tour.title
        send_confirmation_email(db_booking, tour_title)
        
    return db_booking
