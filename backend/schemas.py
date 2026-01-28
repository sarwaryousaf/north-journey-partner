from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from backend.models import UserRole, TourPackageType, BookingStatus

# User Schemas
class UserBase(BaseModel):
    name: str
    email: str
    role: UserRole = UserRole.STAFF

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    class Config:
        from_attributes = True

# Destination Schemas
class DestinationBase(BaseModel):
    name: str
    description: str
    best_season: str
    images: str # JSON or comma separated

class DestinationCreate(DestinationBase):
    pass

class DestinationResponse(DestinationBase):
    id: int
    class Config:
        from_attributes = True

# Tour Schemas
class TourBase(BaseModel):
    destination_id: Optional[int] = None
    package_type: TourPackageType
    price: float
    duration: str
    description: str
    title: str

class TourCreate(TourBase):
    pass

class TourWithDestination(TourBase):
    id: int
    destination: Optional[DestinationResponse] = None
    class Config:
        from_attributes = True

class TourResponse(TourBase):
    id: int
    # destination relationship might cause recursion if not careful, keeping it simple for now or using a nested schema if needed
    class Config:
        from_attributes = True

# Booking Schemas
from typing import List, Optional, Union

# ... (rest of imports)

class BookingBase(BaseModel):
    user_name: str
    user_email: str
    user_phone: str
    tour_id: Optional[int] = None
    travel_date: Union[datetime, str] # More flexible for frontend strings
    travelers: Optional[int] = 1

class BookingCreate(BookingBase):
    pass

class BookingResponse(BookingBase):
    id: int
    status: BookingStatus
    created_at: datetime
    tour: Optional[TourResponse] = None
    class Config:
        from_attributes = True

# KnowledgeBase Schemas
class KBBase(BaseModel):
    category: str
    keywords: str
    question: str
    answer: str
    is_active: bool = True

class KBCreate(KBBase):
    pass

class KBResponse(KBBase):
    id: int
    class Config:
        from_attributes = True

# ChatLog Schemas
class ChatLogBase(BaseModel):
    session_id: str
    sender: str
    message: str

class ChatLogCreate(ChatLogBase):
    pass

class ChatLogResponse(ChatLogBase):
    id: int
    timestamp: datetime
    class Config:
        from_attributes = True

# Gallery Schemas
class GalleryImageBase(BaseModel):
    title: str
    caption: str
    image_url: str

class GalleryImageCreate(GalleryImageBase):
    pass

class GalleryImageResponse(GalleryImageBase):
    id: int
    uploaded_at: datetime
    class Config:
        from_attributes = True
