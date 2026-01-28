from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey, DateTime, Float, Enum as SqEnum
from sqlalchemy.orm import relationship
from backend.database import Base
from datetime import datetime
import enum

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    STAFF = "staff"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    role = Column(SqEnum(UserRole), default=UserRole.ADMIN)

class Destination(Base):
    __tablename__ = "destinations"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(Text)
    best_season = Column(String)
    images = Column(Text) # JSON string or comma separated URLs
    tours = relationship("Tour", back_populates="destination")

class TourPackageType(str, enum.Enum):
    BUDGET = "budget"
    STANDARD = "standard"
    LUXURY = "luxury"
    CULTURAL = "cultural"
    ADVENTURE = "adventure"

class Tour(Base):
    __tablename__ = "tours"
    id = Column(Integer, primary_key=True, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id"))
    package_type = Column(SqEnum(TourPackageType))
    price = Column(Float)
    duration = Column(String) # e.g. "5 Days"
    description = Column(Text)
    title = Column(String) # e.g. "5 Days Hunza Luxury Trip"
    destination = relationship("Destination", back_populates="tours")
    bookings = relationship("Booking", back_populates="tour")

class BookingStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"

class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    user_name = Column(String)
    user_email = Column(String)
    user_phone = Column(String)
    tour_id = Column(Integer, ForeignKey("tours.id"))
    travel_date = Column(DateTime)
    travelers = Column(Integer)
    status = Column(SqEnum(BookingStatus), default=BookingStatus.PENDING)
    created_at = Column(DateTime, default=datetime.utcnow)
    tour = relationship("Tour", back_populates="bookings")

class KnowledgeBase(Base):
    __tablename__ = "knowledge_base"
    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, index=True)
    keywords = Column(Text) # Comma separated
    question = Column(Text)
    answer = Column(Text)
    is_active = Column(Boolean, default=True)

class ChatLog(Base):
    __tablename__ = "chat_logs"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)
    sender = Column(String) # "user" or "bot"
    message = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

class Visitor(Base):
    __tablename__ = "visitors"
    id = Column(Integer, primary_key=True, index=True)
    ip_address = Column(String)
    page_visited = Column(String)
    user_agent = Column(String, nullable=True)
    referer = Column(String, nullable=True)
    visit_time = Column(DateTime, default=datetime.utcnow)

class GalleryImage(Base):
    __tablename__ = "gallery_images"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    caption = Column(Text)
    image_url = Column(String)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
