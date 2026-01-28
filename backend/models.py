from typing import Optional, List
from beanie import Document, Link
from pydantic import BaseModel, Field
from datetime import datetime
import enum

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    STAFF = "staff"

class User(Document):
    name: str
    email: str
    password_hash: str
    role: UserRole = UserRole.ADMIN

    class Settings:
        name = "users"

class Destination(Document):
    name: str
    description: str
    best_season: str
    images: str # JSON string or comma separated URLs
    
    # Relationships can be handled by queries, or we can add a list of links if needed.
    # For now, we'll keep it simple and query Tours by destination_id.

    class Settings:
        name = "destinations"

class TourPackageType(str, enum.Enum):
    BUDGET = "budget"
    STANDARD = "standard"
    LUXURY = "luxury"
    CULTURAL = "cultural"
    ADVENTURE = "adventure"

class Tour(Document):
    destination_id: Optional[str] = None # Storing ID as string (ObjectId)
    package_type: TourPackageType
    price: float
    duration: str
    description: str
    title: str
    
    class Settings:
        name = "tours"

class BookingStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"

class Booking(Document):
    user_name: str
    user_email: str
    user_phone: str
    tour_id: Optional[str] = None # Storing ID as string
    travel_date: datetime
    travelers: int
    status: BookingStatus = BookingStatus.PENDING
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "bookings"

class KnowledgeBase(Document):
    category: str
    keywords: str # Comma separated
    question: str
    answer: str
    is_active: bool = True

    class Settings:
        name = "knowledge_base"

class ChatLog(Document):
    session_id: str
    sender: str # "user" or "bot"
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "chat_logs"

class Visitor(Document):
    ip_address: str
    page_visited: str
    user_agent: Optional[str] = None
    referer: Optional[str] = None
    visit_time: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "visitors"

class GalleryImage(Document):
    title: str
    caption: str
    image_url: str
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "gallery_images"
